"""External-eye adapter: prompt version switch and the optional both-eyes photo (no network)."""

from __future__ import annotations

import asyncio
from typing import Any, get_args

import pytest

from tests.unit.test_claude_analyzer import FakeClaudeClient, _payload, _response


def _analyzer(client: Any, **env: str) -> Any:
    from app.analysis.claude_analyzer import ClaudeExternalEyeAnalyzer
    from app.config import Settings

    return ClaudeExternalEyeAnalyzer(Settings(ANTHROPIC_API_KEY="test-key", **env), client=client)


@pytest.fixture(autouse=True)
def _tagged_prepare(monkeypatch: pytest.MonkeyPatch) -> None:
    import app.analysis.claude_analyzer as module

    # Keep each photo recognisable in the request body.
    monkeypatch.setattr(module, "prepare_jpeg", lambda raw: b"prepared:" + raw)


def _types(body: dict[str, Any]) -> list[str]:
    return [block["type"] for block in body["messages"][0]["content"]]


def _image_data(body: dict[str, Any]) -> list[str]:
    import base64

    return [
        base64.standard_b64decode(block["source"]["data"]).decode()
        for block in body["messages"][0]["content"]
        if block["type"] == "image"
    ]


def test_v1_prompt_stays_the_default() -> None:
    from app.analysis.claude_analyzer import SYSTEM_PROMPT

    client = FakeClaudeClient(_response(_payload()))
    analyzer = _analyzer(client)
    asyncio.run(analyzer.assess(b"close"))

    assert client.body is not None
    assert client.body["system"] == SYSTEM_PROMPT
    assert analyzer.model_version.endswith("/external-eye-prompt-v1")


def test_v2_prompt_is_chosen_by_setting_and_named_in_the_model_version() -> None:
    from app.analysis.claude_analyzer import SYSTEM_PROMPT_V2

    client = FakeClaudeClient(_response(_payload()))
    analyzer = _analyzer(client, EXTERNAL_EYE_PROMPT_VERSION="v2")
    asyncio.run(analyzer.assess(b"close"))

    assert client.body is not None
    assert client.body["system"] == SYSTEM_PROMPT_V2
    assert analyzer.model_version.endswith("/external-eye-prompt-v2")


def test_an_unknown_prompt_version_is_rejected_at_startup() -> None:
    from pydantic import ValidationError

    from app.config import Settings

    with pytest.raises(ValidationError):
        Settings(ANTHROPIC_API_KEY="test-key", EXTERNAL_EYE_PROMPT_VERSION="v9")


def test_v2_prompt_names_every_code_and_the_both_eyes_rule() -> None:
    from app.analysis.claude_analyzer import SYSTEM_PROMPT_V2, ExternalEyeCode

    for code in get_args(ExternalEyeCode):
        assert code in SYSTEM_PROMPT_V2, code
    # Alignment, lid-height and size comparisons need both eyes in view.
    assert "both eyes" in SYSTEM_PROMPT_V2.lower()


def test_one_photo_keeps_the_single_image_request() -> None:
    client = FakeClaudeClient(_response(_payload()))
    asyncio.run(_analyzer(client).assess_with_usage(b"close"))

    assert client.body is not None
    assert _types(client.body) == ["image", "text"]
    assert _image_data(client.body) == ["prepared:close"]


def test_both_eyes_photo_is_sent_second_and_each_photo_is_labelled() -> None:
    client = FakeClaudeClient(_response(_payload()))
    asyncio.run(_analyzer(client).assess_with_usage(b"close", b"both"))

    assert client.body is not None
    assert _types(client.body) == ["text", "image", "text", "image", "text"]
    assert _image_data(client.body) == ["prepared:close", "prepared:both"]
    content = client.body["messages"][0]["content"]
    assert "close-up" in content[0]["text"].lower()
    assert "both eyes" in content[2]["text"].lower()
