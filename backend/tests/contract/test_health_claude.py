"""GET /health/ready also checks that Claude answers (2026-12-09).

The tester asked for it: readiness said "ready" while analyses could still fail.
The check is one real call that asks for one token, so it is billed: 11 tokens
measured on 2026-12-09, where one analysis uses about 4,300. The answer is
cached, so an unauthenticated caller cannot turn probes into a stream of calls.
"""

from __future__ import annotations

import asyncio
from typing import Any

import pytest

from tests.contract.test_claude_wiring import MODEL, ClaudeApp, claude_app  # noqa: F401
from tests.fakes import FakeAnthropic, make_assessment


def _ready(claude_app: ClaudeApp) -> Any:
    return claude_app.client.get("/health/ready")


def test_readiness_checks_claude_with_one_tiny_call(claude_app: ClaudeApp) -> None:
    fake = claude_app.use(FakeAnthropic.returning(make_assessment()))

    response = _ready(claude_app)

    assert response.status_code == 200, response.text
    assert response.json() == {
        "status": "ready",
        "checks": {"database": True, "storage": True, "model": True, "claude": True},
    }
    [body] = fake.calls
    assert body == {
        "model": MODEL,
        "max_tokens": 1,
        "messages": [{"role": "user", "content": "ping"}],
    }
    assert fake.timeouts[0] <= 5


def test_readiness_reuses_a_good_answer_for_a_minute(
    claude_app: ClaudeApp, monkeypatch: pytest.MonkeyPatch
) -> None:
    now = [1000.0]
    monkeypatch.setattr("app.main._clock", lambda: now[0])
    fake = claude_app.use(FakeAnthropic.returning(make_assessment()))

    _ready(claude_app)
    now[0] += 59
    _ready(claude_app)
    assert len(fake.calls) == 1

    now[0] += 2
    _ready(claude_app)
    assert len(fake.calls) == 2


def test_a_failed_claude_check_is_503_and_shows_no_upstream_text(
    claude_app: ClaudeApp,
) -> None:
    from app.inference.claude_http import ClaudeAPIError

    claude_app.use(
        FakeAnthropic.failing(
            ClaudeAPIError(401, "authentication_error", "invalid x-api-key", "req_secret")
        )
    )

    response = _ready(claude_app)

    assert response.status_code == 503, response.text
    # Booleans only: no status code, error type, upstream text or request id.
    assert response.json() == {
        "status": "not_ready",
        "checks": {"database": True, "storage": True, "model": True, "claude": False},
    }


def test_a_failed_claude_check_is_retried_after_ten_seconds(
    claude_app: ClaudeApp, monkeypatch: pytest.MonkeyPatch
) -> None:
    # One upstream hiccup must not read as a minute-long outage.
    now = [1000.0]
    monkeypatch.setattr("app.main._clock", lambda: now[0])
    fake = claude_app.use(FakeAnthropic.failing(TimeoutError()))

    _ready(claude_app)
    now[0] += 9
    _ready(claude_app)
    assert len(fake.calls) == 1

    now[0] += 2
    fake.error = None
    fake.response = FakeAnthropic.returning(make_assessment()).response
    response = _ready(claude_app)
    assert len(fake.calls) == 2
    assert response.status_code == 200, response.text
    assert response.json()["checks"]["claude"] is True


def test_the_cache_counts_wall_clock_time(
    claude_app: ClaudeApp, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Vercel pauses an idle instance between requests, and nothing documents that a
    # monotonic clock advances during the pause. If it stopped, one cached answer,
    # even a failure, could outlive its TTL by hours.
    import time

    real_time = time.time
    offset = [0.0]
    monkeypatch.setattr(time, "time", lambda: real_time() + offset[0])
    fake = claude_app.use(FakeAnthropic.returning(make_assessment()))

    _ready(claude_app)
    offset[0] += 61
    _ready(claude_app)

    assert len(fake.calls) == 2


def test_concurrent_probes_share_one_claude_call(claude_app: ClaudeApp) -> None:
    import httpx

    class SlowFake(FakeAnthropic):
        async def create_message(self, body: dict[str, Any], *, timeout: float) -> dict[str, Any]:
            await asyncio.sleep(0.05)
            return await super().create_message(body, timeout=timeout)

    fake = claude_app.use(SlowFake.returning(make_assessment()))

    async def five_probes() -> list[Any]:
        transport = httpx.ASGITransport(app=claude_app.client.app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            return list(await asyncio.gather(*(client.get("/health/ready") for _ in range(5))))

    responses = asyncio.run(five_probes())

    # Only checks.claude: concurrent probes on local storage share one .readiness file.
    assert [r.json()["checks"]["claude"] for r in responses] == [True] * 5
    assert len(fake.calls) == 1


def test_without_a_key_readiness_is_503(claude_app: ClaudeApp) -> None:
    # /predict answers 503 model_unavailable then, so readiness must not say ready.
    from app.config import get_settings
    from app.inference.claude_engine import ClaudeEngine

    claude_app.client.app.state.engine = ClaudeEngine(
        get_settings().model_copy(update={"anthropic_api_key": None})
    )

    response = _ready(claude_app)

    assert response.status_code == 503, response.text
    assert response.json() == {
        "status": "not_ready",
        "checks": {"database": True, "storage": True, "model": True, "claude": False},
    }
