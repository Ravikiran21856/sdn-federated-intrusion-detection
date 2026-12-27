"""
AEGISNET Production FastAPI Backend Application.
Provides REST API endpoints, HMAC Bearer Token Auth, SQLite WAL Telemetry Persistence,
real-time WebSocket streaming, and serves the Glassmorphism SOC Web Console.
"""

import os
import sys
import json
import time
import asyncio
from contextlib import asynccontextmanager
from typing import List, Optional, Set, Dict, Any
from fastapi import FastAPI, Depends, HTTPException, Request, WebSocket, WebSocketDisconnect, Query, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.staticfiles import StaticFiles

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from backend import __version__
from backend.engine import AegisNetEngine
from backend.database import DEFAULT_DB_PATH
from backend.auth import (
    authenticate_user,
    register_user,
    change_user_password,
    create_access_token,
    revoke_token,
    check_login_rate_limit,
    record_failed_login,
    clear_failed_logins,
    get_operator_or_demo_user,
    require_authenticated_user,
    require_admin_user,
)
from backend.schemas import (
    LoginRequest,
    SignupRequest,
    ChangePasswordRequest,
    PublicUserRecord,
    LoginResponse,
    LogoutResponse,
    UserInfo,
    InjectTrafficRequest,
    CustomFlowAnalyzeRequest,
    BatchFlowAnalyzeRequest,
    BatchFlowAnalyzeResponse,
    CreateRuleRequest,
    DatasetEvalRequest,
    DatasetEvalResponse,
    TelemetrySummaryResponse,
    CheckpointResponse,
    FlowEventResponse,
    SystemStatusResponse,
    FlowRuleResponse,
    TrainRoundResponse,
    ClearRulesResponse,
    DeleteRuleResponse,
    ExpireRulesResponse,
    PruneResponse,
    EntropyAnalyzeRequest,
    EntropyAnalyzeResponse,
    FederatedMetricsResponse,
    AuditLogEntry,
    HealthResponse,
)


