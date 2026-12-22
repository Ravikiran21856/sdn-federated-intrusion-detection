"""
Unit and Integration Tests for Federated Zero-Day Intrusion Detection Pipeline.
"""

import unittest
import tempfile
import csv
import numpy as np
import torch
import os
from torch.utils.data import DataLoader

from config import ModelConfig, FederatedConfig, SDNConfig, DataConfig
from data.generator import SDNTrafficGenerator
from data.loader import load_csv_federated_environment
from data.preprocessor import FlowDataPreprocessor
from data.dataset import FlowDataset
from models.autoencoder import FlowVAE
from models.loss import VAELoss
from federated.client import SDNClient
from federated.server import FederatedServer
from federated.secure_agg import SecureAggregatorHelper
from sdn.switch import OpenFlowSwitch, FlowRule
from sdn.mitigation import SDNMitigationEngine
from evaluation.metrics import IDSEvaluator


class TestFederatedSDNPipeline(unittest.TestCase):

    def setUp(self):
        self.data_cfg = DataConfig(num_clients=2, num_samples_per_client=100, test_samples=100)
        self.model_cfg = ModelConfig(input_dim=16, hidden_dims=[32, 16], latent_dim=8)
        self.sdn_cfg = SDNConfig()
        self.fed_cfg = FederatedConfig(num_clients=2, num_rounds=2, local_epochs=1)

    def test_data_generation(self):
        generator = SDNTrafficGenerator(self.data_cfg)
        env = generator.generate_federated_environment()

        self.assertEqual(len(env["client_train_data"]), 2)
        self.assertEqual(env["client_train_data"][0].shape[1], 16)
        self.assertFalse(np.isnan(env["client_train_data"][0]).any())
        self.assertEqual(len(env["test_labels"]), 100)
        self.assertTrue(set(env["test_labels"]).issubset({0, 1, 2}))

    def test_preprocessor(self):
        preprocessor = FlowDataPreprocessor()
        dummy_data = np.random.randn(50, 16) * 10.0 + 5.0
        norm = preprocessor.fit_transform(dummy_data)

        self.assertEqual(norm.shape, (50, 16))
        self.assertTrue(np.allclose(np.mean(norm, axis=0), 0.0, atol=1e-5))

    def test_vae_model(self):
        vae = FlowVAE(self.model_cfg)
        x = torch.randn(8, 16)
        x_recon, mu, logvar = vae(x)

        self.assertEqual(x_recon.shape, (8, 16))
        self.assertEqual(mu.shape, (8, self.model_cfg.latent_dim))
        self.assertEqual(logvar.shape, (8, self.model_cfg.latent_dim))

        scores = vae.compute_anomaly_score(x)
        self.assertEqual(scores.shape, (8,))
        self.assertTrue(torch.all(scores >= 0))

    def test_secure_agg(self):
        sec = SecureAggregatorHelper(clip_norm=1.0, noise_std=0.01)
        w_global = {"weight": torch.ones(5, 5)}
        w_client = {"weight": torch.ones(5, 5) * 5.0}  # Large diff

        sanitized = sec.sanitize_weights(w_client, w_global)
        diff = torch.norm(sanitized["weight"] - w_global["weight"])
        # Delta should be clipped close to 1.0 + slight noise
        self.assertAlmostEqual(float(diff), 1.0, delta=0.2)

    def test_sdn_flow_mitigation(self):
        switch = OpenFlowSwitch(dpid="00:00:00:00:00:01", name="s1")
        mitigation = SDNMitigationEngine(self.sdn_cfg)

        meta = {"src_ip": "10.0.0.99", "dst_ip": "192.168.1.1", "protocol": "TCP", "dst_port": 80}
        rule = mitigation.generate_mitigation_rule(meta, action="DROP")
        switch.add_flow_rule(rule)

        # Matching packet
        pkt = {"src_ip": "10.0.0.99", "dst_ip": "192.168.1.1", "protocol": "TCP", "dst_port": 80, "length": 64}
        action = switch.process_packet(pkt)
        self.assertEqual(action, "DROP")
        self.assertEqual(switch.dropped_packets, 1)

        # Non-matching packet
        benign_pkt = {"src_ip": "10.0.0.1", "dst_ip": "192.168.1.1", "protocol": "TCP", "dst_port": 80, "length": 64}
        action2 = switch.process_packet(benign_pkt)
        self.assertEqual(action2, "TABLE_MISS")

    def test_metrics_evaluator(self):
        y_true = np.array([0, 0, 1, 1, 2, 2])
        # Higher scores for attacks
        scores = np.array([0.1, 0.2, 0.8, 0.9, 0.85, 0.95])
        res = IDSEvaluator.evaluate(y_true, scores, threshold=0.5)

        self.assertEqual(res["roc_auc"], 1.0)
        self.assertEqual(res["zero_day_detection_rate"], 1.0)
        self.assertEqual(res["known_attack_detection_rate"], 1.0)
        self.assertEqual(res["false_positive_rate"], 0.0)

    def test_federated_preprocessor_matches_centralized(self):
        rng = np.random.RandomState(7)
        c1 = rng.randn(40, 16) * 5.0 + 2.0
        c2 = rng.randn(60, 16) * 3.0 - 1.0

        central = FlowDataPreprocessor()
        central.fit(np.vstack([c1, c2]))

        fed = FlowDataPreprocessor()
        fed.fit_federated([c1, c2])

        self.assertTrue(np.allclose(fed.mean_, central.mean_, atol=1e-6))
        self.assertTrue(np.allclose(fed.scale_, central.scale_, atol=1e-6))

    def test_secure_agg_preserves_batchnorm_buffers_and_tracks_epsilon(self):
        sec = SecureAggregatorHelper(clip_norm=1.0, noise_std=0.05)
        w_global = {
            "layer.weight": torch.ones(4, 4),
            "bn.running_mean": torch.zeros(4),
            "bn.num_batches_tracked": torch.tensor(10, dtype=torch.long),
        }
        w_client = {
            "layer.weight": torch.ones(4, 4) * 5.0,
            "bn.running_mean": torch.tensor([1.0, 2.0, 3.0, 4.0]),
            "bn.num_batches_tracked": torch.tensor(15, dtype=torch.long),
        }
        sanitized = sec.sanitize_weights(w_client, w_global)
        self.assertTrue(torch.equal(sanitized["bn.running_mean"], w_client["bn.running_mean"]))
        self.assertTrue(torch.equal(sanitized["bn.num_batches_tracked"], w_client["bn.num_batches_tracked"]))
        eps = sec.estimate_epsilon(num_rounds=5, num_clients=3)
        self.assertGreater(eps, 0.0)
        self.assertLess(eps, float("inf"))

    def test_server_broadcasts_global_weights_after_round(self):
        env = SDNTrafficGenerator(self.data_cfg).generate_federated_environment()
        prep = FlowDataPreprocessor()
        prep.fit_federated(env["client_train_data"])
        loaders = [
            DataLoader(FlowDataset(prep.transform(raw)), batch_size=32, shuffle=True)
            for raw in env["client_train_data"]
        ]
        clients = [SDNClient(i, loaders[i], self.model_cfg, self.fed_cfg) for i in range(2)]
        server = FederatedServer(clients, self.model_cfg, self.fed_cfg)
        server.train_round(1)

        global_w = server.get_global_weights()
        for client in clients:
            cw = client.get_weights()
            for key in global_w:
                self.assertTrue(torch.allclose(cw[key].float(), global_w[key].float()))
        self.assertIn("dp_epsilon", server.round_history[-1])

    def test_switch_rule_ttl_expiration(self):
        sw = OpenFlowSwitch(dpid="00:00:00:00:00:09", name="s9")
        r_old = FlowRule(
            rule_id="old_rule",
            priority=100,
            match={"src_ip": "10.0.0.1"},
            action="DROP",
            created_at=100.0,
            idle_timeout=30,
            hard_timeout=60,
        )
        r_new = FlowRule(
            rule_id="new_rule",
            priority=100,
            match={"src_ip": "10.0.0.2"},
            action="DROP",
            created_at=150.0,
            idle_timeout=30,
            hard_timeout=60,
        )
        sw.add_flow_rule(r_old)
        sw.add_flow_rule(r_new)

        expired = sw.expire_stale_rules(now=160.0)
        self.assertEqual(expired, ["old_rule"])
        self.assertEqual([r.rule_id for r in sw.flow_table], ["new_rule"])

    def test_csv_loader(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "sample_ids.csv")
            headers = ["Flow Duration", "Total Fwd Packets", "Total Backward Packets", "Label"]
            rows = [
                [10.0, 12, 10, "BENIGN"],
                [12.0, 15, 11, "BENIGN"],
                [9.0, 10, 9, "BENIGN"],
                [2.0, 200, 1, "DDoS"],
                [300.0, 10, 5, "Slowloris"],
            ]
            with open(path, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(headers)
                writer.writerows(rows)

            env = load_csv_federated_environment(path, config=DataConfig(num_clients=2, seed=42), test_ratio=0.34)
            self.assertEqual(len(env["client_train_data"]), 2)
            self.assertEqual(env["test_features"].shape[1], 16)
            self.assertIn(1, env["test_labels"])
            self.assertIn(2, env["test_labels"])


if __name__ == "__main__":
    unittest.main()
