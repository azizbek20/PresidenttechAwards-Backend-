"""ASGI application factory (spec §5-C C1).

``create_app()`` is the name the frozen ``tests/conftest.py`` imports, and
``app`` is the module-level instance ``uvicorn app.main:app`` serves.

Everything reads configuration through ``get_settings()`` **at call time**.
Binding settings at import would break the test harness, which rebuilds the
whole ``app.*`` module tree per test against a fresh environment.

Route authentication map (C2/C6/C16):

    /api/v1/*     require_api_key
    /health*      open  — probes and compose healthchecks
    /static/*     open  — Coil sends no API key (C6); only with EYE_STORAGE=local
    HEAD /        open  — ApiClient.ping() counts ANY response as online (C16)

With ``EYE_STORAGE=blob`` (Vercel, plan §3.8) nothing here touches the local
filesystem — not at import, startup, request or readiness time — and no
``/static`` mount exists: media URLs are absolute Vercel Blob URLs.
"""

from __future__ import annotations

import asyncio
import logging
import os
import sys
from pathlib import Path
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Any

from fastapi import APIRouter, Depends, FastAPI, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.concurrency import run_in_threadpool

import app.db.base as db_base  # Agent B; arrives at the Phase 2 merge.
from app.api import analyze as analyze_api
from app.api import brb as brb_api
from app.api import exams as exams_api
from app.api import predict as predict_api
from app.api.deps import engine_for, require_api_key
from app.config import get_settings
from app.core.errors import register_handlers
from app.core.limits import MaxBodySizeMiddleware
from app.core.observability import JsonLineFormatter, RequestLogMiddleware
from app.core.rate_limit import RateLimitMiddleware
from app.core.security import warn_if_no_admin_key, warn_if_unprotected
from app.inference.engine import get_engine
from app.storage import is_local as storage_is_local
from app.storage import local as storage

logger = logging.getLogger("eyedetect.main")

API_PREFIX = "/api/v1"
BRB_PREFIX = "/api/brb"
MINIAPP_PREFIX = "/miniapp"
MINIAPP_DIR = Path(__file__).parent / "miniapp"
#: The mini-app page talks only to its own origin; result photos come from Blob.
MINIAPP_CSP = (
    "default-src 'self'; img-src 'self' blob: data: "
    "https://*.public.blob.vercel-storage.com; connect-src 'self'; frame-ancestors 'none'"
)

#: The one handler :func:`configure_logging` attaches. Found by name, not by
#: class: the test harness re-imports this module, which makes a new class.
_LOG_HANDLER_NAME = "eyedetect-stdout"


class _CurrentStdoutHandler(logging.StreamHandler):  # type: ignore[type-arg]
    """Writes to whatever ``sys.stdout`` is when a record is emitted.

    Like the stdlib's ``logging.lastResort``: a stream bound at creation could
    be one pytest has since closed.
    """

    @property  # type: ignore[override]
    def stream(self) -> Any:
        return sys.stdout

    @stream.setter
    def stream(self, value: Any) -> None:  # StreamHandler.__init__ assigns it
        pass


