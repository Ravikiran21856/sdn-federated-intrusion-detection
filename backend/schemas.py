"""
Pydantic v2 Request & Response Schemas for the AEGISNET Backend API.
"""

from typing import List, Dict, Any, Optional, Literal
from pydantic import BaseModel, Field, field_validator


class LoginRequest(BaseModel):
    username: str = Field(..., min_length=1, max_length=128, description="Operator username or email")
    password: str = Field(..., min_length=1, max_length=128, description="Operator password")


class SignupRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=32, description="Unique username (letters, digits, _, ., -)")
    email: str = Field(..., min_length=5, max_length=128, description="Operator email address")
    display_name: str = Field(..., min_length=2, max_length=64, description="Full or display name")
    password: str = Field(..., min_length=6, max_length=128, description="Password (min 6 characters)")
    confirm_password: Optional[str] = Field(default=None, max_length=128, description="Optional password confirmation")
    role: Literal["SOC_ANALYST", "SDN_ROOT_ADMIN"] = Field(
        default="SOC_ANALYST",
        description="Requested operator role (SOC_ANALYST or SDN_ROOT_ADMIN)",
    )
    invite_code: Optional[str] = Field(
        default=None,
        max_length=64,
        description="Optional admin invite code when AEGISNET_STRICT_AUTH is enabled",
    )

    @field_validator("username")
    @classmethod
    def validate_username(cls, v: str) -> str:
        import re
        cleaned = v.strip().lower()
        if not re.fullmatch(r"[a-z0-9_.-]{3,32}", cleaned):
            raise ValueError("Username must be 3-32 characters using letters, numbers, '_', '.', or '-'")
        return cleaned

    @field_validator("email")
    @classmethod
    def validate_email(cls, v: str) -> str:
        import re
        cleaned = v.strip().lower()
        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", cleaned):
            raise ValueError("Please provide a valid email address")
        return cleaned

    @field_validator("display_name")
    @classmethod
    def validate_display_name(cls, v: str) -> str:
        cleaned = v.strip()
        if len(cleaned) < 2:
            raise ValueError("Display name must be at least 2 characters")
        return cleaned

    @field_validator("confirm_password")
    @classmethod
    def check_passwords_match(cls, v: Optional[str], info) -> Optional[str]:
        if v is not None and "password" in info.data and v != info.data["password"]:
            raise ValueError("Passwords do not match")
        return v


class UserInfo(BaseModel):
    username: str
    display_name: str
    role: str
    permissions: List[str]
    email: Optional[str] = None


class LoginResponse(BaseModel):
    success: bool
    token: Optional[str] = None
    access_token: Optional[str] = None
    token_type: str = "bearer"
    username: Optional[str] = None
    email: Optional[str] = None
    user: Optional[str] = None
    role: Optional[str] = None
    permissions: List[str] = Field(default_factory=list)
    error: Optional[str] = None


class LogoutResponse(BaseModel):
    success: bool
    message: str


TrafficType = Literal[
    "benign",
    "bulk_backup",
    "known_attack",
    "zeroday_slowloris",
    "zeroday_covert",
    "port_scan",
]


class InjectTrafficRequest(BaseModel):
    type: TrafficType = Field(default="benign", description="Simulated SDN traffic profile")
    domain: int = Field(default=1, ge=1, le=3, description="Target SDN domain ID (1..3)")


class CustomFlowAnalyzeRequest(BaseModel):
    features: List[float] = Field(
        ...,
        min_length=16,
        max_length=16,
        description="16-dimensional SDN flow telemetry feature vector matching DataConfig.feature_names",
    )
    domain_id: int = Field(default=1, ge=1, le=3, description="SDN Domain ID (1..3)")
    src_ip: str = Field(default="10.1.50.10", description="Source IPv4 address")
    dst_ip: str = Field(default="172.16.1.10", description="Destination IPv4 address")
    protocol: Literal["TCP", "UDP", "ICMP"] = Field(default="TCP", description="Transport protocol")
    dst_port: int = Field(default=443, ge=0, le=65535, description="Destination TCP/UDP port")
    port_sequence: Optional[List[int]] = Field(
        default=None,
        description="Optional sequence of observed destination ports for Tier-2 Shannon entropy check",
    )
    mitigation_policy: Literal["auto", "drop", "quarantine"] = Field(
        default="auto",
        description="Reactive mitigation action policy when an anomaly is detected",
    )


class FlowEventResponse(BaseModel):
    id: int
    timestamp: str
    domain_id: int
    switch_name: str
    traffic_type: str
    src_ip: str
    dst_ip: str
    dst_port: int
    protocol: str = "TCP"
    anomaly_score: float
    threshold: float
    entropy: float = 0.0
    tier_resolved: str = "Tier 3 (Beta-VAE)"
    is_anomaly: bool
    mitigation_applied: bool
    rule_id: Optional[str] = None
    data_plane_action: str
    latency_ms: float


class SwitchStatusResponse(BaseModel):
    dpid: str
    name: str
    domain_id: int
    controller_name: str
    rules_count: int
    forwarded_pkts: int
    dropped_pkts: int


