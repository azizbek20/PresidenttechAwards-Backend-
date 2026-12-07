"""One ``claude_call`` line per Claude call, on every outcome (backend/CLAUDE.md).

Both Claude paths use it: ``predict`` (fundus grading) and ``analyze``
(external eye). A failed call says *how* it failed, never the error text,
which can echo the API's message or a library's internals.
"""

from __future__ import annotations

import asyncio
import logging
import time
from typing import Any

import httpx

from app.inference.claude_http import ClaudeAPIError

#: Field order of the human-readable message; the JSON line carries the same.
_ORDER = (
    "task",
    "outcome",
    "request_id",
    "exam_id",
    "analysis_id",
    "model_version",
    "latency_ms",
    "input_tokens",
    "output_tokens",
    "image_type",
    "decision",
    "http_status",
    "anthropic_request_id",
)


def outcome_of(exc: BaseException) -> str:
    if isinstance(exc, asyncio.CancelledError):  # the client went away
        return "cancelled"
    if isinstance(exc, httpx.TimeoutException):
        return "timeout"
    if isinstance(exc, httpx.TransportError):
        return "connection_error"
    if isinstance(exc, ClaudeAPIError):
        return "api_error"
    outcome = getattr(exc, "outcome", None)
    if isinstance(outcome, str):  # ClaudeOutputError / ClaudeExternalEyeOutputError
        return outcome
    if isinstance(exc, ValueError):  # includes pydantic's ValidationError
        return "invalid_output"
    return "error"


def ms_since(started: float) -> int:
    return round((time.perf_counter() - started) * 1000)


def log_claude_call(
    log: logging.Logger, *, exc: BaseException | None = None, **fields: Any
) -> None:
    """Write the line. ``exc`` is the failure, or ``None`` for a usable answer."""
    fields["outcome"] = "ok" if exc is None else outcome_of(exc)
    if isinstance(exc, ClaudeAPIError):
        fields["http_status"] = exc.status_code
        fields["anthropic_request_id"] = exc.request_id
    message = "claude_call " + " ".join(
        f"{key}={fields[key]}" for key in _ORDER if fields.get(key) is not None
    )
    log.log(
        logging.INFO if exc is None else logging.WARNING,
        message,
        extra={"event": "claude_call", "fields": fields},
    )