class TelemetryConnectionManager:
    """Manages active WebSocket SOC telemetry subscribers."""

    def __init__(self):
        self.active_connections: Set[WebSocket] = set()

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.add(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.discard(websocket)

    async def broadcast(self, message: dict):
        stale = []
        payload = json.dumps(message)
        for conn in list(self.active_connections):
            try:
                await conn.send_text(payload)
            except Exception:
                stale.append(conn)
        for conn in stale:
            self.active_connections.discard(conn)


ws_manager = TelemetryConnectionManager()
_engine_instance: Optional[AegisNetEngine] = None


def get_engine() -> AegisNetEngine:
    global _engine_instance
    if _engine_instance is None:
        db_path = os.environ.get("AEGISNET_DB_PATH", DEFAULT_DB_PATH)
        _engine_instance = AegisNetEngine(db_path=db_path)
    return _engine_instance


async def _ttl_reaper_loop(interval_sec: float):
    while True:
        await asyncio.sleep(interval_sec)
        eng = get_engine()
        result = eng.expire_stale_rules()
        if result["expired_count"] > 0:
            await ws_manager.broadcast({"type": "rules_expired", "data": result})


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize engine cleanly on startup
    get_engine()
    sweep_interval = float(os.environ.get("AEGISNET_TTL_SWEEP_SEC", "15"))
    reaper_task = asyncio.create_task(_ttl_reaper_loop(sweep_interval)) if sweep_interval > 0 else None
    try:
        yield
    finally:
        if reaper_task is not None:
            reaper_task.cancel()
            try:
                await reaper_task
            except asyncio.CancelledError:
                pass


app = FastAPI(
    title="AEGISNET SDN Federated IDS API",
    description=(
        "Backend control plane for Zero-Day Exploit Detection in SDN Environments via "
        "Federated Beta-VAE, Shannon Port Entropy, and OpenFlow 1.3 Reactive Mitigation."
    ),
    version=__version__,
    lifespan=lifespan,
)

_cors_env = os.environ.get("AEGISNET_CORS_ORIGINS", "http://127.0.0.1:8080,http://localhost:8080")
_cors_origins = [o.strip() for o in _cors_env.split(",") if o.strip()]
_allow_creds = "*" not in _cors_origins

app.add_middleware(
    CORSMiddleware,
    allow_origins=_cors_origins,
    allow_credentials=_allow_creds,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount figures & output folders if present
figures_dir = os.path.join(ROOT_DIR, "docs", "figures")
if os.path.isdir(figures_dir):
    app.mount("/figures", StaticFiles(directory=figures_dir), name="figures")

output_dir = os.path.join(ROOT_DIR, "output")
if os.path.isdir(output_dir):
    app.mount("/output", StaticFiles(directory=output_dir), name="output")


# ---------------------------------------------------------------------------
# Frontend Static Entrypoints
# ---------------------------------------------------------------------------
@app.get("/", include_in_schema=False)
@app.get("/index.html", include_in_schema=False)
async def serve_dashboard():
    web_index = os.path.join(ROOT_DIR, "web", "index.html")
    if os.path.exists(web_index):
        return FileResponse(web_index)
    root_index = os.path.join(ROOT_DIR, "index.html")
    if os.path.exists(root_index):
        return FileResponse(root_index)
    raise HTTPException(status_code=404, detail="Dashboard index.html not found")


# ---------------------------------------------------------------------------
# Health & Auth Endpoints
# ---------------------------------------------------------------------------
@app.get("/api/health", response_model=HealthResponse, tags=["System"])
def health_check():
    eng = get_engine()
    return HealthResponse(
        status="healthy",
        version=__version__,
        device=eng.device.upper(),
        database=f"sqlite ({eng.db.get_journal_mode()})",
        fl_round=eng.current_round,
        threshold=round(float(eng.threshold), 4),
        uptime_sec=round(time.time() - eng.start_time, 2),
        active_ws_clients=len(ws_manager.active_connections),
    )


_logout_bearer = HTTPBearer(auto_error=False)


@app.post("/api/signup", response_model=LoginResponse, status_code=status.HTTP_201_CREATED, tags=["Authentication"])
@app.post("/api/register", response_model=LoginResponse, status_code=status.HTTP_201_CREATED, tags=["Authentication"])
def signup(req: SignupRequest):
    eng = get_engine()
    user = register_user(eng.db, req)
    token = create_access_token(user)
    eng.db.record_audit_log(
        user.username,
        "SIGNUP_SUCCESS",
        "AUTH",
        f"email={user.email}, role={user.role}",
    )
    return LoginResponse(
        success=True,
        token=token,
        access_token=token,
        token_type="bearer",
        username=user.username,
        email=user.email,
        user=user.display_name,
        role=user.role,
        permissions=user.permissions,
    )


@app.post("/api/login", response_model=LoginResponse, tags=["Authentication"])
def login(req: LoginRequest, request: Request):
    eng = get_engine()
    client_host = request.client.host if request.client else "unknown"
    rate_key = f"{client_host}:{req.username.strip().lower()}"
    if not check_login_rate_limit(rate_key):
        return JSONResponse(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            content={
                "success": False,
                "error": "Too many failed login attempts. Please wait a minute and try again.",
            },
        )

    user = authenticate_user(req.username, req.password, db=eng.db)
    if not user:
        record_failed_login(rate_key)
        eng.db.record_audit_log(req.username, "LOGIN_FAILED", "AUTH", f"Invalid credentials from {client_host}")
        return JSONResponse(
            status_code=status.HTTP_401_UNAUTHORIZED,
            content={
                "success": False,
                "error": "Invalid username/email or password.",
            },
        )

    clear_failed_logins(rate_key)
    token = create_access_token(user)
    eng.db.record_audit_log(user.username, "LOGIN_SUCCESS", "AUTH", f"Role={user.role}")
    return LoginResponse(
        success=True,
        token=token,
        access_token=token,
        token_type="bearer",
        username=user.username,
        email=user.email,
        user=user.display_name,
        role=user.role,
        permissions=user.permissions,
    )


@app.post("/api/logout", response_model=LogoutResponse, tags=["Authentication"])
def logout(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(_logout_bearer),
    user: UserInfo = Depends(require_authenticated_user),
):
    eng = get_engine()
    if credentials:
        revoke_token(credentials.credentials)
    eng.db.record_audit_log(user.username, "LOGOUT", "AUTH", "Bearer token revoked")
    return LogoutResponse(success=True, message="Signed out and token revoked.")


@app.get("/api/auth/me", response_model=UserInfo, tags=["Authentication"])
def get_current_operator(user: UserInfo = Depends(require_authenticated_user)):
    return user


@app.post("/api/auth/change-password", response_model=LogoutResponse, tags=["Authentication"])
def update_operator_password(
    req: ChangePasswordRequest,
    user: UserInfo = Depends(require_authenticated_user),
):
    eng = get_engine()
    if not change_user_password(eng.db, user.username, req.current_password, req.new_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Current password is incorrect.",
        )
    eng.db.record_audit_log(user.username, "PASSWORD_CHANGED", "AUTH", "Operator updated password")
    return LogoutResponse(success=True, message="Password updated successfully.")


@app.get("/api/users", response_model=List[PublicUserRecord], tags=["Authentication"])
def list_operators(admin: UserInfo = Depends(require_admin_user)):
    eng = get_engine()
    return eng.db.list_users()


# ---------------------------------------------------------------------------
# Telemetry, Rules & Mitigation Endpoints
# ---------------------------------------------------------------------------
@app.get("/api/status", response_model=SystemStatusResponse, tags=["Telemetry"])
def get_system_status():
    eng = get_engine()
    return eng.get_status()


@app.get("/api/rules", response_model=List[FlowRuleResponse], tags=["OpenFlow Rules"])
def list_openflow_rules():
    eng = get_engine()
    return eng.get_all_rules()


@app.post("/api/rules", response_model=FlowRuleResponse, status_code=status.HTTP_201_CREATED, tags=["OpenFlow Rules"])
async def install_manual_rule(
    req: CreateRuleRequest,
    admin: UserInfo = Depends(require_admin_user),
):
    eng = get_engine()
    rule = eng.install_manual_rule(
        domain_id=req.domain_id,
        src_ip=req.src_ip,
        dst_ip=req.dst_ip,
        protocol=req.protocol,
        dst_port=req.dst_port,
        action=req.action,
        priority=req.priority,
        ttl=req.ttl,
        actor=admin.username,
    )
    await ws_manager.broadcast({"type": "rule_installed", "data": rule})
    return rule


@app.delete("/api/rules/{rule_id}", response_model=DeleteRuleResponse, tags=["OpenFlow Rules"])
def remove_openflow_rule(rule_id: str, admin: UserInfo = Depends(require_admin_user)):
    eng = get_engine()
    removed = eng.delete_rule(rule_id, actor=admin.username)
    if not removed:
        raise HTTPException(status_code=404, detail=f"OpenFlow rule '{rule_id}' not found")
    return DeleteRuleResponse(status="deleted", rule_id=rule_id)


@app.post("/api/rules/expire", response_model=ExpireRulesResponse, tags=["OpenFlow Rules"])
async def expire_stale_rules(admin: UserInfo = Depends(require_admin_user)):
    eng = get_engine()
    res = eng.expire_stale_rules(actor=admin.username)
    if res["expired_count"] > 0:
        await ws_manager.broadcast({"type": "rules_expired", "data": res})
    return res


@app.post("/api/clear_rules", response_model=ClearRulesResponse, tags=["OpenFlow Rules"])
def clear_flow_tables(user: Optional[UserInfo] = Depends(get_operator_or_demo_user)):
    eng = get_engine()
    actor = user.username if user else "dashboard_operator"
    return eng.clear_flow_tables(actor=actor)


@app.get("/api/history", response_model=List[FlowEventResponse], tags=["Telemetry"])
def get_flow_history(
    limit: int = Query(default=50, ge=1, le=500),
    domain_id: Optional[int] = Query(default=None, ge=1, le=3),
    anomalies_only: bool = Query(default=False),
):
    eng = get_engine()
    return eng.db.get_flow_events(limit=limit, domain_id=domain_id, anomalies_only=anomalies_only)


@app.post("/api/inject_traffic", response_model=FlowEventResponse, tags=["Detection Pipeline"])
async def inject_traffic(
    req: InjectTrafficRequest,
    user: Optional[UserInfo] = Depends(get_operator_or_demo_user),
):
    eng = get_engine()
    actor = user.username if user else "stream_simulator"
    event = eng.inject_traffic_flow(req.type, req.domain, actor=actor)
    await ws_manager.broadcast({"type": "flow_event", "data": event})
    return event


@app.post("/api/analyze_flow", response_model=FlowEventResponse, tags=["Detection Pipeline"])
async def analyze_custom_flow(
    req: CustomFlowAnalyzeRequest,
    user: Optional[UserInfo] = Depends(get_operator_or_demo_user),
):
    eng = get_engine()
    event = eng.analyze_custom_flow(
        features=req.features,
        domain_id=req.domain_id,
        src_ip=req.src_ip,
        dst_ip=req.dst_ip,
        protocol=req.protocol,
        dst_port=req.dst_port,
        port_sequence=req.port_sequence,
        mitigation_policy=req.mitigation_policy,
    )
    await ws_manager.broadcast({"type": "flow_event", "data": event})
    return event


@app.post("/api/analyze_batch", response_model=BatchFlowAnalyzeResponse, tags=["Detection Pipeline"])
async def analyze_batch_flows(
    req: BatchFlowAnalyzeRequest,
    user: Optional[UserInfo] = Depends(get_operator_or_demo_user),
):
    eng = get_engine()
    results = [
        eng.analyze_custom_flow(
            features=item.features,
            domain_id=item.domain_id,
            src_ip=item.src_ip,
            dst_ip=item.dst_ip,
            protocol=item.protocol,
            dst_port=item.dst_port,
            port_sequence=item.port_sequence,
            mitigation_policy=item.mitigation_policy,
        )
        for item in req.flows
    ]
    anomalies = sum(1 for r in results if r["is_anomaly"])
    mitigations = sum(1 for r in results if r["mitigation_applied"])
    await ws_manager.broadcast(
        {
            "type": "batch_analyzed",
            "data": {
                "total_analyzed": len(results),
                "anomalies_detected": anomalies,
                "mitigations_applied": mitigations,
            },
        }
    )
    return BatchFlowAnalyzeResponse(
        total_analyzed=len(results),
        anomalies_detected=anomalies,
        mitigations_applied=mitigations,
        results=results,
    )


@app.post("/api/dataset/evaluate", response_model=DatasetEvalResponse, tags=["Detection Pipeline"])
def evaluate_dataset(
    req: DatasetEvalRequest,
    user: Optional[UserInfo] = Depends(get_operator_or_demo_user),
):
    eng = get_engine()
    actor = user.username if user else "operator"
    try:
        return eng.evaluate_dataset(csv_path=req.csv_path, num_samples=req.num_samples, actor=actor)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))


