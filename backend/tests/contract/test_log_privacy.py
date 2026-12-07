"""Logs must not carry patient-linked values (log privacy review, 2026-12).

Vercel keeps every stdout line, and anyone with log access reads it. Three
places used to write values that identify a patient, a photo or a phone:

1. SQLAlchemy errors print the bound parameters (patient codes, photo hashes)
   inside the exception text, which ``logger.exception`` copies to the log.
2. The predict dedup-failure line printed the photo's SHA-256, which links a
   log line to one exact photo.
3. The rate limiter's ``new_bucket`` line printed the client IP and the full
   ``X-Forwarded-For`` chain.

Each test plants a known value and checks that it never reaches a log record.
"""

from __future__ import annotations

import hashlib
import logging
from pathlib import Path
from typing import Any

import pytest

from tests.contract.conftest import upload


def _rendered(records: list[logging.LogRecord]) -> str:
    """Every record as a handler would write it, traceback included."""
    formatter = logging.Formatter("%(name)s %(levelname)s %(message)s")
    return "\n".join(formatter.format(r) for r in records)


# --------------------------------------------------------------------------
# 1. SQL errors hide their bound values
# --------------------------------------------------------------------------
def test_sql_errors_do_not_carry_bound_values(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    from sqlalchemy import exc as sa_exc
    from sqlalchemy import text

    from tests.contract._appkit import purge_app_modules

    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{tmp_path / 'privacy.db'}")
    monkeypatch.setenv("EYE_STORAGE_DIR", str(tmp_path / "storage"))
    purge_app_modules()
    from app.config import get_settings

    get_settings.cache_clear()
    import app.db.base as db_base

    sentinel = "P-PRIVATE-7731"
    try:
        engine = db_base.get_engine()
        with pytest.raises(sa_exc.DBAPIError) as info:
            with engine.connect() as conn:
                conn.execute(
                    text("SELECT * FROM no_such_table WHERE code = :code"),
                    {"code": sentinel},
                )
        assert sentinel not in str(info.value)
    finally:
        db_base.dispose_engine()
        purge_app_modules()


def test_postgres_engine_hides_bound_values(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """Production runs on Postgres; creating the engine never connects."""
    from tests.contract._appkit import purge_app_modules

    monkeypatch.setenv("DATABASE_URL", "postgres://u:p@localhost:5432/eye")
    monkeypatch.setenv("EYE_STORAGE_DIR", str(tmp_path / "storage"))
    purge_app_modules()
    from app.config import get_settings

    get_settings.cache_clear()
    import app.db.base as db_base

    try:
        assert db_base.get_engine().hide_parameters is True
    finally:
        db_base.dispose_engine()
        purge_app_modules()


# --------------------------------------------------------------------------
# 2. the predict dedup-failure line has no photo hash
# --------------------------------------------------------------------------
def _explode(*args: Any, **kwargs: Any) -> None:
    raise RuntimeError("database unavailable")


def test_dedup_failure_log_has_no_photo_hash(
    client: Any,
    refer_jpeg_bytes: bytes,
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    caplog.set_level(logging.INFO, logger="eyedetect")
    monkeypatch.setattr("app.api.predict._lookup_replay", _explode)

    response = client.post("/api/v1/predict", files=upload(refer_jpeg_bytes))

    assert response.status_code == 500
    assert response.json()["error"] == "inference_error"
    failure = [r for r in caplog.records if "dedup lookup failed" in r.getMessage()]
    assert failure, "the dedup failure must still be logged"
    digest = hashlib.sha256(refer_jpeg_bytes).hexdigest()
    assert digest not in _rendered(caplog.records)
    assert digest[:12] not in _rendered(caplog.records)


# --------------------------------------------------------------------------
# 3. the rate limiter logs no IP address
# --------------------------------------------------------------------------
_CLIENT_IP = "203.0.113.77"
_FORWARDED = "198.51.100.23, 192.0.2.41"


@pytest.mark.asyncio
async def test_rate_limit_new_bucket_log_has_no_ip(
    caplog: pytest.LogCaptureFixture,
) -> None:
    from app.core.rate_limit import RateLimitMiddleware

    caplog.set_level(logging.INFO, logger="eyedetect")

    async def inner(scope, receive, send):  # noqa: ANN001
        await send({"type": "http.response.start", "status": 200, "headers": []})
        await send({"type": "http.response.body", "body": b"ok"})

    middleware = RateLimitMiddleware(
        inner,
        path_prefix="/api/v1",
        max_requests=3,
        window_seconds=60.0,
        detail="So'rovlar juda ko'p — biroz kuting",
    )

    async def receive():  # noqa: ANN202
        return {"type": "http.request", "body": b"", "more_body": False}

    async def send(message):  # noqa: ANN001, ANN202
        return None

    scope = {
        "type": "http",
        "method": "GET",
        "path": "/api/v1/analysis/types",
        "headers": [(b"x-forwarded-for", _FORWARDED.encode("latin-1"))],
        "client": (_CLIENT_IP, 51000),
    }
    await middleware(scope, receive, send)

    new_bucket = [r for r in caplog.records if "new_bucket" in r.getMessage()]
    assert new_bucket, "the new-bucket diagnostic line must still be logged"
    rendered = _rendered(caplog.records)
    for address in (_CLIENT_IP, "198.51.100.23", "192.0.2.41"):
        assert address not in rendered, f"{address} reached the log"
