"""Structured log lines built from an allowlist, and the per-request context.

Vercel keeps every stdout line and anyone with log access reads it, so a line
carries only what is named here:

* ``JsonLineFormatter`` writes one JSON object per record. Fields come from
  ``extra={"event": ..., "fields": {...}}`` and the request context, and only
  allowlisted keys with safe values are written. An exception is written as
  its type and the ``app/`` code location, never its text or traceback (the
  text can hold SQL values, URLs or whatever the failing library printed). The
  message itself is scrubbed of IPs, long hex strings, URLs, keys and emails.
* ``RequestLogMiddleware`` (outermost) writes one ``request`` event per HTTP
  request, with the route *template* rather than the raw path, and reads the
  phone's correlation headers into the context every line of that request
  carries.
* ``bind()`` lets a route add its ids (``exam_id``, ``request_id``,
  ``analysis_id``) to that context.
"""

from __future__ import annotations

import contextvars
import json
import logging
import re
import time
from datetime import datetime, timezone
from types import TracebackType
from typing import Any

logger = logging.getLogger("eyedetect.request")

EVENTS = frozenset({"log", "error", "startup", "request", "claude_call"})

_STR_FIELDS = frozenset(
    {
        # correlation
        "client_request_id",
        "client_attempt_id",
        "app_version",
        "platform",
        "request_id",
        "exam_id",
        "analysis_id",
        "anthropic_request_id",
        # request
        "method",
        "route",
        "error",
        "error_type",
        "where",
        # claude_call
        "task",
        "outcome",
        "model_version",
        "image_type",
        "decision",
        # startup
        "mode",
        "source",
        "git_sha",
        "prompt_version",
        "claude_model",
        "region",
    }
)
_INT_FIELDS = frozenset(
    {"status", "latency_ms", "input_tokens", "output_tokens", "http_status", "concurrency"}
)
_FLOAT_FIELDS = frozenset({"blur_min_var"})
_BOOL_FIELDS = frozenset({"model_loaded"})

#: Ids, codes, versions and route templates. No spaces, quotes or markup.
_SAFE_STR = re.compile(r"[A-Za-z0-9._:/{}+=\-]{1,120}")

#: The request context fields every line of a request carries.
_CONTEXT_FIELDS = (
    "client_request_id",
    "client_attempt_id",
    "app_version",
    "platform",
    "request_id",
    "exam_id",
    "analysis_id",
)

_MAX_MSG = 300

_SCRUB = (
    (re.compile(r"\b[A-Za-z][A-Za-z0-9+.\-]*://\S+"), "<url>"),
    (re.compile(r"\bsk-[A-Za-z0-9_\-]{6,}"), "<key>"),
    (re.compile(r"[\w.+\-]+@[\w\-]+(?:\.[\w\-]+)+"), "<email>"),
    (re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b"), "<ip>"),
    # IPv6: three or more colon groups, so clock times (12:30:45) survive.
    (re.compile(r"(?<![\w:])(?:[0-9A-Fa-f]{0,4}:){3,7}[0-9A-Fa-f]{1,4}(?![\w:])"), "<ip>"),
    (re.compile(r"\b[0-9A-Fa-f]{40,}\b"), "<hex>"),
)

_context: contextvars.ContextVar[dict[str, Any] | None] = contextvars.ContextVar(
    "eyedetect_log_context", default=None
)


def bind(**fields: Any) -> None:
    """Add ids to the current request's context (no-op outside a request).

    The context is one dict per request, shared by reference, so a value bound
    inside a threadpool call or a nested task is still seen by the request
    line the middleware writes at the end.
    """
    current = _context.get()
    if current is not None:
        current.update(fields)


def scrub(text: str) -> str:
    for pattern, replacement in _SCRUB:
        text = pattern.sub(replacement, text)
    return text[:_MAX_MSG]


def _clean(key: str, value: Any) -> tuple[bool, Any]:
    """``(keep, value)`` for one field: unknown keys and unsafe values go."""
    if value is None:
        return key in _STR_FIELDS | _INT_FIELDS | _FLOAT_FIELDS | _BOOL_FIELDS, None
    if key in _STR_FIELDS:
        return (isinstance(value, str) and bool(_SAFE_STR.fullmatch(value))), value
    if key in _INT_FIELDS:
        return (isinstance(value, int) and not isinstance(value, bool)), value
    if key in _FLOAT_FIELDS:
        ok = isinstance(value, (int, float)) and not isinstance(value, bool)
        return ok, float(value) if ok else None
    if key in _BOOL_FIELDS:
        return isinstance(value, bool), value
    return False, None


def _where(tb: TracebackType | None) -> str | None:
    """The innermost frame inside the ``app`` package, as ``app/x.py:12``."""
    found: str | None = None
    while tb is not None:
        filename = tb.tb_frame.f_code.co_filename.replace("\\", "/")
        index = filename.rfind("/app/")
        if index != -1:
            found = f"{filename[index + 1:]}:{tb.tb_lineno}"
        tb = tb.tb_next
    return found


class JsonLineFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        event = getattr(record, "event", None)
        if event not in EVENTS:
            event = "error" if record.exc_info else "log"
        try:
            message = record.getMessage()
        except Exception:  # noqa: BLE001 - a bad format string must not drop the line
            message = str(record.msg)
        line: dict[str, Any] = {
            "ts": datetime.fromtimestamp(record.created, tz=timezone.utc).isoformat(
                timespec="milliseconds"
            ),
            "level": record.levelname,
            "logger": record.name,
            "event": event,
            "msg": scrub(message),
        }

        def put(key: str, value: Any) -> None:
            keep, cleaned = _clean(key, value)
            if keep:
                line[key] = cleaned

        context = _context.get()
        if context:
            for key in _CONTEXT_FIELDS:
                if context.get(key) is not None:
                    put(key, context[key])
        fields = getattr(record, "fields", None)
        if isinstance(fields, dict):
            for key, value in fields.items():
                put(str(key), value)
        if record.exc_info and record.exc_info[1] is not None:
            put("error_type", type(record.exc_info[1]).__name__)
            put("where", _where(record.exc_info[2]))
        return json.dumps(line, ensure_ascii=False, separators=(",", ":"))


# --------------------------------------------------------------------------
# the request event
# --------------------------------------------------------------------------
_UUID = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}")
_APP_VERSION = re.compile(r"[0-9A-Za-z.+_\-]{1,32}")
_PLATFORM = re.compile(r"[a-z0-9_\-]{1,16}")
_ERROR_CODE = re.compile(r"[a-z_]{1,48}")
_MAX_ERROR_BODY = 4096