def configure_logging() -> None:
    """Make the app's own INFO lines visible (NOTES.md open decision 9).

    Nothing configured logging before, so Python's default (WARNING, no
    handler) dropped every INFO line of the ``eyedetect.*`` loggers, including
    the per-call ``claude_call`` line CLAUDE.md requires. The root logger,
    uvicorn's loggers are left alone. Safe to call repeatedly.

    On Vercel (``VERCEL`` set) the runtime also prints the root logger at
    INFO, so every line came out twice (NOTES.md open decision 10); there the
    ``eyedetect`` lines stop at our handler. Elsewhere they still propagate,
    so ``caplog`` and any root handler keep seeing them.
    """
    log = logging.getLogger("eyedetect")
    log.setLevel(logging.INFO)
    log.propagate = not os.getenv("VERCEL")
    handler = next((h for h in log.handlers if h.name == _LOG_HANDLER_NAME), None)
    if handler is None:
        handler = _CurrentStdoutHandler()
        handler.name = _LOG_HANDLER_NAME
        log.addHandler(handler)
    # One JSON object per line, from an allowlist (app/core/observability.py).
    # Set on every call: the formatter must read the request context of the
    # observability module this app was built with (tests re-import app.*).
    handler.setFormatter(JsonLineFormatter())


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Startup: storage dirs, DB schema, engine, inference admission gate."""
    settings = get_settings()

    warn_if_unprotected(settings.eye_api_key)
    warn_if_no_admin_key(settings.eye_mode, settings.eye_admin_api_key)
    if storage_is_local():
        storage.ensure_dirs()
    await run_in_threadpool(db_base.init_db)

    app.state.engine = get_engine(settings)
    if settings.eye_model_source == "claude":
        from app.analysis.claude_analyzer import ClaudeExternalEyeAnalyzer

        app.state.external_eye_analyzer = ClaudeExternalEyeAnalyzer(settings)
    # Built inside the running loop so the semaphore binds to it.
    app.state.infer_sem = asyncio.Semaphore(settings.inference_concurrency)
    model_loaded = bool(getattr(app.state.engine, "model_loaded", False))
    logger.info(
        "started mode=%s source=%s model_loaded=%s concurrency=%s",
        settings.eye_mode,
        settings.eye_model_source,
        model_loaded,
        settings.inference_concurrency,
        extra={
            "event": "startup",
            "fields": {
                "mode": settings.eye_mode,
                "source": settings.eye_model_source,
                "model_loaded": model_loaded,
                "concurrency": settings.inference_concurrency,
                "git_sha": (os.getenv("VERCEL_GIT_COMMIT_SHA") or "")[:12] or None,
                "region": os.getenv("VERCEL_REGION") or None,
                "prompt_version": settings.prompt_version,
                "claude_model": settings.claude_model,
                "blur_min_var": settings.quality_blur_min_var,
            },
        },
    )
    try:
        yield
    finally:
        analyzer = getattr(app.state, "external_eye_analyzer", None)
        brb_client = getattr(app.state, "brb_client", None)
        try:
            if analyzer is not None:
                await analyzer.close()
            if brb_client is not None:
                await brb_client.close()
        finally:
            close_engine = getattr(app.state.engine, "close", None)
            if close_engine is not None:
                await close_engine()


def _db_ok() -> bool:
    try:
        from sqlalchemy import text

        with db_base.get_session() as session:
            session.execute(text("SELECT 1"))
        return True
    except Exception:  # a probe reports, it never raises
        logger.warning("readiness: database ping failed", exc_info=True)
        return False


def _storage_ok() -> bool:
    if not storage_is_local():
        # Blob: nothing local to probe (read-only FS on Vercel). Ready means
        # the client has its credential; the upload itself is checked per
        # request (a failed upload is a 500, never a verdict).
        return bool(os.environ.get("BLOB_READ_WRITE_TOKEN"))
    try:
        storage.ensure_dirs()
        probe = get_settings().storage_dir / ".readiness"
        probe.write_bytes(b"ok")
        probe.unlink()
        return True
    except Exception:  # a probe reports, it never raises
        logger.warning("readiness: storage is not writable", exc_info=True)
        return False


def _model_ok(app: FastAPI) -> bool:
    """Demo mode is ready without a checkpoint; shadow mode is not (C9)."""
    if get_settings().eye_mode != "shadow":
        return True
    return bool(getattr(engine_for(app), "model_loaded", False))


class _MiniAppFiles(StaticFiles):
    """The mini-app page with its CSP. A subclass, not an HTTP middleware:
    BaseHTTPMiddleware would break the catch-all error log's request ids."""

    async def get_response(self, path: str, scope: Any) -> Any:
        response = await super().get_response(path, scope)
        response.headers["Content-Security-Policy"] = MINIAPP_CSP
        # Revalidate (cheap 304 via ETag) so a deploy never mixes old CSS/JS with new.
        response.headers["Cache-Control"] = "no-cache"
        return response


