"""
Stateful Core Engine for AEGISNET Backend.
Coordinates the 4-Tier Defense Pipeline:
  Tier 1: Hardware/Signature TCAM Pre-Filter (Known Rules)
  Tier 2: Shannon Port Entropy Flow Agent (Bulk Transfer Whitelist & Port Scan Detection)
  Tier 3: PyTorch Beta-VAE Unsupervised Reconstruction Engine
  Tier 4: Autonomous OpenFlow 1.3 SDN Mitigation + FedProx Federated Synchronization
"""

import os
import io
import csv
import json
import uuid
import time
import threading
import numpy as np
import torch
from torch.utils.data import DataLoader
from typing import Dict, Any, List, Optional

from config import ModelConfig, FederatedConfig, SDNConfig, DataConfig, OUTPUT_DIR
from data.generator import SDNTrafficGenerator
from data.loader import load_csv_federated_environment
from data.preprocessor import FlowDataPreprocessor
from data.dataset import FlowDataset
from federated.client import SDNClient
from federated.server import FederatedServer
from sdn.switch import OpenFlowSwitch, FlowRule
from sdn.controller import DistributedSDNController
from sdn.entropy import ShannonEntropyAnalyzer
from evaluation.metrics import IDSEvaluator
from backend.database import AegisDatabase, DEFAULT_DB_PATH
from backend.auth import seed_default_users