@app.post("/api/entropy/analyze", response_model=EntropyAnalyzeResponse, tags=["Detection Pipeline"])
def analyze_port_entropy(req: EntropyAnalyzeRequest):
    eng = get_engine()
    return eng.entropy_analyzer.evaluate_flow(
        ports=req.ports,
        total_bytes=req.total_bytes,
        total_packets=req.total_packets,
    )


# ---------------------------------------------------------------------------
# Federated Learning & Audit Endpoints
# ---------------------------------------------------------------------------
@app.post("/api/train_round", response_model=TrainRoundResponse, tags=["Federated Learning"])
async def trigger_federated_round(user: Optional[UserInfo] = Depends(get_operator_or_demo_user)):
    eng = get_engine()
    actor = user.username if user else "dashboard_operator"
    res = eng.train_next_fl_round(actor=actor)
    await ws_manager.broadcast({"type": "fl_round_completed", "data": res})
    return res


@app.get("/api/federated/metrics", response_model=FederatedMetricsResponse, tags=["Federated Learning"])
def get_federated_metrics():
    eng = get_engine()
    return eng.get_federated_metrics()


@app.get("/api/metrics/summary", response_model=TelemetrySummaryResponse, tags=["Telemetry"])
def get_telemetry_summary():
    eng = get_engine()
    return eng.get_telemetry_summary()


