"""
Authentication and Role-Based Access Control (RBAC) for AEGISNET.
Implements per-user salted PBKDF2-HMAC-SHA256 password hashing, SQLite-backed
user registration/login, HMAC-SHA256 Bearer tokens with jti revocation, and
sliding-window login rate limiting.
"""

import os
import hmac
import json
import time
import base64
import hashlib
import secrets
import threading
from collections import defaultdict, deque
from typing import Optional, Dict, List, Any, Tuple
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from backend.schemas import UserInfo, SignupRequest

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

# Signing key (configurable via environment variable for production deployments)
_SECRET_KEY = os.environ.get("AEGISNET_SECRET_KEY", "aegisnet-sdn-federated-ids-dev-key-2026").encode("utf-8")
_TOKEN_TTL_SEC = 86400  # 24 hours
_PBKDF2_ITERS = 100_000

_bearer_scheme = HTTPBearer(auto_error=False)

# Thread-safe token revocation set & failed-login rate limiter
_state_lock = threading.RLock()
_REVOKED_JTIS: Dict[str, float] = {}
_FAILED_LOGINS: Dict[str, deque] = defaultdict(deque)
_RATE_LIMIT_MAX_ATTEMPTS = int(os.environ.get("AEGISNET_LOGIN_MAX_ATTEMPTS", "15"))
_RATE_LIMIT_WINDOW_SEC = 60.0

# Built-in default demo accounts seeded into SQLite on first boot
_DEFAULT_ACCOUNTS: List[Dict[str, Any]] = [
    {
        "username": "admin",
        "email": "admin@aegisnet.local",
        "password": os.environ.get("AEGISNET_ADMIN_PASSWORD", "admin"),
        "display_name": "Administrator",
        "role": "SDN_ROOT_ADMIN",
        "permissions": ["all", "fl_train", "mitigate", "purge_rules", "view_telemetry"],
    },
    {
        "username": "analyst",
        "email": "analyst@aegisnet.local",
        "password": os.environ.get("AEGISNET_ANALYST_PASSWORD", "analyst"),
        "display_name": "SOC Analyst",
        "role": "SOC_ANALYST",
        "permissions": ["view_telemetry", "analyze_flow"],
    },
]

# Legacy alternate demo passwords accepted strictly for seeded built-in accounts
_DEMO_ALT_PASSWORDS: Dict[str, Tuple[str, ...]] = {
    "admin": ("admin123", "aegisnet2026"),
    "analyst": ("analyst123",),
}


def hash_password(password: str, salt_hex: Optional[str] = None) -> str:
    """Hashes a password with PBKDF2-HMAC-SHA256 and a random per-user 16-byte salt."""
    salt = salt_hex if salt_hex else secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        bytes.fromhex(salt),
        _PBKDF2_ITERS,
    ).hex()
    return f"pbkdf2_sha256${_PBKDF2_ITERS}${salt}${digest}"


def verify_password(password: str, stored_hash: str) -> bool:
    """Verifies a plaintext password against a stored PBKDF2 hash in constant time."""
    try:
        scheme, iters_str, salt_hex, expected_digest = stored_hash.split("$", 3)
        if scheme != "pbkdf2_sha256":
            return False
        iters = int(iters_str)
        candidate = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            bytes.fromhex(salt_hex),
            iters,
        ).hex()
        return hmac.compare_digest(candidate, expected_digest)
    except Exception:
        return False


def seed_default_users(db: Any):
    """Seeds default admin/analyst accounts into SQLite if they do not already exist."""
    for acct in _DEFAULT_ACCOUNTS:
        exists = db.user_exists(acct["username"], acct["email"])
        if not exists["username"]:
            db.create_user(
                username=acct["username"],
                email=acct["email"],
                display_name=acct["display_name"],
                password_hash=hash_password(acct["password"]),
                role=acct["role"],
                permissions=acct["permissions"],
            )


def register_user(db: Any, req: SignupRequest) -> UserInfo:
    """
    Creates a new operator account in SQLite. Defaults to SOC_ANALYST; allows
    SDN_ROOT_ADMIN in local demo mode or when the configured invite code is supplied.
    Raises HTTP 409 Conflict if the username or email is already registered.
    """
    exists = db.user_exists(req.username, req.email)
    if exists["username"]:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Username '{req.username}' is already registered.",
        )
    if exists["email"]:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Email '{req.email}' is already registered.",
        )

    role = getattr(req, "role", "SOC_ANALYST") or "SOC_ANALYST"
    if role == "SDN_ROOT_ADMIN":
        strict = os.environ.get("AEGISNET_STRICT_AUTH", "false").strip().lower() in {"1", "true", "yes"}
        expected_code = os.environ.get("AEGISNET_ADMIN_INVITE_CODE", "AEGISNET-ADMIN")
        provided_code = getattr(req, "invite_code", None) or ""
        if strict and not hmac.compare_digest(provided_code, expected_code):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Valid admin invite code required to register an SDN_ROOT_ADMIN account in strict mode.",
            )
        permissions = ["all", "fl_train", "mitigate", "purge_rules", "view_telemetry"]
    else:
        role = "SOC_ANALYST"
        permissions = ["view_telemetry", "analyze_flow"]

    created = db.create_user(
        username=req.username,
        email=req.email,
        display_name=req.display_name,
        password_hash=hash_password(req.password),
        role=role,
        permissions=permissions,
    )
    return UserInfo(
        username=created["username"],
        display_name=created["display_name"],
        role=created["role"],
        permissions=list(created["permissions"]),
        email=created["email"],
    )


