"""POST /api/v1/analyze (external_eye, Claude) with a photo that is not an external eye."""

from __future__ import annotations

import json
from typing import Any, get_args

import pytest

from tests.contract.conftest import upload
from tests.contract.test_claude_wiring import ClaudeApp, claude_app  # noqa: F401
from tests.fakes import FakeAnthropic


def _answer(*, image_type: str, gradable: bool, top: float, rest: float) -> dict[str, Any]:
    from app.analysis.claude_analyzer import ExternalEyeCode

    codes = get_args(ExternalEyeCode)
    return {
        "image_type": image_type,
        "gradable": gradable,
        "quality_issues": [],
        "top_finding": codes[0],
        "probability": top,
        "findings": [
            {"code": code, "probability": top if i == 0 else rest, "risk": "low"}
            for i, code in enumerate(codes)
        ],
        "rationale": "Visible signs are limited.",
    }


def _analyze(claude_app: ClaudeApp, image: bytes, answer: dict[str, Any]) -> tuple[Any, FakeAnthropic]:
    from app.analysis.claude_analyzer import ClaudeExternalEyeAnalyzer
    from app.config import get_settings

    fake = FakeAnthropic(
        response={"stop_reason": "end_turn", "content": [{"type": "text", "text": json.dumps(answer)}]}
    )
    settings = get_settings().model_copy(update={"anthropic_api_key": "test-key"})
    claude_app.client.app.state.external_eye_analyzer = ClaudeExternalEyeAnalyzer(settings, client=fake)
    response = claude_app.client.post(
        "/api/v1/analyze", files=upload(image), data={"analysis_type": "external_eye"}
    )
    return response, fake


def test_a_fundus_photo_sent_as_external_eye_is_ungradable_not_500(
    claude_app: ClaudeApp,  # noqa: F811
    refer_jpeg_bytes: bytes,
) -> None:
    # Production, 2026-12-09: an IDRiD fundus JPEG sent as external_eye was 500 inference_error twice.
    answer = _answer(image_type="other", gradable=True, top=0.0, rest=0.0)

    response, fake = _analyze(claude_app, refer_jpeg_bytes, answer)

    assert response.status_code == 200, response.text
    body = response.json()
    assert body["risk_level"] == "ungradable"
    assert body["findings"] == []
    assert len(fake.calls) == 1
    stored = claude_app.client.get(f"/api/v1/analyses/{body['analysis_id']}")
    assert stored.status_code == 200, stored.text
    assert stored.json()["risk_level"] == "ungradable"


# The other side of that boundary: an invalid answer about a real eye photo has no fallback verdict.
@pytest.mark.parametrize("defect", ["missing-code", "sum-0.93"])
def test_an_invalid_gradable_external_eye_answer_is_still_500_and_not_stored(
    claude_app: ClaudeApp,  # noqa: F811
    refer_jpeg_bytes: bytes,
    defect: str,
) -> None:
    answer = _answer(image_type="external_eye", gradable=True, top=0.4, rest=0.03)
    if defect == "missing-code":
        answer["findings"].pop()
    else:
        answer["findings"][0]["probability"] = answer["probability"] = 0.33

    response, fake = _analyze(claude_app, refer_jpeg_bytes, answer)

    assert response.status_code == 500, response.text
    assert response.json()["error"] == "inference_error"
    assert len(fake.calls) == 1
    assert claude_app.client.get("/api/v1/analyses").json() == []
