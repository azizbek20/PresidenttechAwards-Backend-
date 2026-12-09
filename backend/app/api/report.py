"""POST /api/v1/report: a user flags an AI result as wrong or offensive.

Google Play's AI-generated content policy wants in-app flagging. Reports go to
the append-only ``audit_log`` (action ``ai_report``), so no schema change.
"""

from __future__ import annotations

import json
from typing import Literal

from fastapi import APIRouter
from pydantic import BaseModel, Field

import app.db.base as db_base
from app.db import models

router = APIRouter()


class ReportIn(BaseModel):
    target_id: str = Field(min_length=1, max_length=36)
    kind: Literal["exam", "analysis"]
    reason: Literal["incorrect", "offensive", "other"]
    note: str = Field(default="", max_length=500)


@router.post("/report", status_code=201)
def report(body: ReportIn) -> dict[str, str]:
    detail = json.dumps(
        {"kind": body.kind, "reason": body.reason, "note": body.note.strip()},
        ensure_ascii=False,
    )
    with db_base.get_session() as session:
        session.add(models.AuditLog(action="ai_report", exam_id=body.target_id, detail=detail))
    return {"status": "received"}