class FLRoundRecord(BaseModel):
    round: int
    avg_client_loss: float
    client_losses: List[float]
    threshold: Optional[float] = None
    dp_epsilon: Optional[float] = None


class SystemStatusResponse(BaseModel):
    fl_round: int
    threshold: float
    total_forwarded: int
    total_dropped: int
    active_rules_count: int
    num_domains: int
    switches: List[SwitchStatusResponse]
    fl_history: List[Dict[str, Any]]


class FlowRuleResponse(BaseModel):
    switch: str
    rule_id: str
    priority: int
    match: Dict[str, Any]
    action: str
    packet_count: int
    byte_count: int
    created_at: str
    ttl: int = 300


class TrainRoundResponse(BaseModel):
    round: int
    loss: float
    threshold: float
    dp_epsilon: Optional[float] = None
    client_losses: List[float] = Field(default_factory=list)


class ClearRulesResponse(BaseModel):
    status: str
    cleared_rules: int = 0


class DeleteRuleResponse(BaseModel):
    status: str
    rule_id: str


class ExpireRulesResponse(BaseModel):
    expired_count: int
    expired_rule_ids: List[str] = Field(default_factory=list)


class PruneResponse(BaseModel):
    pruned_events: int
    pruned_audit_logs: int


class EntropyAnalyzeRequest(BaseModel):
    ports: List[int] = Field(..., min_length=1, description="Sequence of destination ports")
    total_bytes: float = Field(default=64000.0, ge=0.0)
    total_packets: float = Field(default=50.0, ge=1.0)


class EntropyAnalyzeResponse(BaseModel):
    entropy: float
    unique_ports: int
    sample_count: int
    avg_packet_bytes: float
    classification: str
    reason: str


class FederatedMetricsResponse(BaseModel):
    current_round: int
    aggregation_method: str
    fedprox_mu: float
    dp_clip_norm: float
    dp_noise_std: float
    dp_epsilon: Optional[float] = None
    calibrated_threshold: float
    num_clients: int
    rounds: List[Dict[str, Any]]


class AuditLogEntry(BaseModel):
    id: int
    timestamp: str
    actor: str
    action: str
    target: str
    details: str


class HealthResponse(BaseModel):
    status: str
    version: str
    device: str
    database: str
    fl_round: int
    threshold: float
    uptime_sec: float
    active_ws_clients: int


class ChangePasswordRequest(BaseModel):
    current_password: str = Field(..., min_length=1, max_length=128)
    new_password: str = Field(..., min_length=6, max_length=128)
    confirm_new_password: Optional[str] = Field(default=None, max_length=128)

    @field_validator("confirm_new_password")
    @classmethod
    def check_new_passwords_match(cls, v: Optional[str], info) -> Optional[str]:
        if v is not None and "new_password" in info.data and v != info.data["new_password"]:
            raise ValueError("New passwords do not match")
        return v


class PublicUserRecord(BaseModel):
    username: str
    email: Optional[str] = None
    display_name: str
    role: str
    permissions: List[str]
    created_at: str
    last_login_at: Optional[str] = None


class CreateRuleRequest(BaseModel):
    domain_id: int = Field(default=1, ge=1, le=3, description="Target SDN Domain (1..3)")
    src_ip: str = Field(..., min_length=3, max_length=64)
    dst_ip: str = Field(..., min_length=3, max_length=64)
    protocol: Literal["TCP", "UDP", "ICMP"] = Field(default="TCP")
    dst_port: int = Field(default=443, ge=0, le=65535)
    action: Literal["DROP", "QUARANTINE", "FORWARD"] = Field(default="DROP")
    priority: int = Field(default=65535, ge=1, le=65535)
    ttl: int = Field(default=300, ge=5, le=86400)


class BatchFlowAnalyzeRequest(BaseModel):
    flows: List[CustomFlowAnalyzeRequest] = Field(..., min_length=1, max_length=256)


class BatchFlowAnalyzeResponse(BaseModel):
    total_analyzed: int
    anomalies_detected: int
    mitigations_applied: int
    results: List[FlowEventResponse]


class DatasetEvalRequest(BaseModel):
    csv_path: Optional[str] = Field(
        default=None,
        description="Optional path to CIC-IDS2017/InSDN CSV file; uses synthetic multi-domain benchmark if omitted",
    )
    num_samples: int = Field(default=400, ge=50, le=10000)


class DatasetEvalResponse(BaseModel):
    source: str
    sample_count: int
    threshold: float
    metrics: Dict[str, Any]


class TelemetrySummaryResponse(BaseModel):
    total_events: int
    anomalies_detected: int
    benign_count: int
    zero_day_count: int
    avg_latency_ms: float
    active_rules_count: int
    total_forwarded: int
    total_dropped: int
    fl_round: int
    threshold: float
    domain_breakdown: List[Dict[str, Any]]
    tier_breakdown: List[Dict[str, Any]]


class CheckpointResponse(BaseModel):
    status: str
    checkpoint_path: Optional[str] = None
    preprocessor_path: Optional[str] = None
    fl_round: int
    threshold: float
