"""A record for every request that fails after its photo is saved (2026-12-09).

The photo is saved before the quality gate and inference (the documented step
order), and nothing points to it when the request then fails. This row does,
and it keeps the error's type and place after the logs expire.
"""

from __future__ import annotations

import asyncio
import logging
from typing import Any

import app.db.base as db_base
from app.core.errors import ApiError
from app.core.observability import _where
from app.db import crud

logger = logging.getLogger("eyedetect.uploads")

#: The phone is waiting for the error reply (it gives up at 30 s): a stalled
#: database may delay that reply by this much at most.
_RECORD_TIMEOUT_S = 2.0


def _insert(**fields: Any) -> None:
    with db_base.get_session() as session:
        crud.create_failed_upload(session, **fields)


async def record_failed_upload(
    exc: Exception,
    *,
    upload_id: str,
    route: str,
    analysis_type: str | None,
    image_path: str,
    content_sha256: str,
) -> None:
    """Best effort: a failure here is logged and never replaces the request's own error.

    Call it only before the request's result is written: after that, a row may
    already point at the photo. A write still running after _RECORD_TIMEOUT_S
    goes on in the background and may land later.
    """
    cause = exc.__cause__ if isinstance(exc, ApiError) and exc.__cause__ is not None else exc
    try:
        # shortcut: a write that fails after the wait is over is not logged; log
        # inside _insert if those ever matter.
        await asyncio.wait_for(
            asyncio.to_thread(
                _insert,
                id=upload_id,
                route=route,
                analysis_type=analysis_type,
                # Unhandled exceptions reach the phone as inference_error too (core/errors.py).
                error=exc.error if isinstance(exc, ApiError) else "inference_error",
                error_type=type(cause).__name__,
                where=_where(cause.__traceback__),
                image_path=image_path,
                content_sha256=content_sha256,
            ),
            timeout=_RECORD_TIMEOUT_S,
        )
    except Exception:  # TimeoutError included
        logger.exception("failed to record the failed upload %s", upload_id)
