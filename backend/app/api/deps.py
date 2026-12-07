"""Shared route dependencies (spec §5-C C2).

``require_api_key`` is attached to the ``/api/v1`` router and to nothing else.
``/health*``, ``/static/*`` and ``HEAD /`` stay open on purpose:

* Coil (the phone's image loader) sends no API key, so authenticating
  ``/static`` would blank every heatmap (C6).
* ``ApiClient.ping()`` sends ``HEAD /`` *with* the auth interceptor attached
  and counts any HTTP response as "online" (C16), so the route must answer
  whether or not a key is present — including a wrong one.
"""

from __future__ import annotations

import asyncio
from typing import TYPE_CHECKING, Any
from uuid import uuid4

from fastapi import Header, Request

from app.brb.session import SESSION_COOKIE, read_session
from app.config import Settings, get_settings
from app.core.errors import ApiError
from app.core.security import UNAUTHORIZED_DETAIL, verify_api_key
from app.inference.engine import InferenceEngine, get_engine
from app.schemas import DISCLAIMER

if TYPE_CHECKING:  # pragma: no cover - typing only
    from app.inference.claude_engine import ClaudeEngine


#: What the BRB mini app (WebView, no X-API-Key) may call with its
#: ``eye_session`` cookie. Never the exam/analysis history: with no
#: EYE_ADMIN_API_KEY those are guarded by this dependency alone.
SESSION_ROUTES = frozenset(
    {
        ("POST", "/api/v1/predict"),
        ("POST", "/api/v1/analyze"),
        ("GET", "/api/v1/analysis/types"),
    }
)


async def require_api_key(
    request: Request,
    x_api_key: str | None = Header(default=None, alias="X-API-Key"),
) -> None:
    """Reject the request unless the configured key (or, on SESSION_ROUTES, a
    valid mini-app session cookie) was presented."""
    # Settings are read per call, never bound at import: the test harness
    # rebuilds the app against a fresh environment for every test.
    settings = get_settings()
    if verify_api_key(x_api_key, settings.eye_api_key):
        return
    secret = settings.eye_session_secret
    value = request.cookies.get(SESSION_COOKIE)
    if secret and value and (request.method, request.url.path) in SESSION_ROUTES:
        sub = read_session(value, secret)
        if sub is not None:
            request.state.brb_sub = sub  # for app.brb.usage (limit + record)
            return
    raise ApiError(401, "unauthorized", UNAUTHORIZED_DETAIL)


def engine_for(app: Any) -> "InferenceEngine | ClaudeEngine":
    """The process-wide engine, built once during startup.

    The lazy fallback exists for an app object used without its lifespan (a
    bare ``TestClient(app)`` without the context manager); the normal path
    finds it already on ``app.state``.
    """
    engine = getattr(app.state, "engine", None)
    if engine is None:
        engine = get_engine(get_settings())
        app.state.engine = engine
    return engine  # type: ignore[no-any-return]


def semaphore_for(app: Any) -> asyncio.Semaphore:
    """The inference admission gate, ``Semaphore(INFERENCE_CONCURRENCY)``.

    Created inside the running loop by the lifespan; the fallback keeps a
    lifespan-less app usable.
    """
    sem = getattr(app.state, "infer_sem", None)
    if sem is None:
        sem = asyncio.Semaphore(get_settings().inference_concurrency)
        app.state.infer_sem = sem
    return sem  # type: ignore[no-any-return]


def fill_additive_keys(row: dict[str, Any], settings: Settings) -> dict[str, Any]:
    """Backfill the C12 keys on a row read back from the database.

    ``crud.create_exam_with_result`` has no ``request_id``/``mode`` parameter,
    so a stored exam cannot carry the values its original request had. A
    replayed or listed exam is still the same exam — same ``exam_id``, same
    verdict — but these two observability keys are regenerated. Without the
    backfill a row from a ``crud`` implementation that omits them would fail
    ``PredictResponse`` validation and turn a successful read into a 500.
    """
    row.setdefault("request_id", str(uuid4()))
    row.setdefault("mode", settings.eye_mode)
    row.setdefault("disclaimer", DISCLAIMER)
    return row
