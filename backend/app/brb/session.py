"""Our mini-app session cookie: ``base64url(sub).expiry.hmac``.

Stateless and signed with ``EYE_SESSION_SECRET`` (HMAC-SHA256), so it needs
no session table; the bank document asks for a Secure, HttpOnly, SameSite
cookie rather than anything in the URL.
"""

from __future__ import annotations

import base64
import binascii
import hashlib
import hmac
import time

SESSION_COOKIE = "eye_session"


def _sig(payload: str, secret: str) -> str:
    mac = hmac.new(secret.encode(), payload.encode(), hashlib.sha256).digest()
    return base64.urlsafe_b64encode(mac).decode().rstrip("=")


def sign_session(sub: str, secret: str, *, ttl_s: int, now: float | None = None) -> str:
    issued = time.time() if now is None else now
    encoded_sub = base64.urlsafe_b64encode(sub.encode()).decode().rstrip("=")
    payload = f"{encoded_sub}.{int(issued + ttl_s)}"
    return f"{payload}.{_sig(payload, secret)}"


def read_session(value: str, secret: str, *, now: float | None = None) -> str | None:
    """The ``sub`` of a valid, unexpired session; ``None`` for anything else."""
    parts = value.split(".")
    if len(parts) != 3:
        return None
    encoded_sub, expiry, sig = parts
    payload = f"{encoded_sub}.{expiry}"
    try:
        if not hmac.compare_digest(_sig(payload, secret).encode(), sig.encode("ascii")):
            return None
        if (time.time() if now is None else now) >= int(expiry):
            return None
        padded = encoded_sub + "=" * (-len(encoded_sub) % 4)
        sub = base64.urlsafe_b64decode(padded).decode()
    except (UnicodeError, ValueError, binascii.Error):
        return None
    return sub or None
