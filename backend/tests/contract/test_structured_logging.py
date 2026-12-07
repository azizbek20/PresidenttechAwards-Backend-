"""Structured JSON log lines built from an allowlist (logging plan, goal D).

Every ``eyedetect`` line on stdout is one JSON object. Only named fields with
safe values are written, so nothing a caller passes by mistake (a patient id,
an exception text, a photo hash, an IP) reaches Vercel's logs. Four events
matter:

* ``startup``: the deployment's public configuration;
* ``request``: one per HTTP request, from the outermost middleware, with the
  route *template* and the phone's correlation headers;
* ``claude_call``: one per Claude call on both Claude paths, on every outcome;
* ``error``: any line with an exception, written as the type and code
  location only.

The tests read what is actually written to stdout (``capsys``), because that
is what Vercel keeps.
"""

from __future__ import annotations

import asyncio
import contextlib
import json
import logging
import uuid
from pathlib import Path
from typing import Any, get_args

import httpx
import pytest

from tests.contract._appkit import build_client
from tests.contract.conftest import upload
from tests.contract.test_claude_wiring import ClaudeApp, claude_app  # noqa: F401
from tests.fakes import FakeAnthropic, make_assessment, message_response

APP_VERSION = "1.4.0"
PLATFORM = "android"


def _lines(out: str) -> list[dict[str, Any]]:
    """Every JSON line on stdout. Each one must parse."""
    return [json.loads(line) for line in out.splitlines() if line.startswith("{")]


def _events(out: str, name: str) -> list[dict[str, Any]]:
    return [line for line in _lines(out) if line.get("event") == name]


def _client_headers() -> dict[str, str]:
    return {
        "X-Client-Request-ID": str(uuid.uuid4()),
        "X-Client-Attempt-ID": str(uuid.uuid4()),
        "X-App-Version": APP_VERSION,
        "X-Platform": PLATFORM,
    }


# --------------------------------------------------------------------------
# 1. the line format: JSON, allowlisted fields, scrubbed message
# --------------------------------------------------------------------------
@pytest.fixture
def configured(client: Any, capsys: pytest.CaptureFixture[str]) -> logging.Logger:
    """The app's handler is attached (``client`` built the app)."""
    capsys.readouterr()
    return logging.getLogger("eyedetect.predict")


def test_a_line_is_one_json_object(
    configured: logging.Logger, capsys: pytest.CaptureFixture[str]
) -> None:
    configured.info("plain %s", "message")
    (line,) = _lines(capsys.readouterr().out)
    assert line["level"] == "INFO"
    assert line["logger"] == "eyedetect.predict"
    assert line["msg"] == "plain message"
    assert line["event"] == "log"
    assert isinstance(line["ts"], str)


def test_only_allowlisted_fields_with_safe_values_are_written(
    configured: logging.Logger, capsys: pytest.CaptureFixture[str]
) -> None:
    configured.info(
        "claude_call",
        extra={
            "event": "claude_call",
            "fields": {
                "outcome": "ok",
                "exam_id": "exam-1",
                "input_tokens": 12,
                "patient_id": "P-SECRET-2",
                "analysis_id": "bad value\n<script>",
            },
        },
    )
    out = capsys.readouterr().out
    (line,) = _lines(out)
    assert line["event"] == "claude_call"
    assert line["outcome"] == "ok"
    assert line["exam_id"] == "exam-1"
    assert line["input_tokens"] == 12
    assert "patient_id" not in line
    assert line.get("analysis_id") is None
    assert "P-SECRET-2" not in out
    assert "<script>" not in out


def test_unknown_event_names_fall_back_to_log(
    configured: logging.Logger, capsys: pytest.CaptureFixture[str]
) -> None:
    configured.info("x", extra={"event": "patient P-SECRET-3"})
    out = capsys.readouterr().out
    assert _lines(out)[0]["event"] == "log"
    assert "P-SECRET-3" not in out


