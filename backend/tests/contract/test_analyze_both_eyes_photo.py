"""POST /api/v1/analyze with the optional second photo, `file_both_eyes` (external_eye only)."""

from __future__ import annotations

from typing import Any

from tests.contract.test_analyze_non_eye_photo import _answer
from tests.contract.test_claude_wiring import ClaudeApp, claude_app  # noqa: F401
from tests.fakes import FakeAnthropic


def _use_fake(claude_app: ClaudeApp) -> FakeAnthropic:
    import json

    from app.analysis.claude_analyzer import ClaudeExternalEyeAnalyzer
    from app.config import get_settings

    answer = _answer(image_type="external_eye", gradable=True, top=0.4, rest=0.03)
    fake = FakeAnthropic(
        response={"stop_reason": "end_turn", "content": [{"type": "text", "text": json.dumps(answer)}]}
    )
    settings = get_settings().model_copy(update={"anthropic_api_key": "test-key"})
    claude_app.client.app.state.external_eye_analyzer = ClaudeExternalEyeAnalyzer(settings, client=fake)
    return fake


def _post(claude_app: ClaudeApp, close: bytes, both: bytes | None, analysis_type: str = "external_eye") -> Any:
    files: dict[str, Any] = {"file": ("eye.jpg", close, "image/jpeg")}
    if both is not None:
        files["file_both_eyes"] = ("both.jpg", both, "image/jpeg")
    return claude_app.client.post("/api/v1/analyze", files=files, data={"analysis_type": analysis_type})


def _image_count(body: dict[str, Any]) -> int:
    return sum(1 for block in body["messages"][0]["content"] if block["type"] == "image")


def test_both_eyes_photo_reaches_claude_with_the_close_up(
    claude_app: ClaudeApp,  # noqa: F811
    refer_jpeg_bytes: bytes,
    norefer_jpeg_bytes: bytes,
) -> None:
    fake = _use_fake(claude_app)

    response = _post(claude_app, refer_jpeg_bytes, norefer_jpeg_bytes)

    assert response.status_code == 200, response.text
    assert len(fake.calls) == 1
    assert _image_count(fake.calls[0]) == 2


def test_without_the_second_photo_one_image_is_sent(
    claude_app: ClaudeApp,  # noqa: F811
    refer_jpeg_bytes: bytes,
) -> None:
    fake = _use_fake(claude_app)

    response = _post(claude_app, refer_jpeg_bytes, None)

    assert response.status_code == 200, response.text
    assert _image_count(fake.calls[0]) == 1


def test_both_eyes_photo_is_refused_for_other_analysis_types(
    claude_app: ClaudeApp,  # noqa: F811
    refer_jpeg_bytes: bytes,
    norefer_jpeg_bytes: bytes,
) -> None:
    fake = _use_fake(claude_app)

    response = _post(claude_app, refer_jpeg_bytes, norefer_jpeg_bytes, analysis_type="skin")

    assert response.status_code == 422, response.text
    assert response.json()["error"] == "validation_error"
    assert fake.calls == []


def test_an_unreadable_both_eyes_photo_is_invalid_image_and_not_sent(
    claude_app: ClaudeApp,  # noqa: F811
    refer_jpeg_bytes: bytes,
) -> None:
    fake = _use_fake(claude_app)

    response = _post(claude_app, refer_jpeg_bytes, b"not an image")

    assert response.status_code == 400, response.text
    assert response.json()["error"] == "invalid_image"
    assert fake.calls == []
    assert claude_app.client.get("/api/v1/analyses").json() == []


def test_a_different_both_eyes_photo_is_not_replayed_from_dedup(
    claude_app: ClaudeApp,  # noqa: F811
    refer_jpeg_bytes: bytes,
    norefer_jpeg_bytes: bytes,
) -> None:
    fake = _use_fake(claude_app)

    first = _post(claude_app, refer_jpeg_bytes, None)
    second = _post(claude_app, refer_jpeg_bytes, norefer_jpeg_bytes)
    again = _post(claude_app, refer_jpeg_bytes, norefer_jpeg_bytes)

    assert first.status_code == second.status_code == again.status_code == 200
    # Same close-up, new both-eyes photo: a fresh call. The exact same pair: replayed.
    assert len(fake.calls) == 2
    assert again.json()["analysis_id"] == second.json()["analysis_id"]
