"""POST /api/v1/report writes one ai_report row to audit_log."""

from __future__ import annotations

import json
from typing import Any

from sqlalchemy import select


def test_report_is_stored(authed_client: Any) -> None:
    body = {"target_id": "abc-123", "kind": "analysis", "reason": "incorrect", "note": " wrong eye "}
    r = authed_client.post("/api/v1/report", json=body)
    assert r.status_code == 201, r.text

    import app.db.base as db_base
    from app.db import models

    with db_base.get_session() as s:
        rows = s.execute(select(models.AuditLog).where(models.AuditLog.action == "ai_report")).scalars().all()
        assert len(rows) == 1
        assert rows[0].exam_id == "abc-123"
        assert json.loads(rows[0].detail) == {"kind": "analysis", "reason": "incorrect", "note": "wrong eye"}


def test_report_rejects_bad_input(authed_client: Any) -> None:
    ok = {"target_id": "x", "kind": "exam", "reason": "other"}
    assert authed_client.post("/api/v1/report", json={**ok, "reason": "spam"}).status_code == 422
    assert authed_client.post("/api/v1/report", json={**ok, "note": "n" * 501}).status_code == 422
    assert authed_client.post("/api/v1/report", json=ok, headers={"X-API-Key": "wrong"}).status_code in (401, 403)
