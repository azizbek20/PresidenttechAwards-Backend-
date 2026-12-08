"""Mini-app usage per ``sub``: the daily limit and the record behind it.

Only requests authenticated by the session cookie carry ``request.state.brb_sub``
(set in ``require_api_key``); X-API-Key requests are neither limited nor recorded.
The same rows back GET /api/brb/history and say who owns a result for dedup.
"""

from __future__ import annotations

import logging
from datetime import timedelta

from fastapi import Request
from fastapi.concurrency import run_in_threadpool
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError

from app.config import get_settings
from app.core.errors import ApiError
from app.db.base import get_session_factory
from app.db.models import BrbUse, utcnow

logger = logging.getLogger("eyedetect.brb")

WINDOW = timedelta(hours=24)
_D_LIMIT = "Bugungi tahlillar soni tugadi — ertaga qayta urinib ko'ring"


def _count_recent(sub: str) -> int:
    with get_session_factory()() as db:
        query = select(func.count()).where(
            BrbUse.sub == sub, BrbUse.created_at >= utcnow() - WINDOW
        )
        return int(db.scalar(query) or 0)


async def check_quota(request: Request) -> str | None:
    """The cookie user's ``sub`` if under the limit; 429 if not; None for key requests."""
    sub: str | None = getattr(request.state, "brb_sub", None)
    if sub is None:
        return None
    # shortcut: count-then-work, so parallel requests can pass the limit by a
    # few; fine for a cost guard, add a lock/reservation if it must be exact.
    if await run_in_threadpool(_count_recent, sub) >= get_settings().brb_daily_limit:
        raise ApiError(429, "daily_limit_reached", _D_LIMIT)
    return sub


def _owner(kind: str, ref_id: str) -> str | None:
    with get_session_factory()() as db:
        return db.scalar(select(BrbUse.sub).where(BrbUse.kind == kind, BrbUse.ref_id == ref_id))


async def may_replay(request: Request, kind: str, ref_id: str) -> bool:
    """A dedup replay only for the result's owner: dedup without a patient_id
    matches on photo bytes alone, so two people with one photo must not share.
    X-API-Key requests own the results no mini-app user recorded."""
    sub: str | None = getattr(request.state, "brb_sub", None)
    return await run_in_threadpool(_owner, kind, ref_id) == sub


def _insert(sub: str, kind: str, ref_id: str) -> None:
    with get_session_factory()() as db:
        db.add(BrbUse(sub=sub, kind=kind, ref_id=ref_id))
        try:
            db.commit()
        except IntegrityError:
            db.rollback()  # a dedup replay of a result already recorded


async def record(sub: str | None, kind: str, ref_id: str) -> None:
    """Record a finished result; a failure here never hides the result itself."""
    if sub is None:
        return
    try:
        await run_in_threadpool(_insert, sub, kind, ref_id)
    except Exception:
        logger.exception("could not record a mini-app use (%s)", kind)
