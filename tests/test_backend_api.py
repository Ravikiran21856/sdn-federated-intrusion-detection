"""
Integration & API Test Suite for the AEGISNET FastAPI Backend.
Tests health checks, HMAC Bearer authentication, RBAC, 4-tier defense pipeline,
Shannon port entropy triage, custom 16-feature flow scoring, OpenFlow rule lifecycle,
Federated Learning round synchronization, SQLite WAL audit trails, and WebSocket telemetry.
"""

import os
import json
import tempfile
import unittest
from fastapi.testclient import TestClient

import backend.main as backend_main
from backend.engine import AegisNetEngine


class TestAegisNetBackendAPI(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls._tmp_dir = tempfile.TemporaryDirectory()
        db_file = os.path.join(cls._tmp_dir.name, "test_aegisnet.db")
        os.environ["AEGISNET_DB_PATH"] = db_file
        backend_main._engine_instance = AegisNetEngine(
            db_path=db_file,
            samples_per_client=200,
            warmup_rounds=2,
        )
        cls.client = TestClient(backend_main.app)

    @classmethod
    def tearDownClass(cls):
        cls.client.close()
        backend_main._engine_instance = None
        cls._tmp_dir.cleanup()

    def _get_admin_headers(self):
        res = self.client.post("/api/login", json={"username": "admin", "password": "admin"})
        self.assertEqual(res.status_code, 200)
        token = res.json()["token"]
        return {"Authorization": f"Bearer {token}"}

    def test_health_and_dashboard(self):
        res = self.client.get("/api/health")
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data["status"], "healthy")
        self.assertIn("wal", data["database"].lower())
        self.assertGreaterEqual(data["fl_round"], 2)

        dash = self.client.get("/")
        self.assertEqual(dash.status_code, 200)
        self.assertIn("AegisNet", dash.text)

    def test_authentication_and_rbac(self):
        # Invalid credentials
        bad = self.client.post("/api/login", json={"username": "admin", "password": "wrong"})
        self.assertEqual(bad.status_code, 401)
        self.assertFalse(bad.json()["success"])

        # Valid admin login + /api/auth/me
        headers = self._get_admin_headers()
        me = self.client.get("/api/auth/me", headers=headers)
        self.assertEqual(me.status_code, 200)
        self.assertEqual(me.json()["role"], "SDN_ROOT_ADMIN")

        # Analyst cannot delete specific OpenFlow rule
        analyst_login = self.client.post("/api/login", json={"username": "analyst", "password": "analyst"})
        self.assertEqual(analyst_login.status_code, 200)
        analyst_headers = {"Authorization": f"Bearer {analyst_login.json()['token']}"}
        del_res = self.client.delete("/api/rules/nonexistent_rule", headers=analyst_headers)
        self.assertEqual(del_res.status_code, 403)

    def test_shannon_entropy_endpoint(self):
        # Bulk transfer (single port, large packets)
        bulk = self.client.post(
            "/api/entropy/analyze",
            json={"ports": [5432] * 25, "total_bytes": 35000.0, "total_packets": 25},
        )
        self.assertEqual(bulk.status_code, 200)
        self.assertEqual(bulk.json()["classification"], "BULK_WHITELIST")
        self.assertEqual(bulk.json()["entropy"], 0.0)

        # Port scan (many distinct ports)
        scan = self.client.post(
            "/api/entropy/analyze",
            json={"ports": list(range(20, 45)), "total_bytes": 1600.0, "total_packets": 25},
        )
        self.assertEqual(scan.status_code, 200)
        self.assertEqual(scan.json()["classification"], "PORT_SCAN_ALERT")
        self.assertGreater(scan.json()["entropy"], 3.5)

    def test_inject_traffic_and_rule_mitigation_lifecycle(self):
        # Clear state first
        self.client.post("/api/clear_rules")

        # 1. Inject benign bulk backup (should whitelist at Tier 2)
        b_res = self.client.post("/api/inject_traffic", json={"type": "bulk_backup", "domain": 2})
        self.assertEqual(b_res.status_code, 200)
        b_data = b_res.json()
        self.assertFalse(b_data["is_anomaly"])
        self.assertEqual(b_data["data_plane_action"], "FORWARD")
        self.assertIn("Shannon", b_data["tier_resolved"])

        # 2. Inject zero-day exploit (should be flagged & blocked with OpenFlow rule)
        z_res = self.client.post("/api/inject_traffic", json={"type": "zeroday_slowloris", "domain": 1})
        self.assertEqual(z_res.status_code, 200)
        z_data = z_res.json()
        self.assertTrue(z_data["is_anomaly"])
        self.assertTrue(z_data["mitigation_applied"])
        self.assertEqual(z_data["data_plane_action"], "DROP")
        rule_id = z_data["rule_id"]
        self.assertIsNotNone(rule_id)

        # 3. Verify rule appears in /api/rules
        rules_res = self.client.get("/api/rules")
        self.assertEqual(rules_res.status_code, 200)
        rule_ids = [r["rule_id"] for r in rules_res.json()]
        self.assertIn(rule_id, rule_ids)

        # 4. Admin can delete that specific rule
        headers = self._get_admin_headers()
        del_res = self.client.delete(f"/api/rules/{rule_id}", headers=headers)
        self.assertEqual(del_res.status_code, 200)
        self.assertEqual(del_res.json()["status"], "deleted")

        # 5. History persisted in SQLite
        hist_res = self.client.get("/api/history?limit=10")
        self.assertEqual(hist_res.status_code, 200)
        self.assertGreaterEqual(len(hist_res.json()), 2)

    def test_custom_flow_analysis(self):
        # Invalid vector length -> HTTP 422
        bad = self.client.post("/api/analyze_flow", json={"features": [1.0, 2.0, 3.0]})
        self.assertEqual(bad.status_code, 422)

        # Valid 16-dim extreme anomaly vector
        extreme_vec = [0.5, 500.0, 1.0, 32000.0, 40.0, 64000.0, 1000.0, 0.001, 0.0001, 0.99, 0.0, 0.4, 0.01, 10000.0, 20.0, 0.002]
        ok = self.client.post(
            "/api/analyze_flow",
            json={
                "features": extreme_vec,
                "domain_id": 3,
                "src_ip": "192.0.2.88",
                "dst_ip": "172.16.3.10",
                "protocol": "TCP",
                "dst_port": 443,
            },
        )
        self.assertEqual(ok.status_code, 200)
        self.assertTrue(ok.json()["is_anomaly"])
        self.assertEqual(ok.json()["data_plane_action"], "DROP")

    def test_federated_round_and_metrics(self):
        before = self.client.get("/api/status").json()["fl_round"]
        train_res = self.client.post("/api/train_round")
        self.assertEqual(train_res.status_code, 200)
        t_data = train_res.json()
        self.assertEqual(t_data["round"], before + 1)
        self.assertGreater(t_data["threshold"], 0.0)

        fed_metrics = self.client.get("/api/federated/metrics")
        self.assertEqual(fed_metrics.status_code, 200)
        self.assertEqual(fed_metrics.json()["aggregation_method"], "fedprox")
        self.assertEqual(fed_metrics.json()["current_round"], before + 1)

    def test_websocket_telemetry_stream(self):
        with self.client.websocket_connect("/ws/telemetry") as ws:
            initial = json.loads(ws.receive_text())
            self.assertEqual(initial["type"], "status_snapshot")
            self.assertIn("fl_round", initial["data"])

            ws.send_text("ping")
            pong = json.loads(ws.receive_text())
            self.assertEqual(pong["type"], "pong")

    def test_audit_logs(self):
        res = self.client.get("/api/audit?limit=20")
        self.assertEqual(res.status_code, 200)
        self.assertGreater(len(res.json()), 0)

    def test_quarantine_policy_and_rule_lifecycle_endpoints(self):
        extreme_vec = [0.5, 500.0, 1.0, 32000.0, 40.0, 64000.0, 1000.0, 0.001, 0.0001, 0.99, 0.0, 0.4, 0.01, 10000.0, 20.0, 0.002]
        res = self.client.post(
            "/api/analyze_flow",
            json={
                "features": extreme_vec,
                "domain_id": 2,
                "src_ip": "198.51.100.77",
                "dst_ip": "172.16.2.10",
                "protocol": "TCP",
                "dst_port": 8443,
                "mitigation_policy": "quarantine",
            },
        )
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertTrue(data["is_anomaly"])
        self.assertEqual(data["data_plane_action"], "QUARANTINE")
        self.assertIn("Quarantine", data["tier_resolved"])

        headers = self._get_admin_headers()
        exp = self.client.post("/api/rules/expire", headers=headers)
        self.assertEqual(exp.status_code, 200)
        self.assertIn("expired_count", exp.json())

        prune = self.client.post("/api/maintenance/prune?max_events=500&max_audit=500", headers=headers)
        self.assertEqual(prune.status_code, 200)
        self.assertIn("pruned_events", prune.json())

    def test_checkpoint_and_rule_db_hydration_on_restart(self):
        with tempfile.TemporaryDirectory() as tmp:
            db_file = os.path.join(tmp, "persist.db")
            eng1 = AegisNetEngine(db_path=db_file, samples_per_client=120, warmup_rounds=1)
            ckpt_path = os.path.join(tmp, "global_model.pt")
            self.assertTrue(os.path.exists(ckpt_path))

            ev = eng1.inject_traffic_flow("known_attack", domain_id=1)
            self.assertTrue(ev["mitigation_applied"])
            rule_id = ev["rule_id"]

            # Boot fresh engine against same DB & checkpoint
            eng2 = AegisNetEngine(db_path=db_file, samples_per_client=120, warmup_rounds=5)
            self.assertEqual(eng2.current_round, 1)  # Loaded checkpoint instead of retraining 5 rounds
            hydrated_ids = [r["rule_id"] for r in eng2.get_all_rules()]
            self.assertIn(rule_id, hydrated_ids)

    def test_strict_auth_mode(self):
        prev = os.environ.get("AEGISNET_STRICT_AUTH")
        os.environ["AEGISNET_STRICT_AUTH"] = "true"
        try:
            unauth = self.client.post("/api/train_round")
            self.assertEqual(unauth.status_code, 401)
            headers = self._get_admin_headers()
            auth = self.client.post("/api/train_round", headers=headers)
            self.assertEqual(auth.status_code, 200)
        finally:
            if prev is None:
                os.environ.pop("AEGISNET_STRICT_AUTH", None)
            else:
                os.environ["AEGISNET_STRICT_AUTH"] = prev

    def test_signup_login_email_and_logout_revocation(self):
        # 1. Password mismatch -> 422
        mismatch = self.client.post(
            "/api/signup",
            json={
                "username": "new_op1",
                "email": "new_op1@example.com",
                "display_name": "New Operator",
                "password": "Password123",
                "confirm_password": "DifferentPassword",
            },
        )
        self.assertEqual(mismatch.status_code, 422)

        # 2. Successful signup -> 201 + auto-login token + SOC_ANALYST role
        ok = self.client.post(
            "/api/signup",
            json={
                "username": "ravi_soc",
                "email": "ravi_soc@example.com",
                "display_name": "Ravi Kiran",
                "password": "SecurePassword9",
                "confirm_password": "SecurePassword9",
            },
        )
        self.assertEqual(ok.status_code, 201)
        data = ok.json()
        self.assertTrue(data["success"])
        self.assertEqual(data["username"], "ravi_soc")
        self.assertEqual(data["email"], "ravi_soc@example.com")
        self.assertEqual(data["role"], "SOC_ANALYST")
        signup_headers = {"Authorization": f"Bearer {data['token']}"}

        # 3. Token works on /api/auth/me
        me = self.client.get("/api/auth/me", headers=signup_headers)
        self.assertEqual(me.status_code, 200)
        self.assertEqual(me.json()["display_name"], "Ravi Kiran")

        # 4. Duplicate username & duplicate email -> 409
        dup_user = self.client.post(
            "/api/signup",
            json={
                "username": "ravi_soc",
                "email": "other@example.com",
                "display_name": "Dup User",
                "password": "SecurePassword9",
                "confirm_password": "SecurePassword9",
            },
        )
        self.assertEqual(dup_user.status_code, 409)

        dup_email = self.client.post(
            "/api/signup",
            json={
                "username": "other_user",
                "email": "ravi_soc@example.com",
                "display_name": "Dup Email",
                "password": "SecurePassword9",
                "confirm_password": "SecurePassword9",
            },
        )
        self.assertEqual(dup_email.status_code, 409)

        # 5. Signed-up SOC_ANALYST cannot delete admin OpenFlow rules -> 403
        deny = self.client.delete("/api/rules/nonexistent_rule", headers=signup_headers)
        self.assertEqual(deny.status_code, 403)

        # 6. Login with email works
        email_login = self.client.post(
            "/api/login",
            json={"username": "ravi_soc@example.com", "password": "SecurePassword9"},
        )
        self.assertEqual(email_login.status_code, 200)
        self.assertEqual(email_login.json()["username"], "ravi_soc")
        email_headers = {"Authorization": f"Bearer {email_login.json()['token']}"}

        # 7. Logout revokes Bearer token -> /api/auth/me returns 401
        out = self.client.post("/api/logout", headers=email_headers)
        self.assertEqual(out.status_code, 200)
        after_logout = self.client.get("/api/auth/me", headers=email_headers)
        self.assertEqual(after_logout.status_code, 401)

    def test_manual_rule_batch_summary_exports_and_user_management(self):
        headers = self._get_admin_headers()

        # 1. Admin installs a manual OpenFlow rule
        rule_res = self.client.post(
            "/api/rules",
            headers=headers,
            json={
                "domain_id": 1,
                "src_ip": "198.51.100.200",
                "dst_ip": "172.16.1.10",
                "protocol": "TCP",
                "dst_port": 22,
                "action": "DROP",
                "priority": 65000,
                "ttl": 120,
            },
        )
        self.assertEqual(rule_res.status_code, 201)
        created_rule_id = rule_res.json()["rule_id"]
        self.assertTrue(created_rule_id.startswith("manual_"))

        # 2. Batch flow analysis
        benign_vec = [5.0, 20.0, 22.0, 11000.0, 21000.0, 6400.0, 8.4, 0.12, 0.03, 0.04, 0.04, 0.0, 0.92, 640.0, 704.0, 0.91]
        extreme_vec = [0.5, 500.0, 1.0, 32000.0, 40.0, 64000.0, 1000.0, 0.001, 0.0001, 0.99, 0.0, 0.4, 0.01, 10000.0, 20.0, 0.002]
        batch_res = self.client.post(
            "/api/analyze_batch",
            json={
                "flows": [
                    {"features": benign_vec, "domain_id": 1, "src_ip": "10.1.5.10", "dst_port": 80},
                    {"features": extreme_vec, "domain_id": 2, "src_ip": "203.0.113.55", "dst_port": 443},
                ]
            },
        )
        self.assertEqual(batch_res.status_code, 200)
        b_data = batch_res.json()
        self.assertEqual(b_data["total_analyzed"], 2)
        self.assertGreaterEqual(b_data["anomalies_detected"], 1)

        # 3. Telemetry summary & exports
        summary = self.client.get("/api/metrics/summary")
        self.assertEqual(summary.status_code, 200)
        self.assertGreater(summary.json()["total_events"], 0)

        csv_res = self.client.get("/api/export/events.csv?limit=20")
        self.assertEqual(csv_res.status_code, 200)
        self.assertIn("anomaly_score", csv_res.text)

        rules_export = self.client.get("/api/export/rules.json")
        self.assertEqual(rules_export.status_code, 200)
        self.assertIn(created_rule_id, rules_export.text)

        # 4. Dataset evaluation & checkpoint save
        eval_res = self.client.post("/api/dataset/evaluate", json={"num_samples": 120})
        self.assertEqual(eval_res.status_code, 200)
        self.assertIn("roc_auc", eval_res.json()["metrics"])

        ckpt_res = self.client.post("/api/model/checkpoint", headers=headers)
        self.assertEqual(ckpt_res.status_code, 200)
        self.assertEqual(ckpt_res.json()["status"], "saved")
        self.assertTrue(os.path.exists(ckpt_res.json()["checkpoint_path"]))

        ablation_res = self.client.get("/api/ablation")
        self.assertEqual(ablation_res.status_code, 200)
        self.assertIsInstance(ablation_res.json(), list)

        # 5. Users list & self-service password change
        users_res = self.client.get("/api/users", headers=headers)
        self.assertEqual(users_res.status_code, 200)
        self.assertTrue(any(u["username"] == "admin" for u in users_res.json()))

        self.client.post(
            "/api/signup",
            json={
                "username": "pw_user",
                "email": "pw_user@example.com",
                "display_name": "Password Tester",
                "password": "OldPassword1",
                "confirm_password": "OldPassword1",
            },
        )
        pw_login = self.client.post("/api/login", json={"username": "pw_user", "password": "OldPassword1"})
        pw_headers = {"Authorization": f"Bearer {pw_login.json()['token']}"}
        chg = self.client.post(
            "/api/auth/change-password",
            headers=pw_headers,
            json={
                "current_password": "OldPassword1",
                "new_password": "NewPassword2",
                "confirm_new_password": "NewPassword2",
            },
        )
        self.assertEqual(chg.status_code, 200)
        relogin = self.client.post("/api/login", json={"username": "pw_user", "password": "NewPassword2"})
        self.assertEqual(relogin.status_code, 200)

    def test_signup_admin_role_demo_and_strict_mode(self):
        # Demo mode allows creating an SDN_ROOT_ADMIN account cleanly from the dashboard
        res = self.client.post(
            "/api/signup",
            json={
                "username": "admin_op2",
                "email": "admin_op2@example.com",
                "display_name": "Second Admin",
                "password": "AdminPassword123",
                "confirm_password": "AdminPassword123",
                "role": "SDN_ROOT_ADMIN",
            },
        )
        self.assertEqual(res.status_code, 201)
        self.assertEqual(res.json()["role"], "SDN_ROOT_ADMIN")

        # Strict mode requires invite code for SDN_ROOT_ADMIN signup
        prev = os.environ.get("AEGISNET_STRICT_AUTH")
        os.environ["AEGISNET_STRICT_AUTH"] = "true"
        try:
            blocked = self.client.post(
                "/api/signup",
                json={
                    "username": "admin_op3",
                    "email": "admin_op3@example.com",
                    "display_name": "Blocked Admin",
                    "password": "AdminPassword123",
                    "confirm_password": "AdminPassword123",
                    "role": "SDN_ROOT_ADMIN",
                },
            )
            self.assertEqual(blocked.status_code, 403)
        finally:
            if prev is None:
                os.environ.pop("AEGISNET_STRICT_AUTH", None)
            else:
                os.environ["AEGISNET_STRICT_AUTH"] = prev


if __name__ == "__main__":
    unittest.main()