def create_app() -> FastAPI:
    configure_logging()
    settings = get_settings()

    # StaticFiles validates its directory at construction, and the storage
    # root may not exist yet on a fresh container. Local storage only: on
    # Vercel the filesystem is read-only and this runs at import (issue 3).
    local_media = storage_is_local()
    if local_media:
        storage.ensure_dirs()

    app = FastAPI(
        title="EYE DETECT AI",
        version="4.0",
        summary="Diabetic retinopathy screening/triage API (demo phase).",
        lifespan=lifespan,
    )

    # C4: these override FastAPI's defaults, including the {"detail": [...]}
    # validation shape the phone cannot read.
    register_handlers(app)

    # ORDER MATTERS. `add_middleware` inserts at index 0, so the LAST one
    # registered ends up OUTERMOST. The body cap is registered first precisely
    # so CORS wraps it: registered the other way round, the 413 was emitted
    # outside CORSMiddleware and carried no access-control-allow-origin, so a
    # browser client saw a network failure instead of the Uzbek `detail`.
    #
    # C11: cap the RAW ASGI body stream, not the parsed form. `UploadFile`
    # spools the whole upload to disk before the endpoint runs, so an
    # in-handler cap never bounds intake. See app/core/limits.py.
    app.add_middleware(
        MaxBodySizeMiddleware,
        max_bytes=settings.max_upload_bytes,
        detail=f"Rasm hajmi juda katta — {settings.max_upload_mb} MB dan oshmasin",
    )

    # Registered after the body cap (so it sits OUTSIDE it — rejects an
    # over-quota client before spending any effort on that request's body) and
    # before CORS (so CORS wraps it too, same reasoning as the body cap
    # above). Guards `/api/v1/*` only: wrong-key guesses and upload floods
    # against the authenticated surface were previously unbounded (the 429
    # error code in app/core/errors.py was defined but never raised).
    app.add_middleware(
        RateLimitMiddleware,
        path_prefix=API_PREFIX,
        max_requests=30,
        window_seconds=60.0,
        detail="So'rovlar juda ko'p — biroz kuting",
    )
    # Each mini-app opening is one login, so 10 a minute per client is plenty.
    app.add_middleware(
        RateLimitMiddleware,
        path_prefix=BRB_PREFIX,
        max_requests=10,
        window_seconds=60.0,
        detail="So'rovlar juda ko'p — biroz kuting",
    )

    # Starlette's CORS middleware is app-scoped; /api/v1/* is the surface that
    # needs it and the open /static + /health probes are unharmed by it.
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["*"],
        allow_headers=["*"],
        allow_credentials=False,
    )

    # Registered LAST, so it is the OUTERMOST middleware: the 413 and 429
    # rejects above are logged too. One `request` line per HTTP request.
    app.add_middleware(RequestLogMiddleware)

    api = APIRouter(prefix=API_PREFIX, dependencies=[Depends(require_api_key)])
    api.include_router(predict_api.router, tags=["predict"])
    api.include_router(exams_api.router, tags=["exams"])
    api.include_router(analyze_api.router, tags=["analysis"])
    app.include_router(api)
    # BRB mini-app login: outside /api/v1, which stays behind X-API-Key; the
    # bank's one-time web_session is the credential here.
    app.include_router(brb_api.router, prefix=BRB_PREFIX, tags=["brb"])

    @app.head("/", status_code=204, include_in_schema=False)
    async def ping() -> Response:
        """C16: ``ApiClient.ping()`` HEADs the base URL to decide "online".

        Unauthenticated on purpose — the client's ping *does* carry the
        X-API-Key header (pingClient inherits the auth interceptor), so this
        must answer with or without a key, and with a wrong one.
        """
        return Response(status_code=204)

    @app.get("/health", include_in_schema=False)
    async def health() -> dict[str, Any]:
        return {
            "status": "ok",
            "model_loaded": bool(getattr(engine_for(app), "model_loaded", False)),
        }

    @app.get("/health/live", include_in_schema=False)
    async def live() -> dict[str, str]:
        """Liveness: the process is up. Never depends on the DB or the model."""
        return {"status": "ok"}

    @app.get("/health/ready", include_in_schema=False)
    async def ready() -> JSONResponse:
        """Readiness: what compose's healthcheck gates traffic on."""
        checks = {
            "database": await run_in_threadpool(_db_ok),
            "storage": await run_in_threadpool(_storage_ok),
            "model": _model_ok(app),
        }
        ok = all(checks.values())
        return JSONResponse(
            status_code=200 if ok else 503,
            content={"status": "ready" if ok else "not_ready", "checks": checks},
        )

    # Mounted last so these can never shadow an API route. Unauthenticated by
    # design (C6: Coil sends no API key).
    #
    # The two MEDIA SUBDIRS are mounted individually rather than mounting
    # `storage_dir` itself. The URLs are identical (/static/images/... and
    # /static/heatmaps/...), but serving the parent handed out *anything* that
    # landed in the storage directory — and once the compose file put the
    # SQLite database on the storage volume, `GET /static/eye.db` returned the
    # entire patient database to an unauthenticated caller while
    # `GET /api/v1/exams` correctly answered 401. Serving only the media dirs
    # makes that class of exposure structurally impossible.
    #
    # Blob storage serves media from absolute Vercel Blob URLs, so nothing is
    # mounted (and no directory is created) in that mode.
    if local_media:
        app.mount(
            "/static/images",
            StaticFiles(directory=settings.images_dir),
            name="static-images",
        )
        app.mount(
            "/static/heatmaps",
            StaticFiles(directory=settings.heatmaps_dir),
            name="static-heatmaps",
        )

    app.mount(MINIAPP_PREFIX, _MiniAppFiles(directory=MINIAPP_DIR, html=True), name="miniapp")
    return app


#: The instance ``uvicorn app.main:app`` serves. Tests never use it — the
#: frozen conftest calls ``create_app()`` per test instead.
app = create_app()
