"""
Authentication and Role-Based Access Control (RBAC) for AEGISNET.
Implements HMAC-SHA256 signed Bearer tokens and FastAPI security dependencies.
"""

import os
import hmac
import json
import time
import base64
import hashlib
from typing import Optional, Dict, List
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from backend.schemas import UserInfo

# Signing key (configurable via environment variable for production deployments)
_SECRET_KEY = os.environ.get("AEGISNET_SECRET_KEY", "aegisnet-sdn-federated-ids-dev-key-2026").encode("utf-8")
_TOKEN_TTL_SEC = 86400  # 24 hours

_bearer_scheme = HTTPBearer(auto_error=False)

# Built-in demo / operator registry (passwords hashed with PBKDF2-HMAC-SHA256)
_SALT = os.environ.get("AEGISNET_PWD_SALT", "aegisnet_v2_salt_").encode("utf-8")
_PBKDF2_ITERS = 100_000


def _hash_password(password: str) -> str:
    return hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), _SALT, _PBKDF2_ITERS).hex()


_USERS_DB: Dict[str, Dict] = {
    "admin": {
        "password_hashes": {
            _hash_password("admin"),
            _hash_password("admin123"),
            _hash_password("aegisnet2026"),
        },
        "display_name": "Administrator",
        "role": "SDN_ROOT_ADMIN",
        "permissions": ["all", "fl_train", "mitigate", "purge_rules", "view_telemetry"],
    },
    "analyst": {
        "password_hashes": {
            _hash_password("analyst"),
            _hash_password("analyst123"),
        },
        "display_name": "SOC Analyst",
        "role": "SOC_ANALYST",
        "permissions": ["view_telemetry", "analyze_flow"],
    },
}


def authenticate_user(username: str, password: str) -> Optional[UserInfo]:
    """
    Validates username and password against stored SHA-256 digests using constant-time comparison.
    """
    record = _USERS_DB.get(username.strip())
    if not record:
        return None

    candidate_hash = _hash_password(password)
    if any(hmac.compare_digest(candidate_hash, expected) for expected in record["password_hashes"]):
        return UserInfo(
            username=username.strip(),
            display_name=record["display_name"],
            role=record["role"],
            permissions=list(record["permissions"]),
        )
    return None


def _b64url_encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def _b64url_decode(data: str) -> bytes:
    padding = "=" * (-len(data) % 4)
    return base64.urlsafe_b64decode(data + padding)


def create_access_token(user: UserInfo, expires_sec: int = _TOKEN_TTL_SEC) -> str:
    """
    Creates an HMAC-SHA256 signed token containing user identity, role, and expiry.
    """
    header = _b64url_encode(json.dumps({"alg": "HS256", "typ": "AEGIS"}).encode("utf-8"))
    payload_obj = {
        "sub": user.username,
        "name": user.display_name,
        "role": user.role,
        "perms": user.permissions,
        "iat": int(time.time()),
        "exp": int(time.time()) + expires_sec,
    }
    payload = _b64url_encode(json.dumps(payload_obj, separators=(",", ":")).encode("utf-8"))
    signing_input = f"{header}.{payload}".encode("ascii")
    sig = hmac.new(_SECRET_KEY, signing_input, hashlib.sha256).digest()
    return f"{header}.{payload}.{_b64url_encode(sig)}"


def verify_access_token(token: str) -> Optional[UserInfo]:
    """
    Verifies HMAC-SHA256 signature and expiration of a Bearer token.
    """
    try:
        parts = token.split(".")
        if len(parts) != 3:
            return None
        header_b64, payload_b64, sig_b64 = parts
        signing_input = f"{header_b64}.{payload_b64}".encode("ascii")
        expected_sig = hmac.new(_SECRET_KEY, signing_input, hashlib.sha256).digest()
        provided_sig = _b64url_decode(sig_b64)
        if not hmac.compare_digest(expected_sig, provided_sig):
            return None

        payload_obj = json.loads(_b64url_decode(payload_b64).decode("utf-8"))
        if payload_obj.get("exp", 0) < time.time():
            return None

        return UserInfo(
            username=payload_obj["sub"],
            display_name=payload_obj.get("name", payload_obj["sub"]),
            role=payload_obj["role"],
            permissions=payload_obj.get("perms", []),
        )
    except Exception:
        return None


def get_optional_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(_bearer_scheme),
) -> Optional[UserInfo]:
    """
    Returns authenticated UserInfo if a valid Bearer token is provided, otherwise None.
    """
    if not credentials:
        return None
    return verify_access_token(credentials.credentials)


def require_authenticated_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(_bearer_scheme),
) -> UserInfo:
    """
    Enforces presence of a valid Bearer token; raises HTTP 401 otherwise.
    """
    if not credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing Bearer authentication token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    user = verify_access_token(credentials.credentials)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired authentication token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user


def require_admin_user(user: UserInfo = Depends(require_authenticated_user)) -> UserInfo:
    """
    Enforces SDN_ROOT_ADMIN privileges; raises HTTP 403 for non-admin roles.
    """
    if user.role != "SDN_ROOT_ADMIN" and "all" not in user.permissions:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Administrator privileges (SDN_ROOT_ADMIN) required for this operation",
        )
    return user


def get_operator_or_demo_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(_bearer_scheme),
) -> Optional[UserInfo]:
    """
    When AEGISNET_STRICT_AUTH is enabled ('1', 'true', 'yes'), requires a valid Bearer token.
    Otherwise falls back to optional auth so local demos and tests remain frictionless.
    """
    strict = os.environ.get("AEGISNET_STRICT_AUTH", "false").strip().lower() in {"1", "true", "yes"}
    if strict:
        return require_authenticated_user(credentials)
    if not credentials:
        return None
    return verify_access_token(credentials.credentials)
