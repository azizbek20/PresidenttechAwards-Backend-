"""POST /api/v1/analyze (external_eye, Claude) with a photo that is not an external eye."""

from __future__ import annotations

import json
from typing import Any, get_args

from tests.contract.conftest import upload
from tests.contract.test_claude_wiring import ClaudeApp, claude_app  # noqa: F401
from tests.fakes import FakeAnthropic


def test_a_fundus_photo_sent_as_external_eye_is_ungradable_not_500(
    claude_app: ClaudeApp,  # noqa: F811
    refer_jpeg_bytes: bytes,
) -> None:
    # Production, 2026-12-09: an IDRiD fundus JPEG sent as external_eye was 500 inference_error twice.
    from app.analysis.claude_analyzer import ClaudeExternalEyeAnalyzer, ExternalEyeCode
    from app.config import get_settings

    answer: dict[str, Any] = {
        "image_type": "other",
        "gradable": True,
        "quality_issues": [],
        "top_finding": "normal",
        "probability": 0.0,
        "findings": [
            {"code": code, "probability": 0.0, "risk": "low"} for code in get_args(ExternalEyeCode)
        ],
        "rationale": "A retinal fundus photograph, not an external eye.",
    }
    fake = FakeAnthropic(
        response={"stop_reason": "end_turn", "content": [{"type": "text", "text": json.dumps(answer)}]}
    )
    settings = get_settings().model_copy(update={"anthropic_api_key": "test-key"})
    claude_app.client.app.state.external_eye_analyzer = ClaudeExternalEyeAnalyzer(settings, client=fake)

    response = claude_app.client.post(
        "/api/v1/analyze", files=upload(refer_jpeg_bytes), data={"analysis_type": "external_eye"}
    )

    assert response.status_code == 200, response.text
    body = response.json()
    assert body["risk_level"] == "ungradable"
    assert body["findings"] == []
    assert len(fake.calls) == 1
    stored = claude_app.client.get(f"/api/v1/analyses/{body['analysis_id']}")
    assert stored.status_code == 200, stored.text
    assert stored.json()["risk_level"] == "ungradable"
