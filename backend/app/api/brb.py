"""BRB Mobile mini app: POST /api/brb/login and GET /api/brb/history.

BRB Mobile opens our web app with ``#web_session=<43 chars>`` (one-time,
120 s). The frontend posts it here; we swap it for the bank profile, keep
only ``sub`` and ``language``, and answer with our own signed session cookie.
No ``X-API-Key``: the WebView has none, and the web_session is the credential.
"""

from __future__ import annotations

import logging
from typing import Any

from fastapi import APIRouter, Query, Request, Response
from fastapi.concurrency import run_in_threadpool
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.analysis.schemas import AnalyzeResponse
from app.api.deps import fill_additive_keys
from app.brb.partner import BrbError, BrbPartnerClient
from app.brb.session import SESSION_COOKIE, read_session, sign_session
from app.config import Settings, get_settings
from app.core.errors import ApiError
from app.core.security import UNAUTHORIZED_DETAIL
from app.db import analysis_crud, models
from app.db.base import get_session_factory
from app.db.models import BrbUse, BrbUser, utcnow
from app.schemas import PredictResponse

logger = logging.getLogger("eyedetect.brb")

router = APIRouter()

_D_EXPIRED = "Sessiya eskirgan — mini-ilovani yopib, qayta oching"
_D_UNAVAILABLE = "Bank xizmati vaqtincha ishlamayapti — keyinroq urinib ko'ring"
_D_BANK = "Bank bilan ulanishda xato — administratorga murojaat qiling"


class LoginIn(BaseModel):
    web_session: str = Field(pattern=r"^[A-Za-z0-9_-]{16,128}$")


class LoginOut(BaseModel):
    language: str | None


def _client(request: Request, settings: Settings) -> Any:
    client = getattr(request.app.state, "brb_client", None)
    if client is None:
        client = BrbPartnerClient(
            settings.brb_partner_api_url,
            settings.brb_client_id or "",
            settings.brb_client_secret or "",
        )
        request.app.state.brb_client = client
    return client


def _api_error(exc: BrbError) -> ApiError:
    if exc.status == 400 and exc.error == "invalid_grant":
        return ApiError(401, "session_expired", _D_EXPIRED)
    if exc.status in (0, 429) or exc.status >= 500:
        return ApiError(503, "brb_unavailable", _D_UNAVAILABLE)
    return ApiError(502, "brb_error", _D_BANK)


def _save_user(sub: str, language: str | None) -> None:
    with get_session_factory()() as db:
        if db.get(BrbUser, sub) is None:
            db.add(BrbUser(sub=sub, language=language))
            try:
                db.commit()
                return
            except IntegrityError:
                db.rollback()  # another first login of this user won the insert
        db.query(BrbUser).filter(BrbUser.sub == sub).update(
            {BrbUser.language: language, BrbUser.last_login_at: utcnow()}
        )
        db.commit()


@router.post("/login", response_model=LoginOut)
async def login(body: LoginIn, request: Request, response: Response) -> LoginOut:
    settings = get_settings()
    if not settings.brb_configured:
        raise ApiError(503, "brb_unavailable", _D_UNAVAILABLE)

    try:
        profile = await _client(request, settings).profile(body.web_session)
    except BrbError as exc:
        # Codes only: never the web_session, the token or the sub.
        logger.warning("brb login failed status=%s error=%s", exc.status, exc.error)
        raise _api_error(exc) from exc

    sub = profile.get("sub")
    if not isinstance(sub, str) or not sub or len(sub) > 128:
        logger.warning("brb login failed: profile without a usable sub")
        raise ApiError(502, "brb_error", _D_BANK)
    raw_language = profile.get("language")
    language = raw_language if isinstance(raw_language, str) and len(raw_language) <= 8 else None

    await run_in_threadpool(_save_user, sub, language)

    response.set_cookie(
        SESSION_COOKIE,
        sign_session(sub, settings.eye_session_secret or "", ttl_s=settings.eye_session_ttl_s),
        max_age=settings.eye_session_ttl_s,
        path="/",
        secure=True,
        httponly=True,
        samesite="lax",
    )
    logger.info("brb login ok")
    return LoginOut(language=language)


class HistoryItem(BaseModel):
    kind: str
    created_at: str
    predict: PredictResponse | None = None
    analysis: AnalyzeResponse | None = None


class HistoryOut(BaseModel):
    items: list[HistoryItem]


def _history(sub: str, limit: int, settings: Settings) -> list[HistoryItem]:
    mode = settings.eye_mode
    with get_session_factory()() as db:
        uses = db.scalars(
            select(BrbUse)
            .where(BrbUse.sub == sub)
            .order_by(BrbUse.created_at.desc())
            .limit(limit)
        ).all()
        # Two queries in all, not one per item.
        exam_ids = [u.ref_id for u in uses if u.kind == "predict"]
        analysis_ids = [u.ref_id for u in uses if u.kind == "analyze"]
        exams = {
            e.id: e for e in db.scalars(select(models.Exam).where(models.Exam.id.in_(exam_ids)))
        }
        analyses = {
            a.id: a
            for a in db.scalars(
                select(models.Analysis).where(models.Analysis.id.in_(analysis_ids))
            )
        }
        items = []
        for use in uses:
            created_at = models.as_utc(use.created_at).isoformat()
            if use.kind == "predict" and use.ref_id in exams:
                wire = fill_additive_keys(models.exam_to_wire(exams[use.ref_id], mode=mode), settings)
                items.append(HistoryItem(
                    kind=use.kind, created_at=created_at,
                    predict=PredictResponse.model_validate(wire),
                ))
            elif use.kind == "analyze" and use.ref_id in analyses:
                wire = analysis_crud.analysis_to_wire(analyses[use.ref_id], mode=mode)
                items.append(HistoryItem(
                    kind=use.kind, created_at=created_at,
                    analysis=AnalyzeResponse.model_validate(wire),
                ))
            # else: the exam or analysis is gone, so the item is skipped
        return items


@router.get("/history", response_model=HistoryOut)
async def history(request: Request, limit: int = Query(50, ge=1, le=100)) -> HistoryOut:
    """The cookie user's own results, newest first. X-API-Key has no user."""
    settings = get_settings()
    secret = settings.eye_session_secret
    value = request.cookies.get(SESSION_COOKIE)
    sub = read_session(value, secret) if secret and value else None
    if sub is None:
        raise ApiError(401, "unauthorized", UNAUTHORIZED_DETAIL)
    return HistoryOut(items=await run_in_threadpool(_history, sub, limit, settings))
