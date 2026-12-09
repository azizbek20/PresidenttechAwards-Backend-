import asyncio
import logging
from types import SimpleNamespace

import pytest


def test_chat_requires_an_anthropic_key(monkeypatch):
    monkeypatch.setenv("EYE_ENV_FILE", "")
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)

    from app.api.chat import ChatRequest, chat
    from app.config import get_settings
    from app.core.errors import ApiError

    get_settings.cache_clear()
    request = SimpleNamespace(app=SimpleNamespace(state=SimpleNamespace()))

    try:
        asyncio.run(chat(request, ChatRequest(message="Qizil ko'z nima?")))
    except ApiError as exc:
        assert exc.status == 503
        assert exc.error == "model_unavailable"
    else:
        raise AssertionError("missing Anthropic key must return 503")


QUESTION = "Ko'zim qizarib qoldi, nima qilay?"


def _run_chat(monkeypatch, status, payload):
    """POST /chat's handler on a fake Messages API answering ``status`` + ``payload``."""
    import httpx

    monkeypatch.setenv("EYE_ENV_FILE", "")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")

    from app.api.chat import ChatRequest, chat
    from app.config import get_settings
    from app.inference.claude_http import ClaudeHTTPClient

    get_settings.cache_clear()
    client = ClaudeHTTPClient(
        "test-key", transport=httpx.MockTransport(lambda _: httpx.Response(status, json=payload))
    )
    request = SimpleNamespace(app=SimpleNamespace(state=SimpleNamespace(chat_client=client)))
    return asyncio.run(chat(request, ChatRequest(message=QUESTION)))


def _claude_call_lines(caplog):
    return [r.getMessage() for r in caplog.records if r.getMessage().startswith("claude_call")]


def test_chat_logs_its_claude_call_with_tokens(monkeypatch, caplog):
    caplog.set_level(logging.INFO, logger="eyedetect")
    reply = _run_chat(
        monkeypatch,
        200,
        {
            "content": [{"type": "text", "text": "Umumiy maslahat, tashxis emas."}],
            "usage": {"input_tokens": 111, "output_tokens": 22},
        },
    )

    assert reply.reply == "Umumiy maslahat, tashxis emas."
    [line] = _claude_call_lines(caplog)
    for part in ("task=chat", "outcome=ok", "input_tokens=111", "output_tokens=22"):
        assert part in line, line
    # what the user typed is health data: it never reaches the logs
    assert all(QUESTION not in r.getMessage() for r in caplog.records)


def test_chat_logs_a_failed_claude_call(monkeypatch, caplog):
    caplog.set_level(logging.INFO, logger="eyedetect")
    error = {"type": "error", "error": {"type": "overloaded_error", "message": "Overloaded"}}

    with pytest.raises(Exception) as info:
        _run_chat(monkeypatch, 529, error)

    assert type(info.value).__name__ == "ClaudeAPIError"
    [line] = _claude_call_lines(caplog)
    for part in ("task=chat", "outcome=api_error", "http_status=529"):
        assert part in line, line


def test_chat_logs_an_empty_reply_as_invalid_output(monkeypatch, caplog):
    caplog.set_level(logging.INFO, logger="eyedetect")

    with pytest.raises(Exception) as info:
        _run_chat(monkeypatch, 200, {"content": [], "usage": {"input_tokens": 5, "output_tokens": 0}})

    assert getattr(info.value, "error", None) == "inference_error"
    [line] = _claude_call_lines(caplog)
    for part in ("task=chat", "outcome=invalid_output", "input_tokens=5"):
        assert part in line, line
