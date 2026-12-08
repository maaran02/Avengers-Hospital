"""Demonstration authentication helpers for Doctor Portal.

Clearly distinguished from production authentication: issues HMAC-signed tokens
for synthetic demonstration doctor accounts only.
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import time
from typing import Any

from backend.app.core.config import get_settings


def _sign(payload_b64: str, secret: str) -> str:
    return hmac.new(secret.encode("utf-8"), payload_b64.encode("utf-8"), hashlib.sha256).hexdigest()


def create_demo_token(doctor_id: str, username: str) -> str:
    settings = get_settings()
    exp = int(time.time()) + settings.doctor_session_ttl_minutes * 60
    payload = {"doctor_id": doctor_id, "username": username, "exp": exp, "demo": True}
    payload_b64 = base64.urlsafe_b64encode(json.dumps(payload).encode("utf-8")).decode("ascii")
    sig = _sign(payload_b64, settings.doctor_demo_secret)
    return f"{payload_b64}.{sig}"


def verify_demo_token(token: str) -> dict[str, Any] | None:
    if not token or "." not in token:
        return None
    try:
        payload_b64, sig = token.split(".", 1)
        settings = get_settings()
        expected = _sign(payload_b64, settings.doctor_demo_secret)
        if not hmac.compare_digest(sig, expected):
            return None
        payload = json.loads(base64.urlsafe_b64decode(payload_b64.encode("ascii")).decode("utf-8"))
        if int(payload.get("exp", 0)) < int(time.time()):
            return None
        return payload
    except Exception:
        return None