@app.get("/api/export/events.csv", tags=["Telemetry"])
def export_events_csv(limit: int = Query(default=500, ge=1, le=5000)):
    eng = get_engine()
    csv_body = eng.export_events_csv(limit=limit)
    return Response(
        content=csv_body,
        media_type="text/csv",
        headers={"Content-Disposition": 'attachment; filename="aegisnet_events.csv"'},
    )


@app.get("/api/export/rules.json", tags=["OpenFlow Rules"])
def export_rules_json():
    eng = get_engine()
    rules_body = json.dumps(eng.get_all_rules(), indent=2)
    return Response(
        content=rules_body,
        media_type="application/json",
        headers={"Content-Disposition": 'attachment; filename="aegisnet_openflow_rules.json"'},
    )


@app.post("/api/model/checkpoint", response_model=CheckpointResponse, tags=["Federated Learning"])
def save_model_checkpoint(admin: UserInfo = Depends(require_admin_user)):
    eng = get_engine()
    return eng.save_checkpoint_bundle(actor=admin.username)


@app.get("/api/ablation", response_model=List[Dict[str, Any]], tags=["Federated Learning"])
def get_ablation_benchmarks():
    eng = get_engine()
    return eng.get_ablation_benchmarks()


@app.get("/api/audit", response_model=List[AuditLogEntry], tags=["System"])
def get_audit_logs(limit: int = Query(default=50, ge=1, le=200)):
    eng = get_engine()
    return eng.db.get_audit_logs(limit=limit)