def test_an_exception_is_written_as_its_type_only(
    configured: logging.Logger, capsys: pytest.CaptureFixture[str]
) -> None:
    try:
        raise RuntimeError("patient P-SECRET-4 from 10.1.2.3")
    except RuntimeError:
        configured.exception("step failed")
    out = capsys.readouterr().out
    (line,) = _lines(out)
    assert line["event"] == "error"
    assert line["level"] == "ERROR"
    assert line["error_type"] == "RuntimeError"
    assert line["msg"] == "step failed"
    for leak in ("P-SECRET-4", "10.1.2.3", "Traceback"):
        assert leak not in out


def test_the_message_is_scrubbed(
    configured: logging.Logger, capsys: pytest.CaptureFixture[str]
) -> None:
    secrets = (
        "10.1.2.3",
        "2001:db8:85a3::8a2e:370:7334",
        "ab" * 32,
        "https://files.example/photo.jpg?sig=1",
        "sk-ant-api03-NOTAREALKEY",
        "someone@example.com",
    )
    configured.info("values: %s %s %s %s %s %s", *secrets)
    out = capsys.readouterr().out
    assert _lines(out)[0]["msg"].startswith("values:")
    for secret in secrets:
        assert secret not in out, secret


# --------------------------------------------------------------------------
# 2. startup
# --------------------------------------------------------------------------
def test_startup_event_carries_public_configuration(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    gen = build_client(
        monkeypatch,
        tmp_path,
        VERCEL_GIT_COMMIT_SHA="0123456789abcdef0123456789abcdef01234567",
    )
    try:
        next(gen)
        (startup,) = _events(capsys.readouterr().out, "startup")
    finally:
        gen.close()
    assert startup["mode"] == "demo"
    assert startup["source"] == "mock"
    assert startup["model_loaded"] is True
    assert startup["git_sha"] == "0123456789ab"
    assert "prompt_version" in startup
    assert "blur_min_var" in startup


# --------------------------------------------------------------------------
# 3. one request event per HTTP request
# --------------------------------------------------------------------------
def test_request_event_has_route_status_and_client_ids(
    client: Any, capsys: pytest.CaptureFixture[str]
) -> None:
    capsys.readouterr()
    headers = _client_headers()
    assert client.get("/api/v1/exams", headers=headers).status_code == 200
    (event,) = _events(capsys.readouterr().out, "request")
    assert event["method"] == "GET"
    assert event["route"] == "/api/v1/exams"
    assert event["status"] == 200
    assert isinstance(event["latency_ms"], int) and event["latency_ms"] >= 0
    assert event["client_request_id"] == headers["X-Client-Request-ID"]
    assert event["client_attempt_id"] == headers["X-Client-Attempt-ID"]
    assert event["app_version"] == APP_VERSION
    assert event["platform"] == PLATFORM
    assert event.get("error") is None


def test_request_event_uses_the_route_template_not_the_raw_path(
    client: Any, capsys: pytest.CaptureFixture[str]
) -> None:
    capsys.readouterr()
    exam_id = str(uuid.uuid4())
    assert client.get(f"/api/v1/exams/{exam_id}").status_code == 404
    out = capsys.readouterr().out
    (event,) = _events(out, "request")
    assert event["route"] == "/api/v1/exams/{exam_id}"
    assert event["status"] == 404
    assert event["error"] == "not_found"
    assert exam_id not in out


def test_predict_request_event_carries_request_and_exam_ids(
    client: Any, refer_jpeg_bytes: bytes, capsys: pytest.CaptureFixture[str]
) -> None:
    capsys.readouterr()
    headers = _client_headers()
    response = client.post("/api/v1/predict", files=upload(refer_jpeg_bytes), headers=headers)
    assert response.status_code == 200, response.text
    body = response.json()
    (event,) = _events(capsys.readouterr().out, "request")
    assert event["route"] == "/api/v1/predict"
    assert event["request_id"] == body["request_id"]
    assert event["exam_id"] == body["exam_id"]
    assert event["client_request_id"] == headers["X-Client-Request-ID"]


def test_invalid_client_headers_are_dropped(
    client: Any, capsys: pytest.CaptureFixture[str]
) -> None:
    capsys.readouterr()
    headers = {
        "X-Client-Request-ID": "abc' OR 1=1 --",
        "X-Client-Attempt-ID": "x" * 300,
        "X-App-Version": "1.0 <b>bold</b>",
        "X-Platform": "Android Phone 10.1.2.3",
    }
    assert client.get("/api/v1/exams", headers=headers).status_code == 200
    out = capsys.readouterr().out
    (event,) = _events(out, "request")
    for key in ("client_request_id", "client_attempt_id", "app_version", "platform"):
        assert event.get(key) is None, key
    assert "OR 1=1" not in out
    assert "10.1.2.3" not in out


def test_rate_limited_request_is_logged_without_a_route(
    client: Any, capsys: pytest.CaptureFixture[str]
) -> None:
    capsys.readouterr()
    statuses = [client.get("/api/v1/exams").status_code for _ in range(31)]
    assert statuses[-1] == 429
    rejected = [e for e in _events(capsys.readouterr().out, "request") if e["status"] == 429]
    assert len(rejected) == 1
    assert rejected[0]["error"] == "too_many_requests"
    assert rejected[0].get("route") is None


def test_unhandled_error_is_logged_as_500_with_its_type_only(
    client: Any, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    from fastapi.testclient import TestClient

    def explode(*args: Any, **kwargs: Any) -> None:
        raise RuntimeError("boom for P-SECRET-5 at 10.9.8.7")

    monkeypatch.setattr("app.db.crud.list_exams", explode)
    quiet = TestClient(client.app, raise_server_exceptions=False)
    capsys.readouterr()
    assert quiet.get("/api/v1/exams").status_code == 500
    out = capsys.readouterr().out
    (event,) = _events(out, "request")
    assert event["status"] == 500
    assert event["route"] == "/api/v1/exams"
    assert event["error_type"] == "RuntimeError"
    errors = _events(out, "error")
    assert errors and all(e["error_type"] == "RuntimeError" for e in errors)
    for leak in ("P-SECRET-5", "10.9.8.7", "boom", "Traceback"):
        assert leak not in out


def test_unhandled_error_line_keeps_the_request_ids(
    client: Any, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    """The catch-all handler (frozen errors.py) runs outside the request
    middleware; its error line is the one most worth correlating."""
    from fastapi.testclient import TestClient

    def explode(*args: Any, **kwargs: Any) -> None:
        raise RuntimeError("boom")

    monkeypatch.setattr("app.db.crud.list_exams", explode)
    quiet = TestClient(client.app, raise_server_exceptions=False)
    headers = _client_headers()
    capsys.readouterr()
    assert quiet.get("/api/v1/exams", headers=headers).status_code == 500
    errors = _events(capsys.readouterr().out, "error")
    assert errors
    for line in errors:
        assert line["client_request_id"] == headers["X-Client-Request-ID"]


def test_a_replayed_predict_logs_the_stored_exam_id(
    client: Any, refer_jpeg_bytes: bytes, capsys: pytest.CaptureFixture[str]
) -> None:
    key = {"Idempotency-Key": str(uuid.uuid4())}
    first = client.post("/api/v1/predict", files=upload(refer_jpeg_bytes), headers=key)
    assert first.status_code == 200, first.text
    capsys.readouterr()
    second = client.post("/api/v1/predict", files=upload(refer_jpeg_bytes), headers=key)
    assert second.status_code == 200, second.text
    assert second.json()["exam_id"] == first.json()["exam_id"]
    (event,) = _events(capsys.readouterr().out, "request")
    assert event["exam_id"] == first.json()["exam_id"]
    assert event["request_id"] == second.json()["request_id"]


# --------------------------------------------------------------------------
# 4. claude_call on every outcome, fundus path
# --------------------------------------------------------------------------
def test_fundus_success_writes_one_claude_call(
    claude_app: ClaudeApp,  # noqa: F811
    refer_jpeg_bytes: bytes,
    capsys: pytest.CaptureFixture[str],
) -> None:
    claude_app.use(FakeAnthropic.returning(make_assessment(), input_tokens=4321, output_tokens=765))
    capsys.readouterr()
    headers = _client_headers()
    response = claude_app.client.post(
        "/api/v1/predict", files=upload(refer_jpeg_bytes), headers=headers
    )
    assert response.status_code == 200, response.text
    body = response.json()
    (call,) = _events(capsys.readouterr().out, "claude_call")
    assert call["task"] == "fundus"
    assert call["outcome"] == "ok"
    assert call["image_type"] == "fundus"
    assert call["input_tokens"] == 4321
    assert call["output_tokens"] == 765
    assert call["request_id"] == body["request_id"]
    assert call["exam_id"] == body["exam_id"]
    assert call["decision"] == body["decision"]
    assert call["model_version"] == body["model_version"]
    assert isinstance(call["latency_ms"], int)
    assert call["client_request_id"] == headers["X-Client-Request-ID"]


def _fundus_failures() -> list[Any]:
    def api_error() -> BaseException:
        from app.inference.claude_http import ClaudeAPIError

        return ClaudeAPIError(529, "overloaded_error", "Overloaded secret-echo", "req_abc123")

    return [
        pytest.param(
            lambda: FakeAnthropic.failing(httpx.ReadTimeout("read timed out")),
            "timeout",
            id="timeout",
        ),
        pytest.param(
            lambda: FakeAnthropic.failing(httpx.ConnectError("connection refused")),
            "connection_error",
            id="connection",
        ),
        pytest.param(
            lambda: FakeAnthropic.failing(api_error()),
            "api_error",
            id="api-error",
        ),
        pytest.param(
            lambda: FakeAnthropic.returning(make_assessment(), stop_reason="refusal"),
            "refusal",
            id="refusal",
        ),
        pytest.param(
            lambda: FakeAnthropic.returning(make_assessment(), stop_reason="max_tokens"),
            "max_tokens",
            id="max-tokens",
        ),
        pytest.param(
            lambda: FakeAnthropic(response=message_response(None)),
            "invalid_output",
            id="no-output",
        ),
    ]


@pytest.mark.parametrize(("make_fake", "outcome"), _fundus_failures())
def test_fundus_failure_writes_one_claude_call_with_its_outcome(
    claude_app: ClaudeApp,  # noqa: F811
    refer_jpeg_bytes: bytes,
    capsys: pytest.CaptureFixture[str],
    make_fake: Any,
    outcome: str,
) -> None:
    claude_app.use(make_fake())
    capsys.readouterr()
    response = claude_app.post(refer_jpeg_bytes, eye="right")
    assert response.status_code == 500
    assert response.json()["error"] == "inference_error"
    out = capsys.readouterr().out
    (call,) = _events(out, "claude_call")
    assert call["task"] == "fundus"
    assert call["outcome"] == outcome
    assert isinstance(call["exam_id"], str)
    assert isinstance(call["latency_ms"], int)
    if outcome == "api_error":
        assert call["http_status"] == 529
        assert call["anthropic_request_id"] == "req_abc123"
    for leak in ("secret-echo", "timed out", "refused"):
        assert leak not in out


def test_a_cancelled_call_is_its_own_outcome() -> None:
    """A client that disconnects cancels the Claude call mid-flight; that is
    an outcome too, and CancelledError is not an Exception."""
    from app.inference.claude_log import outcome_of

    assert outcome_of(asyncio.CancelledError()) == "cancelled"


def test_a_cancelled_fundus_call_still_writes_its_claude_call(
    claude_app: ClaudeApp,  # noqa: F811
    refer_jpeg_bytes: bytes,
    capsys: pytest.CaptureFixture[str],
) -> None:
    from fastapi.testclient import TestClient

    claude_app.use(FakeAnthropic.failing(asyncio.CancelledError()))
    quiet = TestClient(claude_app.client.app, raise_server_exceptions=False)
    capsys.readouterr()
    # How the cancellation surfaces to the caller is the framework's business.
    with contextlib.suppress(asyncio.CancelledError, Exception):
        quiet.post("/api/v1/predict", files=upload(refer_jpeg_bytes))
    (call,) = _events(capsys.readouterr().out, "claude_call")
    assert call["task"] == "fundus"
    assert call["outcome"] == "cancelled"


# --------------------------------------------------------------------------
# 5. claude_call on the external-eye path
# --------------------------------------------------------------------------
def _external_eye_payload() -> dict[str, Any]:
    from app.analysis.claude_analyzer import ExternalEyeCode

    codes = get_args(ExternalEyeCode)
    return {
        "image_type": "external_eye",
        "gradable": True,
        "quality_issues": [],
        "top_finding": codes[0],
        "probability": 0.4,
        "findings": [
            {"code": code, "probability": 0.4 if i == 0 else 0.03, "risk": "low"}
            for i, code in enumerate(codes)
        ],
        "rationale": "Visible signs are limited.",
    }


def _use_external_eye(app: ClaudeApp, fake: FakeAnthropic) -> None:
    from app.analysis.claude_analyzer import ClaudeExternalEyeAnalyzer
    from app.config import get_settings

    settings = get_settings().model_copy(update={"anthropic_api_key": "test-key"})
    app.client.app.state.external_eye_analyzer = ClaudeExternalEyeAnalyzer(settings, client=fake)


def test_external_eye_success_writes_one_claude_call(
    claude_app: ClaudeApp,  # noqa: F811
    refer_jpeg_bytes: bytes,
    capsys: pytest.CaptureFixture[str],
) -> None:
    fake = FakeAnthropic(
        response={
            "stop_reason": "end_turn",
            "content": [{"type": "text", "text": json.dumps(_external_eye_payload())}],
            "usage": {"input_tokens": 1111, "output_tokens": 222},
        }
    )
    _use_external_eye(claude_app, fake)
    capsys.readouterr()
    response = claude_app.client.post(
        "/api/v1/analyze",
        files=upload(refer_jpeg_bytes),
        data={"analysis_type": "external_eye"},
    )
    assert response.status_code == 200, response.text
    body = response.json()
    (call,) = _events(capsys.readouterr().out, "claude_call")
    assert call["task"] == "external_eye"
    assert call["outcome"] == "ok"
    assert call["analysis_id"] == body["analysis_id"]
    assert call["input_tokens"] == 1111
    assert call["output_tokens"] == 222
    assert isinstance(call["latency_ms"], int)


def test_external_eye_timeout_writes_one_claude_call(
    claude_app: ClaudeApp,  # noqa: F811
    refer_jpeg_bytes: bytes,
    capsys: pytest.CaptureFixture[str],
) -> None:
    _use_external_eye(claude_app, FakeAnthropic.failing(httpx.ReadTimeout("read timed out")))
    capsys.readouterr()
    response = claude_app.client.post(
        "/api/v1/analyze",
        files=upload(refer_jpeg_bytes),
        data={"analysis_type": "external_eye"},
    )
    assert response.status_code == 500
    out = capsys.readouterr().out
    (call,) = _events(out, "claude_call")
    assert call["task"] == "external_eye"
    assert call["outcome"] == "timeout"
    assert isinstance(call["analysis_id"], str)
    assert "timed out" not in out
