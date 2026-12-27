"""
SQLite WAL Persistence Layer for AEGISNET.
Stores telemetry events, OpenFlow mitigation rules, Federated Learning round history, and audit trails.
"""

import os
import json
import time
import sqlite3
import threading
from contextlib import contextmanager
from typing import List, Dict, Any, Optional

from config import OUTPUT_DIR

DEFAULT_DB_PATH = os.path.join(OUTPUT_DIR, "aegisnet.db")


class AegisDatabase:
    """
    Thread-safe SQLite database with Write-Ahead Logging (WAL) enabled for concurrent
    high-frequency telemetry reads/writes.
    """

    def __init__(self, db_path: str = DEFAULT_DB_PATH):
        self.db_path = db_path
        if db_path != ":memory:":
            os.makedirs(os.path.dirname(os.path.abspath(db_path)), exist_ok=True)
        self._lock = threading.RLock()
        self._persistent_conn = sqlite3.connect(db_path, check_same_thread=False) if db_path == ":memory:" else None
        self._init_schema()

    @contextmanager
    def _connect(self):
        with self._lock:
            if self._persistent_conn is not None:
                conn = self._persistent_conn
                conn.row_factory = sqlite3.Row
                try:
                    yield conn
                    conn.commit()
                except Exception:
                    conn.rollback()
                    raise
            else:
                conn = sqlite3.connect(self.db_path, timeout=15.0, check_same_thread=False)
                conn.row_factory = sqlite3.Row
                try:
                    conn.execute("PRAGMA journal_mode=WAL;")
                    conn.execute("PRAGMA synchronous=NORMAL;")
                    yield conn
                    conn.commit()
                except Exception:
                    conn.rollback()
                    raise
                finally:
                    conn.close()

    def _init_schema(self):
        with self._connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS flow_events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    domain_id INTEGER NOT NULL,
                    switch_name TEXT NOT NULL,
                    traffic_type TEXT NOT NULL,
                    src_ip TEXT NOT NULL,
                    dst_ip TEXT NOT NULL,
                    dst_port INTEGER NOT NULL,
                    protocol TEXT NOT NULL DEFAULT 'TCP',
                    anomaly_score REAL NOT NULL,
                    threshold REAL NOT NULL,
                    entropy REAL NOT NULL DEFAULT 0.0,
                    tier_resolved TEXT NOT NULL DEFAULT 'Tier 3 (Beta-VAE)',
                    is_anomaly INTEGER NOT NULL,
                    mitigation_applied INTEGER NOT NULL,
                    rule_id TEXT,
                    data_plane_action TEXT NOT NULL,
                    latency_ms REAL NOT NULL,
                    created_epoch REAL NOT NULL
                );

                CREATE TABLE IF NOT EXISTS openflow_rules (
                    rule_id TEXT PRIMARY KEY,
                    switch_name TEXT NOT NULL,
                    priority INTEGER NOT NULL,
                    match_json TEXT NOT NULL,
                    action TEXT NOT NULL,
                    packet_count INTEGER NOT NULL DEFAULT 0,
                    byte_count INTEGER NOT NULL DEFAULT 0,
                    ttl INTEGER NOT NULL DEFAULT 300,
                    created_at TEXT NOT NULL,
                    created_epoch REAL NOT NULL DEFAULT 0,
                    active INTEGER NOT NULL DEFAULT 1
                );

                CREATE TABLE IF NOT EXISTS fl_rounds (
                    round_num INTEGER PRIMARY KEY,
                    avg_client_loss REAL NOT NULL,
                    client_losses_json TEXT NOT NULL,
                    calibrated_threshold REAL NOT NULL,
                    dp_epsilon REAL,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS audit_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    actor TEXT NOT NULL,
                    action TEXT NOT NULL,
                    target TEXT NOT NULL,
                    details TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS users (
                    username TEXT PRIMARY KEY,
                    email TEXT UNIQUE,
                    display_name TEXT NOT NULL,
                    password_hash TEXT NOT NULL,
                    role TEXT NOT NULL DEFAULT 'SOC_ANALYST',
                    permissions_json TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    last_login_at TEXT
                );

                CREATE INDEX IF NOT EXISTS idx_flow_events_domain ON flow_events(domain_id);
                CREATE INDEX IF NOT EXISTS idx_flow_events_epoch ON flow_events(created_epoch DESC);
                CREATE INDEX IF NOT EXISTS idx_rules_active ON openflow_rules(active);
                CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);
                """
            )
            # Safe schema migrations for existing SQLite DBs
            rule_cols = {r[1] for r in conn.execute("PRAGMA table_info(openflow_rules)").fetchall()}
            if "created_epoch" not in rule_cols:
                conn.execute("ALTER TABLE openflow_rules ADD COLUMN created_epoch REAL NOT NULL DEFAULT 0")
            fl_cols = {r[1] for r in conn.execute("PRAGMA table_info(fl_rounds)").fetchall()}
            if "dp_epsilon" not in fl_cols:
                conn.execute("ALTER TABLE fl_rounds ADD COLUMN dp_epsilon REAL")

    def record_flow_event(self, event: Dict[str, Any]) -> int:
        with self._connect() as conn:
            cur = conn.execute(
                """
                INSERT INTO flow_events (
                    timestamp, domain_id, switch_name, traffic_type,
                    src_ip, dst_ip, dst_port, protocol,
                    anomaly_score, threshold, entropy, tier_resolved,
                    is_anomaly, mitigation_applied, rule_id,
                    data_plane_action, latency_ms, created_epoch
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    event["timestamp"],
                    event["domain_id"],
                    event["switch_name"],
                    event["traffic_type"],
                    event["src_ip"],
                    event["dst_ip"],
                    event["dst_port"],
                    event.get("protocol", "TCP"),
                    event["anomaly_score"],
                    event["threshold"],
                    event.get("entropy", 0.0),
                    event.get("tier_resolved", "Tier 3 (Beta-VAE)"),
                    1 if event["is_anomaly"] else 0,
                    1 if event["mitigation_applied"] else 0,
                    event.get("rule_id"),
                    event["data_plane_action"],
                    event["latency_ms"],
                    time.time(),
                ),
            )
            return int(cur.lastrowid)

    def get_flow_events(
        self,
        limit: int = 100,
        domain_id: Optional[int] = None,
        anomalies_only: bool = False,
    ) -> List[Dict[str, Any]]:
        query = "SELECT * FROM flow_events WHERE 1=1"
        params: List[Any] = []
        if domain_id is not None:
            query += " AND domain_id = ?"
            params.append(domain_id)
        if anomalies_only:
            query += " AND is_anomaly = 1"
        query += " ORDER BY id DESC LIMIT ?"
        params.append(limit)

        with self._connect() as conn:
            rows = conn.execute(query, params).fetchall()
            results = []
            for row in rows:
                results.append(
                    {
                        "id": row["id"],
                        "timestamp": row["timestamp"],
                        "domain_id": row["domain_id"],
                        "switch_name": row["switch_name"],
                        "traffic_type": row["traffic_type"],
                        "src_ip": row["src_ip"],
                        "dst_ip": row["dst_ip"],
                        "dst_port": row["dst_port"],
                        "protocol": row["protocol"],
                        "anomaly_score": row["anomaly_score"],
                        "threshold": row["threshold"],
                        "entropy": row["entropy"],
                        "tier_resolved": row["tier_resolved"],
                        "is_anomaly": bool(row["is_anomaly"]),
                        "mitigation_applied": bool(row["mitigation_applied"]),
                        "rule_id": row["rule_id"],
                        "data_plane_action": row["data_plane_action"],
                        "latency_ms": row["latency_ms"],
                    }
                )
            return results

    def upsert_openflow_rule(self, rule_dict: Dict[str, Any]):
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO openflow_rules (
                    rule_id, switch_name, priority, match_json, action,
                    packet_count, byte_count, ttl, created_at, created_epoch, active
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1)
                ON CONFLICT(rule_id) DO UPDATE SET
                    packet_count = excluded.packet_count,
                    byte_count = excluded.byte_count,
                    ttl = excluded.ttl,
                    active = 1
                """,
                (
                    rule_dict["rule_id"],
                    rule_dict["switch"],
                    rule_dict["priority"],
                    json.dumps(rule_dict["match"]),
                    rule_dict["action"],
                    rule_dict["packet_count"],
                    rule_dict["byte_count"],
                    rule_dict.get("ttl", 300),
                    rule_dict["created_at"],
                    rule_dict.get("created_epoch", time.time()),
                ),
            )

    def get_active_rules(self) -> List[Dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT rule_id, switch_name, priority, match_json, action,
                       packet_count, byte_count, ttl, created_at, created_epoch
                FROM openflow_rules
                WHERE active = 1
                ORDER BY priority DESC
                """
            ).fetchall()
            results = []
            for row in rows:
                results.append(
                    {
                        "rule_id": row["rule_id"],
                        "switch": row["switch_name"],
                        "priority": row["priority"],
                        "match": json.loads(row["match_json"]),
                        "action": row["action"],
                        "packet_count": row["packet_count"],
                        "byte_count": row["byte_count"],
                        "ttl": row["ttl"],
                        "created_at": row["created_at"],
                        "created_epoch": row["created_epoch"],
                    }
                )
            return results

    def deactivate_rule(self, rule_id: str) -> bool:
        with self._connect() as conn:
            cur = conn.execute(
                "UPDATE openflow_rules SET active = 0 WHERE rule_id = ? AND active = 1",
                (rule_id,),
            )
            return cur.rowcount > 0

    def clear_all_rules(self) -> int:
        with self._connect() as conn:
            cur = conn.execute("UPDATE openflow_rules SET active = 0 WHERE active = 1")
            return cur.rowcount

    def record_fl_round(
        self,
        round_num: int,
        avg_loss: float,
        client_losses: List[float],
        threshold: float,
        dp_epsilon: Optional[float] = None,
    ):
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO fl_rounds (round_num, avg_client_loss, client_losses_json, calibrated_threshold, dp_epsilon, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                ON CONFLICT(round_num) DO UPDATE SET
                    avg_client_loss = excluded.avg_client_loss,
                    client_losses_json = excluded.client_losses_json,
                    calibrated_threshold = excluded.calibrated_threshold,
                    dp_epsilon = excluded.dp_epsilon
                """,
                (
                    round_num,
                    avg_loss,
                    json.dumps(client_losses),
                    threshold,
                    dp_epsilon,
                    time.strftime("%Y-%m-%d %H:%M:%S"),
                ),
            )

    def get_fl_rounds(self) -> List[Dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT round_num, avg_client_loss, client_losses_json, calibrated_threshold, dp_epsilon, created_at FROM fl_rounds ORDER BY round_num ASC"
            ).fetchall()
            return [
                {
                    "round": row["round_num"],
                    "avg_client_loss": row["avg_client_loss"],
                    "client_losses": json.loads(row["client_losses_json"]),
                    "threshold": row["calibrated_threshold"],
                    "dp_epsilon": row["dp_epsilon"],
                    "created_at": row["created_at"],
                }
                for row in rows
            ]

    def prune_old_records(self, max_events: int = 10000, max_audit: int = 5000) -> Dict[str, int]:
        """Retains only the most recent flow_events and audit_logs rows to cap DB growth."""
        with self._connect() as conn:
            ev_cur = conn.execute(
                """
                DELETE FROM flow_events
                WHERE id NOT IN (SELECT id FROM flow_events ORDER BY id DESC LIMIT ?)
                """,
                (max_events,),
            )
            au_cur = conn.execute(
                """
                DELETE FROM audit_logs
                WHERE id NOT IN (SELECT id FROM audit_logs ORDER BY id DESC LIMIT ?)
                """,
                (max_audit,),
            )
            return {"pruned_events": ev_cur.rowcount, "pruned_audit_logs": au_cur.rowcount}

    def record_audit_log(self, actor: str, action: str, target: str, details: str):
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO audit_logs (timestamp, actor, action, target, details)
                VALUES (?, ?, ?, ?, ?)
                """,
                (time.strftime("%Y-%m-%d %H:%M:%S"), actor, action, target, details),
            )

    def get_audit_logs(self, limit: int = 50) -> List[Dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT id, timestamp, actor, action, target, details FROM audit_logs ORDER BY id DESC LIMIT ?",
                (limit,),
            ).fetchall()
            return [dict(r) for r in rows]

    def get_journal_mode(self) -> str:
        with self._connect() as conn:
            row = conn.execute("PRAGMA journal_mode;").fetchone()
            return str(row[0]) if row else "unknown"

    def create_user(
        self,
        username: str,
        email: Optional[str],
        display_name: str,
        password_hash: str,
        role: str = "SOC_ANALYST",
        permissions: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        perms = permissions if permissions is not None else ["view_telemetry", "analyze_flow"]
        created_at = time.strftime("%Y-%m-%d %H:%M:%S")
        norm_user = username.strip().lower()
        norm_email = email.strip().lower() if email else None
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO users (
                    username, email, display_name, password_hash,
                    role, permissions_json, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    norm_user,
                    norm_email,
                    display_name.strip(),
                    password_hash,
                    role,
                    json.dumps(perms),
                    created_at,
                ),
            )
        return {
            "username": norm_user,
            "email": norm_email,
            "display_name": display_name.strip(),
            "role": role,
            "permissions": perms,
            "created_at": created_at,
        }

    def get_user_by_identifier(self, identifier: str) -> Optional[Dict[str, Any]]:
        ident = identifier.strip().lower()
        if not ident:
            return None
        with self._connect() as conn:
            row = conn.execute(
                """
                SELECT username, email, display_name, password_hash,
                       role, permissions_json, created_at, last_login_at
                FROM users
                WHERE username = ? OR email = ?
                LIMIT 1
                """,
                (ident, ident),
            ).fetchone()
            if not row:
                return None
            return {
                "username": row["username"],
                "email": row["email"],
                "display_name": row["display_name"],
                "password_hash": row["password_hash"],
                "role": row["role"],
                "permissions": json.loads(row["permissions_json"]),
                "created_at": row["created_at"],
                "last_login_at": row["last_login_at"],
            }

    def user_exists(self, username: str, email: Optional[str] = None) -> Dict[str, bool]:
        norm_user = username.strip().lower()
        norm_email = email.strip().lower() if email else None
        with self._connect() as conn:
            u_row = conn.execute(
                "SELECT 1 FROM users WHERE username = ? LIMIT 1", (norm_user,)
            ).fetchone()
            e_row = None
            if norm_email:
                e_row = conn.execute(
                    "SELECT 1 FROM users WHERE email = ? LIMIT 1", (norm_email,)
                ).fetchone()
            return {"username": u_row is not None, "email": e_row is not None}

    def update_last_login(self, username: str):
        with self._connect() as conn:
            conn.execute(
                "UPDATE users SET last_login_at = ? WHERE username = ?",
                (time.strftime("%Y-%m-%d %H:%M:%S"), username.strip().lower()),
            )

    def update_user_password(self, username: str, new_password_hash: str) -> bool:
        with self._connect() as conn:
            cur = conn.execute(
                "UPDATE users SET password_hash = ? WHERE username = ?",
                (new_password_hash, username.strip().lower()),
            )
            return cur.rowcount > 0

    def list_users(self) -> List[Dict[str, Any]]:
        """Lists registered operator accounts without exposing password hashes."""
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT username, email, display_name, role, permissions_json, created_at, last_login_at
                FROM users
                ORDER BY created_at ASC
                """
            ).fetchall()
            return [
                {
                    "username": r["username"],
                    "email": r["email"],
                    "display_name": r["display_name"],
                    "role": r["role"],
                    "permissions": json.loads(r["permissions_json"]),
                    "created_at": r["created_at"],
                    "last_login_at": r["last_login_at"],
                }
                for r in rows
            ]

    def get_telemetry_summary(self) -> Dict[str, Any]:
        """Computes aggregated telemetry statistics directly from SQLite WAL tables."""
        with self._connect() as conn:
            agg = conn.execute(
                """
                SELECT
                    COUNT(*) AS total_events,
                    COALESCE(SUM(CASE WHEN is_anomaly = 1 THEN 1 ELSE 0 END), 0) AS anomalies_detected,
                    COALESCE(SUM(CASE WHEN is_anomaly = 0 THEN 1 ELSE 0 END), 0) AS benign_count,
                    COALESCE(SUM(CASE WHEN is_anomaly = 1 AND LOWER(traffic_type) LIKE '%zero-day%' THEN 1 ELSE 0 END), 0) AS zero_day_count,
                    COALESCE(AVG(latency_ms), 0.0) AS avg_latency_ms
                FROM flow_events
                """
            ).fetchone()

            domain_rows = conn.execute(
                """
                SELECT
                    domain_id,
                    COUNT(*) AS total_flows,
                    COALESCE(SUM(CASE WHEN is_anomaly = 1 THEN 1 ELSE 0 END), 0) AS anomalies,
                    COALESCE(AVG(anomaly_score), 0.0) AS avg_score
                FROM flow_events
                GROUP BY domain_id
                ORDER BY domain_id ASC
                """
            ).fetchall()

            tier_rows = conn.execute(
                """
                SELECT tier_resolved AS tier, COUNT(*) AS count
                FROM flow_events
                GROUP BY tier_resolved
                ORDER BY count DESC
                """
            ).fetchall()

            return {
                "total_events": int(agg["total_events"]),
                "anomalies_detected": int(agg["anomalies_detected"]),
                "benign_count": int(agg["benign_count"]),
                "zero_day_count": int(agg["zero_day_count"]),
                "avg_latency_ms": round(float(agg["avg_latency_ms"]), 3),
                "domain_breakdown": [
                    {
                        "domain_id": int(r["domain_id"]),
                        "total_flows": int(r["total_flows"]),
                        "anomalies": int(r["anomalies"]),
                        "avg_score": round(float(r["avg_score"]), 4),
                    }
                    for r in domain_rows
                ],
                "tier_breakdown": [
                    {"tier": r["tier"], "count": int(r["count"])}
                    for r in tier_rows
                ],
            }
