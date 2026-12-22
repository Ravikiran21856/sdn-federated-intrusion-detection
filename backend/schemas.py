"""
Pydantic v2 Request & Response Schemas for the AEGISNET Backend API.
"""

from typing import List, Dict, Any, Optional, Literal
from pydantic import BaseModel, Field


class LoginRequest(BaseModel):
    username: str = Field(..., min_length=1, max_length=64, description="Operator username")
    password: str = Field(..., min_length=1, max_length=128, description="Operator password")


class UserInfo(BaseModel):
    username: str
    display_name: str
    role: str
    permissions: List[str]


class LoginResponse(BaseModel):
    success: bool
    token: Optional[str] = None
    access_token: Optional[str] = None
    token_type: str = "bearer"
    user: Optional[str] = None
    role: Optional[str] = None
    permissions: List[str] = Field(default_factory=list)
    error: Optional[str] = None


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