def _header(headers: dict[bytes, bytes], name: bytes, pattern: re.Pattern[str]) -> str | None:
    raw = headers.get(name)
    if raw is None:
        return None
    value = raw.decode("latin-1").strip()
    if pattern is _UUID or pattern is _PLATFORM:
        value = value.lower()
    return value if pattern.fullmatch(value) else None


def _error_code(body: bytes) -> str | None:
    """The envelope's ``error`` code from a JSON error response, if any."""
    try:
        data = json.loads(body)
    except ValueError:
        return None
    code = data.get("error") if isinstance(data, dict) else None
    return code if isinstance(code, str) and _ERROR_CODE.fullmatch(code) else None


class RequestLogMiddleware:
    """One ``request`` line per HTTP request. Register it LAST (outermost).

    Pure ASGI, like the other middlewares here. Outermost, so requests the
    inner middlewares reject (413, 429) are logged too: they never reach a
    route, so their ``route`` is null. An unhandled exception passes through
    here on its way to the catch-all handler, which sends the 500 itself; it
    is logged as status 500 with the exception type.
    """

    def __init__(self, app: Any) -> None:
        self.app = app

    async def __call__(self, scope: Any, receive: Any, send: Any) -> None:
        if scope.get("type") != "http":
            await self.app(scope, receive, send)
            return

        headers = {bytes(k).lower(): bytes(v) for k, v in scope.get("headers") or ()}
        context: dict[str, Any] = {
            "client_request_id": _header(headers, b"x-client-request-id", _UUID),
            "client_attempt_id": _header(headers, b"x-client-attempt-id", _UUID),
            "app_version": _header(headers, b"x-app-version", _APP_VERSION),
            "platform": _header(headers, b"x-platform", _PLATFORM),
        }
        token = _context.set(context)
        escaped = False
        started = time.perf_counter()
        status: int | None = None
        is_json = False
        error_body = bytearray()
        error_type: str | None = None

        async def send_and_watch(message: Any) -> None:
            nonlocal status, is_json
            if message["type"] == "http.response.start":
                status = int(message["status"])
                for key, value in message.get("headers") or ():
                    if bytes(key).lower() == b"content-type":
                        is_json = bytes(value).startswith(b"application/json")
            elif (
                message["type"] == "http.response.body"
                and status is not None
                and status >= 400
                and is_json
            ):
                room = _MAX_ERROR_BODY - len(error_body)
                if room > 0:
                    error_body.extend(bytes(message.get("body", b""))[:room])
            await send(message)

        try:
            await self.app(scope, receive, send_and_watch)
        except Exception as exc:
            status = status or 500
            error_type = type(exc).__name__
            escaped = True
            raise
        finally:
            route = getattr(scope.get("route"), "path", None)
            method = scope.get("method")
            fields = {
                "method": method,
                "route": route,
                "status": status,
                "latency_ms": round((time.perf_counter() - started) * 1000),
                "error": _error_code(bytes(error_body)) if error_body else None,
                "error_type": error_type,
            }
            level = logging.INFO if status is not None and status < 500 else logging.WARNING
            logger.log(
                level,
                "request %s %s %s",
                method,
                route or "-",
                status,
                extra={"event": "request", "fields": fields},
            )
            # An escaping exception is logged next by the catch-all handler
            # (frozen errors.py), which runs outside this middleware but in
            # the same task: keep the ids for that line. The context belongs
            # to this request's task, so no other request can see it.
            if not escaped:
                _context.reset(token)