def authenticate_user(username: str, password: str, db: Any = None) -> Optional[UserInfo]:
    """
    Authenticates by username or email against SQLite (when provided) or built-in defaults.
    """
    ident = username.strip().lower()
    if db is not None:
        record = db.get_user_by_identifier(ident)
        if not record:
            return None
        valid = verify_password(password, record["password_hash"])
        if not valid and record["username"] in _DEMO_ALT_PASSWORDS:
            valid = any(
                hmac.compare_digest(password, alt)
                for alt in _DEMO_ALT_PASSWORDS[record["username"]]
            )
        if valid:
            db.update_last_login(record["username"])
            return UserInfo(
                username=record["username"],
                display_name=record["display_name"],
                role=record["role"],
                permissions=list(record["permissions"]),
                email=record.get("email"),
            )
        return None

    for acct in _DEFAULT_ACCOUNTS:
        if ident in {acct["username"], acct["email"]}:
            accepted = (acct["password"],) + _DEMO_ALT_PASSWORDS.get(acct["username"], ())
            if any(hmac.compare_digest(password, p) for p in accepted):
                return UserInfo(
                    username=acct["username"],
                    display_name=acct["display_name"],
                    role=acct["role"],
                    permissions=list(acct["permissions"]),
                    email=acct["email"],
                )
    return None


def check_login_rate_limit(key: str) -> bool:
    """Returns True if allowed, False if caller exceeded failed login rate limit."""
    now = time.time()
    with _state_lock:
        dq = _FAILED_LOGINS[key]
        while dq and now - dq[0] > _RATE_LIMIT_WINDOW_SEC:
            dq.popleft()
        return len(dq) < _RATE_LIMIT_MAX_ATTEMPTS


def record_failed_login(key: str):
    with _state_lock:
        _FAILED_LOGINS[key].append(time.time())


def clear_failed_logins(key: str):
    with _state_lock:
        _FAILED_LOGINS.pop(key, None)


def _b64url_encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def _b64url_decode(data: str) -> bytes:
    padding = "=" * (-len(data) % 4)
    return base64.urlsafe_b64decode(data + padding)


def _prune_revoked_locked(now: float):
    expired = [jti for jti, exp in _REVOKED_JTIS.items() if exp < now]
    for jti in expired:
        _REVOKED_JTIS.pop(jti, None)


def create_access_token(user: UserInfo, expires_sec: int = _TOKEN_TTL_SEC) -> str:
    """Creates an HMAC-SHA256 signed token containing identity, role, email, jti, and expiry."""
    now = int(time.time())
    header = _b64url_encode(json.dumps({"alg": "HS256", "typ": "AEGIS"}).encode("utf-8"))
    payload_obj = {
        "sub": user.username,
        "name": user.display_name,
        "email": user.email,
        "role": user.role,
        "perms": user.permissions,
        "jti": secrets.token_hex(12),
        "iat": now,
        "exp": now + expires_sec,
    }
    payload = _b64url_encode(json.dumps(payload_obj, separators=(",", ":")).encode("utf-8"))
    signing_input = f"{header}.{payload}".encode("ascii")
    sig = hmac.new(_SECRET_KEY, signing_input, hashlib.sha256).digest()
    return f"{header}.{payload}.{_b64url_encode(sig)}"


def _decode_token_payload(token: str) -> Optional[Dict[str, Any]]:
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
        return payload_obj
    except Exception:
        return None


def verify_access_token(token: str) -> Optional[UserInfo]:
    """Verifies HMAC-SHA256 signature, expiration, and server-side revocation list."""
    payload_obj = _decode_token_payload(token)
    if not payload_obj:
        return None

    jti = payload_obj.get("jti")
    if jti:
        with _state_lock:
            _prune_revoked_locked(time.time())
            if jti in _REVOKED_JTIS:
                return None

    return UserInfo(
        username=payload_obj["sub"],
        display_name=payload_obj.get("name", payload_obj["sub"]),
        role=payload_obj["role"],
        permissions=payload_obj.get("perms", []),
        email=payload_obj.get("email"),
    )


def revoke_token(token: str) -> bool:
    """Adds a token's jti to the server revocation list until its natural expiration."""
    payload_obj = _decode_token_payload(token)
    if not payload_obj:
        return False
    jti = payload_obj.get("jti")
    exp = float(payload_obj.get("exp", time.time() + _TOKEN_TTL_SEC))
    if not jti:
        return False
    with _state_lock:
        _prune_revoked_locked(time.time())
        _REVOKED_JTIS[jti] = exp
    return True


def get_optional_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(_bearer_scheme),
) -> Optional[UserInfo]:
    if not credentials:
        return None
    return verify_access_token(credentials.credentials)


def require_authenticated_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(_bearer_scheme),
) -> UserInfo:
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
            detail="Invalid, expired, or revoked authentication token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user


def require_admin_user(user: UserInfo = Depends(require_authenticated_user)) -> UserInfo:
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


def change_user_password(db: Any, username: str, current_password: str, new_password: str) -> bool:
    """Verifies current credentials and updates the operator's salted PBKDF2 password hash."""
    verified = authenticate_user(username, current_password, db=db)
    if not verified:
        return False
    return db.update_user_password(verified.username, hash_password(new_password))