class AegisNetEngine:
    """
    Thread-safe orchestration engine managing Federated Learning domains,
    distributed SDN controllers, OpenFlow switches, and SQLite WAL persistence.
    """

    def __init__(
        self,
        db_path: str = DEFAULT_DB_PATH,
        samples_per_client: int = 800,
        warmup_rounds: int = 3,
        checkpoint_path: Optional[str] = None,
    ):
        self._lock = threading.RLock()
        self.start_time = time.time()
        self.db = AegisDatabase(db_path=db_path)
        seed_default_users(self.db)
        if checkpoint_path is not None:
            self.checkpoint_path: Optional[str] = checkpoint_path
        elif db_path != ":memory:":
            self.checkpoint_path = os.path.join(
                os.path.dirname(os.path.abspath(db_path)), "global_model.pt"
            )
        else:
            self.checkpoint_path = None

        self.model_cfg = ModelConfig()
        self.fed_cfg = FederatedConfig()
        self.sdn_cfg = SDNConfig()
        self.data_cfg = DataConfig(num_samples_per_client=samples_per_client)

        torch.manual_seed(self.data_cfg.seed)
        np.random.seed(self.data_cfg.seed)
        self.device = "cuda" if torch.cuda.is_available() else "cpu"

        # 1. Baseline Traffic Generator & Privacy-Preserving Federated Preprocessor
        self.generator = SDNTrafficGenerator(self.data_cfg)
        env_data = self.generator.generate_federated_environment()

        self.preprocessor = FlowDataPreprocessor()
        self.preprocessor.fit_federated(env_data["client_train_data"])

        # 2. Federated Learning Clients & Server (FedProx + Local DP)
        self.client_loaders = []
        for raw in env_data["client_train_data"]:
            norm = self.preprocessor.transform(raw)
            loader = DataLoader(FlowDataset(norm), batch_size=self.fed_cfg.batch_size, shuffle=True)
            self.client_loaders.append(loader)

        self.clients = [
            SDNClient(i, self.client_loaders[i], self.model_cfg, self.fed_cfg, self.device)
            for i in range(self.fed_cfg.num_clients)
        ]
        self.server = FederatedServer(self.clients, self.model_cfg, self.fed_cfg, self.device)

        self.current_round = 0
        loaded_ckpt = self._load_checkpoint()
        if not loaded_ckpt:
            for r in range(1, warmup_rounds + 1):
                loss = self.server.train_round(r)
                self.current_round = r
                self.threshold = self.server.calibrate_global_threshold(self.sdn_cfg.threshold_percentile)
                hist_entry = self.server.round_history[-1]
                self.db.record_fl_round(
                    r,
                    loss,
                    hist_entry["client_losses"],
                    self.threshold,
                    dp_epsilon=hist_entry.get("dp_epsilon"),
                )

            if warmup_rounds == 0:
                self.threshold = self.server.calibrate_global_threshold(self.sdn_cfg.threshold_percentile)
            self._save_checkpoint()

        # 3. Distributed SDN Controllers, Switches, and Tier-2 Shannon Entropy Analyzer
        self.entropy_analyzer = ShannonEntropyAnalyzer(low_entropy_threshold=1.0, high_entropy_threshold=3.5)
        self.domain_controllers: List[DistributedSDNController] = []
        self.switches: List[OpenFlowSwitch] = []

        domain_names = [
            "Enterprise Campus Controller",
            "Cloud Data Center Controller",
            "IoT Edge Subnet Controller",
        ]
        for d in range(self.fed_cfg.num_clients):
            c_name = domain_names[d] if d < len(domain_names) else f"Controller-Domain-{d + 1}"
            ctrl = DistributedSDNController(
                domain_id=d + 1,
                name=c_name,
                detection_model=self.server.global_model,
                preprocessor=self.preprocessor,
                anomaly_threshold=self.threshold,
                sdn_config=self.sdn_cfg,
                device=self.device,
            )
            sw = OpenFlowSwitch(dpid=f"00:00:00:00:00:0{d + 1}", name=f"s{d + 1}")
            ctrl.register_switch(sw)
            self.domain_controllers.append(ctrl)
            self.switches.append(sw)

        hydrated_rules = self._hydrate_rules_from_db()

        self.event_history: List[Dict[str, Any]] = []
        self.db.record_audit_log(
            actor="SYSTEM",
            action="ENGINE_BOOT",
            target="AEGISNET_CORE",
            details=(
                f"Initialized {self.fed_cfg.num_clients} SDN domains, "
                f"fl_round={self.current_round} (checkpoint={'loaded' if loaded_ckpt else 'trained'}), "
                f"hydrated_rules={hydrated_rules}, tau={self.threshold:.4f}"
            ),
        )

    def _save_checkpoint(self):
        if not self.checkpoint_path:
            return
        os.makedirs(os.path.dirname(os.path.abspath(self.checkpoint_path)), exist_ok=True)
        torch.save(
            {
                "state_dict": self.server.get_global_weights(),
                "threshold": float(self.threshold),
                "current_round": self.current_round,
                "round_history": self.server.round_history,
                "preprocessor_mean": self.preprocessor.mean_,
                "preprocessor_scale": self.preprocessor.scale_,
                "model_input_dim": self.model_cfg.input_dim,
            },
            self.checkpoint_path,
        )

    def _load_checkpoint(self) -> bool:
        if not self.checkpoint_path or not os.path.exists(self.checkpoint_path):
            return False
        try:
            ckpt = torch.load(self.checkpoint_path, map_location=self.device, weights_only=False)
            if ckpt.get("model_input_dim") != self.model_cfg.input_dim:
                return False
            self.server.global_model.load_state_dict(ckpt["state_dict"])
            weights = self.server.get_global_weights()
            for client in self.clients:
                client.set_weights(weights)
            self.threshold = float(ckpt["threshold"])
            self.server.global_threshold = self.threshold
            self.current_round = int(ckpt.get("current_round", 0))
            self.server.round_history = list(ckpt.get("round_history", []))
            if ckpt.get("preprocessor_mean") is not None and ckpt.get("preprocessor_scale") is not None:
                self.preprocessor.mean_ = np.asarray(ckpt["preprocessor_mean"], dtype=np.float64)
                self.preprocessor.scale_ = np.asarray(ckpt["preprocessor_scale"], dtype=np.float64)
            return True
        except Exception:
            return False

    def _hydrate_rules_from_db(self) -> int:
        switch_map = {sw.name: sw for sw in self.switches}
        now = time.time()
        hydrated = 0
        for row in self.db.get_active_rules():
            sw = switch_map.get(row["switch"])
            if sw is None:
                continue
            created_epoch = float(row.get("created_epoch") or 0.0)
            ttl = int(row.get("ttl") or self.sdn_cfg.idle_timeout)
            if created_epoch > 0 and (now - created_epoch) >= ttl:
                self.db.deactivate_rule(row["rule_id"])
                continue
            rule = FlowRule(
                rule_id=row["rule_id"],
                priority=int(row["priority"]),
                match=row["match"],
                action=row["action"],
                created_at=created_epoch if created_epoch > 0 else now,
                idle_timeout=ttl,
                hard_timeout=max(ttl, self.sdn_cfg.hard_timeout),
                packet_count=int(row["packet_count"]),
                byte_count=int(row["byte_count"]),
            )
            sw.add_flow_rule(rule)
            hydrated += 1
        return hydrated

    def _run_four_tier_pipeline(
        self,
        features: np.ndarray,
        domain_id: int,
        flow_meta: Dict[str, Any],
        port_sequence: Optional[List[int]] = None,
        mitigation_policy: str = "auto",
    ) -> Dict[str, Any]:
        """
        Shared 4-Tier progressive flow inspection and SDN reactive mitigation pipeline.
        """
        start_perf = time.perf_counter()
        d_idx = max(0, min(len(self.domain_controllers) - 1, domain_id - 1))
        ctrl = self.domain_controllers[d_idx]
        sw = self.switches[d_idx]

        # Build ingress packet representation
        fwd_pkts = max(1.0, float(features[1]))
        fwd_bytes = max(64.0, float(features[3]))
        pkt = {
            "src_ip": flow_meta["src_ip"],
            "dst_ip": flow_meta["dst_ip"],
            "protocol": flow_meta["protocol"],
            "dst_port": flow_meta["dst_port"],
            "length": int(fwd_bytes / fwd_pkts),
        }

        # Tier 1: Hardware TCAM Flow Rule Lookup
        pre_action = None
        for rule in sw.flow_table:
            if all(pkt.get(k) == v for k, v in rule.match.items()):
                pre_action = sw.process_packet(pkt)
                self._sync_rule_to_db(sw, rule)
                latency_ms = round((time.perf_counter() - start_perf) * 1000.0, 3)
                return self._finalize_event(
                    domain_id=domain_id,
                    sw=sw,
                    flow_meta=flow_meta,
                    anomaly_score=round(self.threshold + 0.5, 4) if pre_action == "DROP" else 0.25,
                    entropy=0.0,
                    tier_resolved="Tier 1 (TCAM Match)",
                    is_anomaly=(pre_action == "DROP"),
                    mitigation_applied=False,
                    rule_id=rule.rule_id,
                    data_plane_action=pre_action,
                    latency_ms=latency_ms,
                )

        # Tier 2: Shannon Port Entropy Triage
        ports = port_sequence if port_sequence else [int(flow_meta["dst_port"])]
        entropy_eval = self.entropy_analyzer.evaluate_flow(
            ports=ports,
            total_bytes=fwd_bytes,
            total_packets=fwd_pkts,
        )
        entropy_val = entropy_eval["entropy"]

        if entropy_eval["classification"] == "BULK_WHITELIST" and port_sequence is not None:
            data_action = sw.process_packet(pkt)
            if data_action == "TABLE_MISS":
                data_action = "FORWARD"
            latency_ms = round((time.perf_counter() - start_perf) * 1000.0, 3)
            return self._finalize_event(
                domain_id=domain_id,
                sw=sw,
                flow_meta=flow_meta,
                anomaly_score=0.35,
                entropy=entropy_val,
                tier_resolved="Tier 2 (Shannon Whitelist)",
                is_anomaly=False,
                mitigation_applied=False,
                rule_id=None,
                data_plane_action=data_action,
                latency_ms=latency_ms,
            )

        if entropy_eval["classification"] == "PORT_SCAN_ALERT":
            rule = ctrl.mitigation_engine.generate_mitigation_rule(flow_meta, action="DROP")
            sw.add_flow_rule(rule)
            data_action = sw.process_packet(pkt)
            self._sync_rule_to_db(sw, rule)
            latency_ms = round((time.perf_counter() - start_perf) * 1000.0, 3)
            return self._finalize_event(
                domain_id=domain_id,
                sw=sw,
                flow_meta=flow_meta,
                anomaly_score=round(self.threshold + entropy_val, 4),
                entropy=entropy_val,
                tier_resolved="Tier 2 (Port Scan Drop)",
                is_anomaly=True,
                mitigation_applied=True,
                rule_id=rule.rule_id,
                data_plane_action=data_action,
                latency_ms=latency_ms,
            )

        # Tier 3 & Tier 4: Deep Beta-VAE Inference + Autonomous OpenFlow Mitigation
        res = ctrl.inspect_and_mitigate(
            features,
            flow_meta,
            sw.dpid,
            mitigation_policy=mitigation_policy,
        )
        data_action = sw.process_packet(pkt)
        if not res["is_anomaly"] and data_action == "TABLE_MISS":
            data_action = "FORWARD"

        rule_id = res.get("rule_installed")
        if rule_id:
            for rule in sw.flow_table:
                if rule.rule_id == rule_id:
                    self._sync_rule_to_db(sw, rule)
                    break

        if res["mitigation_applied"]:
            tier_label = (
                f"Tier 4 (VLAN {self.sdn_cfg.quarantine_vlan} Quarantine)"
                if res.get("mitigation_action") == "QUARANTINE"
                else "Tier 4 (OpenFlow Drop)"
            )
        else:
            tier_label = "Tier 3 (Beta-VAE)"
        latency_ms = round(max(res["latency_ms"], (time.perf_counter() - start_perf) * 1000.0), 3)

        return self._finalize_event(
            domain_id=domain_id,
            sw=sw,
            flow_meta=flow_meta,
            anomaly_score=round(float(res["anomaly_score"]), 4),
            entropy=entropy_val,
            tier_resolved=tier_label,
            is_anomaly=bool(res["is_anomaly"]),
            mitigation_applied=bool(res["mitigation_applied"]),
            rule_id=rule_id,
            data_plane_action=data_action,
            latency_ms=latency_ms,
        )

    def _sync_rule_to_db(self, sw: OpenFlowSwitch, rule):
        self.db.upsert_openflow_rule(
            {
                "rule_id": rule.rule_id,
                "switch": sw.name,
                "priority": rule.priority,
                "match": rule.match,
                "action": rule.action,
                "packet_count": rule.packet_count,
                "byte_count": rule.byte_count,
                "ttl": rule.idle_timeout,
                "created_at": time.strftime("%H:%M:%S", time.localtime(rule.created_at)),
                "created_epoch": float(rule.created_at),
            }
        )

    def _finalize_event(
        self,
        domain_id: int,
        sw: OpenFlowSwitch,
        flow_meta: Dict[str, Any],
        anomaly_score: float,
        entropy: float,
        tier_resolved: str,
        is_anomaly: bool,
        mitigation_applied: bool,
        rule_id: Optional[str],
        data_plane_action: str,
        latency_ms: float,
    ) -> Dict[str, Any]:
        record = {
            "id": 0,
            "timestamp": time.strftime("%H:%M:%S"),
            "domain_id": domain_id,
            "switch_name": sw.name,
            "traffic_type": flow_meta.get("traffic_type", "Custom Flow"),
            "src_ip": flow_meta["src_ip"],
            "dst_ip": flow_meta["dst_ip"],
            "dst_port": flow_meta["dst_port"],
            "protocol": flow_meta.get("protocol", "TCP"),
            "anomaly_score": anomaly_score,
            "threshold": round(self.threshold, 4),
            "entropy": entropy,
            "tier_resolved": tier_resolved,
            "is_anomaly": is_anomaly,
            "mitigation_applied": mitigation_applied,
            "rule_id": rule_id,
            "data_plane_action": data_plane_action,
            "latency_ms": latency_ms,
        }
        event_id = self.db.record_flow_event(record)
        record["id"] = event_id

        self.event_history.insert(0, record)
        if len(self.event_history) > 100:
            self.event_history.pop()
        return record

    def inject_traffic_flow(self, traffic_type: str, domain_id: int, actor: str = "system") -> Dict[str, Any]:
        """
        Generates a realistic domain-specific flow and passes it through the 4-tier defense pipeline.
        """
        with self._lock:
            d_idx = max(0, min(len(self.domain_controllers) - 1, domain_id - 1))
            port_seq: Optional[List[int]] = None

            if traffic_type == "benign":
                feat = self.generator._generate_benign_flows(1, domain_bias=d_idx)[0]
                label_name = "Benign Flow"
                src_ip = f"10.{domain_id}.15.{np.random.randint(2, 250)}"
                dst_port = 80
            elif traffic_type == "bulk_backup":
                feat = self.generator._generate_benign_flows(1, domain_bias=1)[0]
                feat[1] = 200.0
                feat[3] = 200.0 * 1400.0
                label_name = "Bulk Backup Transfer (Safe)"
                src_ip = f"10.{domain_id}.20.{np.random.randint(2, 50)}"
                dst_port = 5432
                port_seq = [5432] * 20
            elif traffic_type == "known_attack":
                feat = self.generator._generate_known_attacks(1)[0]
                label_name = "Known Attack (SYN Flood)"
                src_ip = f"198.51.100.{np.random.randint(1, 254)}"
                dst_port = 443
            elif traffic_type == "zeroday_slowloris":
                feat = self.generator._generate_zero_day_exploits(2)[0]
                label_name = "Zero-Day (Stealth Slowloris)"
                src_ip = f"203.0.113.{np.random.randint(1, 254)}"
                dst_port = 8080
            elif traffic_type == "port_scan":
                feat = self.generator._generate_known_attacks(1)[0]
                label_name = "Reconnaissance (Port Scan)"
                src_ip = f"198.51.100.{np.random.randint(1, 254)}"
                dst_port = 22
                port_seq = list(range(20, 45))
            else:  # zeroday_covert
                feat = self.generator._generate_zero_day_exploits(2)[1]
                label_name = "Zero-Day (Covert C2 Tunnel)"
                src_ip = f"192.0.2.{np.random.randint(1, 254)}"
                dst_port = 53

            flow_meta = {
                "src_ip": src_ip,
                "dst_ip": f"172.16.{domain_id}.10",
                "protocol": "UDP" if dst_port == 53 else "TCP",
                "dst_port": dst_port,
                "traffic_type": label_name,
            }

            return self._run_four_tier_pipeline(feat, domain_id, flow_meta, port_sequence=port_seq)

    def analyze_custom_flow(
        self,
        features: List[float],
        domain_id: int,
        src_ip: str,
        dst_ip: str,
        protocol: str,
        dst_port: int,
        port_sequence: Optional[List[int]] = None,
        mitigation_policy: str = "auto",
    ) -> Dict[str, Any]:
        """
        Inspects a caller-supplied 16-feature flow telemetry vector directly.
        """
        with self._lock:
            feat_arr = np.asarray(features, dtype=np.float32)
            flow_meta = {
                "src_ip": src_ip,
                "dst_ip": dst_ip,
                "protocol": protocol,
                "dst_port": dst_port,
                "traffic_type": "Custom Telemetry Flow",
            }
            return self._run_four_tier_pipeline(
                feat_arr,
                domain_id,
                flow_meta,
                port_sequence=port_sequence,
                mitigation_policy=mitigation_policy,
            )

    def train_next_fl_round(self, actor: str = "operator") -> Dict[str, Any]:
        """
        Runs the next FedProx Federated Learning round across all domains, recalibrates tau,
        and persists the updated global checkpoint.
        """
        with self._lock:
            self.current_round += 1
            loss = self.server.train_round(self.current_round)
            self.threshold = self.server.calibrate_global_threshold(self.sdn_cfg.threshold_percentile)

            # Synchronize updated global model & threshold to every domain controller
            global_weights = self.server.get_global_weights()
            for ctrl in self.domain_controllers:
                ctrl.model.load_state_dict(global_weights)
                ctrl.anomaly_threshold = self.threshold

            hist_entry = self.server.round_history[-1]
            client_losses = hist_entry["client_losses"]
            dp_epsilon = hist_entry.get("dp_epsilon")
            self.db.record_fl_round(
                self.current_round,
                loss,
                client_losses,
                self.threshold,
                dp_epsilon=dp_epsilon,
            )
            self._save_checkpoint()
            self.db.record_audit_log(
                actor=actor,
                action="FL_TRAIN_ROUND",
                target=f"Round-{self.current_round}",
                details=f"avg_loss={loss:.4f}, threshold={self.threshold:.4f}, dp_epsilon={dp_epsilon}",
            )

            return {
                "round": self.current_round,
                "loss": round(float(loss), 4),
                "threshold": round(float(self.threshold), 4),
                "dp_epsilon": dp_epsilon,
                "client_losses": [round(float(x), 4) for x in client_losses],
            }

    def get_status(self) -> Dict[str, Any]:
        with self._lock:
            total_forwarded = sum(sw.forwarded_packets for sw in self.switches)
            total_dropped = sum(sw.dropped_packets for sw in self.switches)
            active_rules = sum(len(sw.flow_table) for sw in self.switches)

            switches_info = [
                {
                    "dpid": sw.dpid,
                    "name": sw.name,
                    "domain_id": ctrl.domain_id,
                    "controller_name": ctrl.name,
                    "rules_count": len(sw.flow_table),
                    "forwarded_pkts": sw.forwarded_packets,
                    "dropped_pkts": sw.dropped_packets,
                }
                for sw, ctrl in zip(self.switches, self.domain_controllers)
            ]

            return {
                "fl_round": self.current_round,
                "threshold": round(float(self.threshold), 4),
                "total_forwarded": total_forwarded,
                "total_dropped": total_dropped,
                "active_rules_count": active_rules,
                "num_domains": len(self.domain_controllers),
                "switches": switches_info,
                "fl_history": self.server.round_history,
            }

    def get_all_rules(self) -> List[Dict[str, Any]]:
        with self._lock:
            rules = []
            now = time.time()
            for sw in self.switches:
                for r in sw.flow_table:
                    remaining_ttl = max(0, int(r.idle_timeout - (now - r.created_at)))
                    rules.append(
                        {
                            "switch": sw.name,
                            "rule_id": r.rule_id,
                            "priority": r.priority,
                            "match": r.match,
                            "action": r.action,
                            "packet_count": r.packet_count,
                            "byte_count": r.byte_count,
                            "created_at": time.strftime("%H:%M:%S", time.localtime(r.created_at)),
                            "ttl": remaining_ttl,
                        }
                    )
            return rules

    def delete_rule(self, rule_id: str, actor: str = "operator") -> bool:
        with self._lock:
            removed = False
            for sw in self.switches:
                before = len(sw.flow_table)
                sw.flow_table = [r for r in sw.flow_table if r.rule_id != rule_id]
                if len(sw.flow_table) < before:
                    removed = True
            self.db.deactivate_rule(rule_id)
            if removed:
                self.db.record_audit_log(actor, "DELETE_RULE", rule_id, "Removed specific OpenFlow rule")
            return removed

    def clear_flow_tables(self, actor: str = "operator") -> Dict[str, Any]:
        with self._lock:
            cleared_count = sum(len(sw.flow_table) for sw in self.switches)
            for sw in self.switches:
                sw.flow_table.clear()
                sw.dropped_packets = 0
                sw.forwarded_packets = 0
                sw.quarantined_packets = 0
            self.event_history.clear()
            self.db.clear_all_rules()
            self.db.record_audit_log(
                actor=actor,
                action="CLEAR_FLOW_TABLES",
                target="ALL_SWITCHES",
                details=f"Cleared {cleared_count} active OpenFlow rules and reset counters",
            )
            return {"status": "cleared", "cleared_rules": cleared_count}

    def expire_stale_rules(self, now: Optional[float] = None, actor: str = "SYSTEM_TTL_REAPER") -> Dict[str, Any]:
        """Sweeps all OpenFlow switches and SQLite to deactivate expired rules."""
        with self._lock:
            expired_ids: List[str] = []
            for sw in self.switches:
                expired_ids.extend(sw.expire_stale_rules(now=now))
            for rule_id in expired_ids:
                self.db.deactivate_rule(rule_id)
            if expired_ids:
                self.db.record_audit_log(
                    actor=actor,
                    action="EXPIRE_RULES",
                    target="ALL_SWITCHES",
                    details=f"Expired {len(expired_ids)} stale OpenFlow rules: {', '.join(expired_ids[:10])}",
                )
            return {"expired_count": len(expired_ids), "expired_rule_ids": expired_ids}

    def get_federated_metrics(self) -> Dict[str, Any]:
        with self._lock:
            dp_eps = None
            if self.server.round_history:
                dp_eps = self.server.round_history[-1].get("dp_epsilon")
            return {
                "current_round": self.current_round,
                "aggregation_method": self.fed_cfg.aggregation_method,
                "fedprox_mu": self.fed_cfg.fedprox_mu,
                "dp_clip_norm": self.fed_cfg.dp_clip_norm,
                "dp_noise_std": self.fed_cfg.dp_noise_std,
                "dp_epsilon": dp_eps,
                "calibrated_threshold": round(float(self.threshold), 4),
                "num_clients": self.fed_cfg.num_clients,
                "rounds": self.server.round_history,
            }

    def install_manual_rule(
        self,
        domain_id: int,
        src_ip: str,
        dst_ip: str,
        protocol: str,
        dst_port: int,
        action: str = "DROP",
        priority: int = 65535,
        ttl: int = 300,
        actor: str = "admin",
    ) -> Dict[str, Any]:
        """Installs an operator-defined OpenFlow rule on the target SDN domain switch."""
        with self._lock:
            d_idx = max(0, min(len(self.switches) - 1, domain_id - 1))
            sw = self.switches[d_idx]
            rule_id = f"manual_{uuid.uuid4().hex[:8]}"
            match = {
                "src_ip": src_ip,
                "dst_ip": dst_ip,
                "protocol": protocol,
                "dst_port": dst_port,
            }
            rule = FlowRule(
                rule_id=rule_id,
                priority=priority,
                match=match,
                action=action,
                idle_timeout=ttl,
                hard_timeout=max(ttl, self.sdn_cfg.hard_timeout),
            )
            sw.add_flow_rule(rule)
            self._sync_rule_to_db(sw, rule)
            self.db.record_audit_log(
                actor=actor,
                action="INSTALL_MANUAL_RULE",
                target=f"{sw.name}:{rule_id}",
                details=f"action={action}, match={match}, priority={priority}, ttl={ttl}",
            )
            return {
                "switch": sw.name,
                "rule_id": rule.rule_id,
                "priority": rule.priority,
                "match": rule.match,
                "action": rule.action,
                "packet_count": rule.packet_count,
                "byte_count": rule.byte_count,
                "created_at": time.strftime("%H:%M:%S", time.localtime(rule.created_at)),
                "ttl": ttl,
            }

    def evaluate_dataset(
        self,
        csv_path: Optional[str] = None,
        num_samples: int = 400,
        actor: str = "operator",
    ) -> Dict[str, Any]:
        """
        Evaluates the live Federated Beta-VAE model against either a CSV dataset or
        freshly generated non-IID SDN benign/known/zero-day test flows.
        """
        with self._lock:
            if csv_path:
                env_data = load_csv_federated_environment(csv_path, config=self.data_cfg)
                source_label = os.path.basename(csv_path)
            else:
                eval_cfg = DataConfig(
                    num_clients=self.data_cfg.num_clients,
                    num_samples_per_client=200,
                    test_samples=num_samples,
                )
                env_data = SDNTrafficGenerator(eval_cfg).generate_federated_environment()
                source_label = f"synthetic_sdn_benchmark ({num_samples} flows)"

            test_norm = self.preprocessor.transform(env_data["test_features"])
            test_tensor = torch.tensor(test_norm, dtype=torch.float32).to(self.device)
            scores = self.server.global_model.compute_anomaly_score(test_tensor).cpu().numpy()
            metrics = IDSEvaluator.evaluate(env_data["test_labels"], scores, self.threshold)

            self.db.record_audit_log(
                actor=actor,
                action="DATASET_EVALUATE",
                target=source_label,
                details=f"samples={len(scores)}, roc_auc={metrics.get('roc_auc', 0):.4f}, zero_day_recall={metrics.get('zero_day_detection_rate', 0):.4f}",
            )
            return {
                "source": source_label,
                "sample_count": int(len(scores)),
                "threshold": round(float(self.threshold), 4),
                "metrics": metrics,
            }

    def get_telemetry_summary(self) -> Dict[str, Any]:
        with self._lock:
            summary = self.db.get_telemetry_summary()
            summary["active_rules_count"] = sum(len(sw.flow_table) for sw in self.switches)
            summary["total_forwarded"] = sum(sw.forwarded_packets for sw in self.switches)
            summary["total_dropped"] = sum(sw.dropped_packets for sw in self.switches)
            summary["fl_round"] = self.current_round
            summary["threshold"] = round(float(self.threshold), 4)
            return summary

    def export_events_csv(self, limit: int = 500) -> str:
        """Serializes persisted flow telemetry events into CSV format for SOC export."""
        events = self.db.get_flow_events(limit=limit)
        buf = io.StringIO()
        fieldnames = [
            "id", "timestamp", "domain_id", "switch_name", "traffic_type",
            "src_ip", "dst_ip", "dst_port", "protocol", "anomaly_score",
            "threshold", "entropy", "tier_resolved", "is_anomaly",
            "mitigation_applied", "rule_id", "data_plane_action", "latency_ms",
        ]
        writer = csv.DictWriter(buf, fieldnames=fieldnames)
        writer.writeheader()
        for ev in events:
            writer.writerow({k: ev.get(k) for k in fieldnames})
        return buf.getvalue()

    def save_checkpoint_bundle(self, actor: str = "admin") -> Dict[str, Any]:
        """Saves both the Federated Beta-VAE weights checkpoint and preprocessor state."""
        with self._lock:
            self._save_checkpoint()
            prep_dir = os.path.dirname(os.path.abspath(self.checkpoint_path)) if self.checkpoint_path else OUTPUT_DIR
            os.makedirs(prep_dir, exist_ok=True)
            prep_path = os.path.join(prep_dir, "preprocessor.joblib")
            self.preprocessor.save(prep_path)
            self.db.record_audit_log(
                actor=actor,
                action="SAVE_CHECKPOINT",
                target=self.checkpoint_path or "memory",
                details=f"round={self.current_round}, threshold={self.threshold:.4f}",
            )
            return {
                "status": "saved",
                "checkpoint_path": self.checkpoint_path,
                "preprocessor_path": prep_path,
                "fl_round": self.current_round,
                "threshold": round(float(self.threshold), 4),
            }

    def get_ablation_benchmarks(self) -> List[Dict[str, Any]]:
        ablation_path = os.path.join(OUTPUT_DIR, "ablation_results.json")
        if os.path.exists(ablation_path):
            with open(ablation_path, "r", encoding="utf-8") as f:
                return json.load(f)
        return []