@app.post("/api/maintenance/prune", response_model=PruneResponse, tags=["System"])
def prune_database(
    max_events: int = Query(default=10000, ge=100, le=500000),
    max_audit: int = Query(default=5000, ge=50, le=100000),
    admin: UserInfo = Depends(require_admin_user),
):
    eng = get_engine()
    res = eng.db.prune_old_records(max_events=max_events, max_audit=max_audit)
    eng.db.record_audit_log(
        actor=admin.username,
        action="DB_PRUNE",
        target="SQLITE_STORE",
        details=f"pruned_events={res['pruned_events']}, pruned_audit_logs={res['pruned_audit_logs']}",
    )
    return res


# ---------------------------------------------------------------------------
# Real-Time WebSocket Telemetry Stream
# ---------------------------------------------------------------------------
@app.websocket("/ws/telemetry")
async def websocket_telemetry(websocket: WebSocket):
    await ws_manager.connect(websocket)
    eng = get_engine()
    try:
        # Send immediate initial state snapshot
        await websocket.send_text(
            json.dumps({"type": "status_snapshot", "data": eng.get_status()})
        )
        while True:
            # Keep alive and respond to client ping or status requests
            msg = await websocket.receive_text()
            if msg.strip().lower() == "ping":
                await websocket.send_text(json.dumps({"type": "pong", "ts": time.time()}))
            elif msg.strip().lower() == "status":
                await websocket.send_text(
                    json.dumps({"type": "status_snapshot", "data": eng.get_status()})
                )
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)
    except Exception:
        ws_manager.disconnect(websocket)


def run_server(host: str = "127.0.0.1", port: int = 8080):
    import uvicorn

    print(f"[*] Starting AEGISNET FastAPI Backend at http://{host}:{port}")
    print(f"[*] Interactive API Docs (Swagger UI) at http://{host}:{port}/docs")
    uvicorn.run("backend.main:app", host=host, port=port, log_level="info")


if __name__ == "__main__":
    cli_port = int(sys.argv[1]) if len(sys.argv) > 1 else 8080
    run_server(port=cli_port)
