"""External-eye Claude adapter contract, exercised without network calls."""

from __future__ import annotations

import asyncio
import json
from typing import Any, get_args

import pytest


def _payload(*, gradable: bool = True) -> dict[str, Any]:
    from app.analysis.claude_analyzer import ExternalEyeCode

    codes = get_args(ExternalEyeCode)
    findings = [
        {
            "code": code,
            "probability": 0.4 if index == 0 else (0.03 if gradable else 0.0),
            "risk": "low" if index == 0 else "medium",
        }
        for index, code in enumerate(codes)
    ]
    return {
        "image_type": "external_eye" if gradable else "other",
        "gradable": gradable,
        "quality_issues": [] if gradable else ["small_field"],
        "top_finding": codes[0],
        "probability": 0.4 if gradable else 0.0,
        "findings": findings,
        "rationale": "Visible signs are limited.",
    }


class FakeClaudeClient:
    def __init__(self, response: dict[str, Any]) -> None:
        self.response = response
        self.body: dict[str, Any] | None = None

    async def create_message(self, body: dict[str, Any], *, timeout: float) -> dict[str, Any]:
        self.body = body
        return self.response


def _response(value: Any, *, stop_reason: str = "end_turn") -> dict[str, Any]:
    text = value if isinstance(value, str) else json.dumps(value)
    return {"stop_reason": stop_reason, "content": [{"type": "text", "text": text}]}


def _analyzer(client: Any) -> Any:
    from app.analysis.claude_analyzer import ClaudeExternalEyeAnalyzer
    from app.config import Settings

    return ClaudeExternalEyeAnalyzer(
        Settings(ANTHROPIC_API_KEY="test-key"),
        client=client,
    )


def test_assess_accepts_all_classes_and_a_valid_gradable_result(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import app.analysis.claude_analyzer as module

    monkeypatch.setattr(module, "prepare_jpeg", lambda _: b"prepared-jpeg")
    client = FakeClaudeClient(_response(_payload()))
    result = asyncio.run(_analyzer(client).assess(b"raw-jpeg"))

    assert len(result["findings"]) == 21
    assert result["top_finding"] == "normal"
    assert client.body is not None
    assert client.body["messages"][0]["content"][0]["source"]["data"]


@pytest.mark.parametrize(
    "mutate",
    [
        lambda value: value["findings"].__setitem__(1, {**value["findings"][1], "probability": 0.2}),
        lambda value: value.update(top_finding="nystagmus"),
        lambda value: value["findings"].__setitem__(1, {**value["findings"][1], "code": "normal"}),
        lambda value: value["findings"].pop(),
    ],
    ids=["probabilities-do-not-sum", "wrong-top-finding", "duplicate-class", "missing-class"],
)
def test_assess_rejects_inconsistent_gradable_results(
    monkeypatch: pytest.MonkeyPatch, mutate: Any
) -> None:
    import app.analysis.claude_analyzer as module

    monkeypatch.setattr(module, "prepare_jpeg", lambda _: b"prepared-jpeg")
    value = _payload()
    mutate(value)

    with pytest.raises(module.ClaudeExternalEyeOutputError):
        asyncio.run(_analyzer(FakeClaudeClient(_response(value))).assess(b"raw-jpeg"))


# The 2026-12-08 eval: 31 of 298 answers summed to 0.98-1.02 and were rejected (500).
@pytest.mark.parametrize("top", [0.38, 0.42], ids=["sum-0.98", "sum-1.02"])
def test_assess_renormalises_a_sum_slightly_off_one(
    monkeypatch: pytest.MonkeyPatch, top: float
) -> None:
    import app.analysis.claude_analyzer as module

    monkeypatch.setattr(module, "prepare_jpeg", lambda _: b"prepared-jpeg")
    value = _payload()
    value["findings"][0]["probability"] = top
    value["probability"] = top
    total = top + 20 * 0.03

    result = asyncio.run(_analyzer(FakeClaudeClient(_response(value))).assess(b"raw-jpeg"))

    assert sum(item["probability"] for item in result["findings"]) == pytest.approx(1.0)
    assert result["findings"][0]["probability"] == pytest.approx(top / total)
    assert result["findings"][1]["probability"] == pytest.approx(0.03 / total)
    assert result["probability"] == pytest.approx(top / total)


@pytest.mark.parametrize("top", [0.33, 0.47], ids=["sum-0.93", "sum-1.07"])
def test_assess_rejects_a_sum_far_from_one(
    monkeypatch: pytest.MonkeyPatch, top: float
) -> None:
    import app.analysis.claude_analyzer as module

    monkeypatch.setattr(module, "prepare_jpeg", lambda _: b"prepared-jpeg")
    value = _payload()
    value["findings"][0]["probability"] = top
    value["probability"] = top

    with pytest.raises(module.ClaudeExternalEyeOutputError):
        asyncio.run(_analyzer(FakeClaudeClient(_response(value))).assess(b"raw-jpeg"))


def test_assess_accepts_a_top_finding_tied_with_another_code(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import app.analysis.claude_analyzer as module

    monkeypatch.setattr(module, "prepare_jpeg", lambda _: b"prepared-jpeg")
    value = _payload()
    for index, item in enumerate(value["findings"]):
        item["probability"] = 0.31 if index < 2 else 0.02
    value["top_finding"] = value["findings"][1]["code"]
    value["probability"] = 0.31

    result = asyncio.run(_analyzer(FakeClaudeClient(_response(value))).assess(b"raw-jpeg"))

    assert result["top_finding"] == value["findings"][1]["code"]


@pytest.mark.parametrize(
    "response",
    [
        _response("not json"),
        _response({"error": "refused"}, stop_reason="refusal"),
    ],
    ids=["malformed-json", "refusal"],
)
def test_assess_rejects_refusal_and_malformed_json(
    monkeypatch: pytest.MonkeyPatch, response: dict[str, Any]
) -> None:
    import app.analysis.claude_analyzer as module

    monkeypatch.setattr(module, "prepare_jpeg", lambda _: b"prepared-jpeg")

    with pytest.raises(module.ClaudeExternalEyeOutputError):
        asyncio.run(_analyzer(FakeClaudeClient(response)).assess(b"raw-jpeg"))


def test_assess_accepts_ungradable_image_without_probability_sum(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import app.analysis.claude_analyzer as module

    monkeypatch.setattr(module, "prepare_jpeg", lambda _: b"prepared-jpeg")
    result = asyncio.run(
        _analyzer(FakeClaudeClient(_response(_payload(gradable=False)))).assess(b"raw-jpeg")
    )

    assert result["image_type"] == "other"
    assert result["gradable"] is False


# 2026-12-09: an IDRiD fundus photo sent as external_eye was a 500, not ungradable.
# Only a gradable external-eye answer's findings are used, so no other answer's can fail it.
@pytest.mark.parametrize(
    ("image_type", "gradable", "findings"),
    [
        ("other", True, "all-zero"),
        ("other", True, "empty"),
        ("other", False, "empty"),
        ("external_eye", False, "short"),
    ],
    ids=["other-gradable-sum-0", "other-gradable-empty", "other-ungradable-empty", "eye-ungradable-short"],
)
def test_assess_ignores_the_findings_of_an_answer_that_is_not_a_gradable_eye_photo(
    monkeypatch: pytest.MonkeyPatch, image_type: str, gradable: bool, findings: str
) -> None:
    import app.analysis.claude_analyzer as module
    from app.analysis.catalog import get_type

    monkeypatch.setattr(module, "prepare_jpeg", lambda _: b"prepared-jpeg")
    value = _payload()
    value.update(image_type=image_type, gradable=gradable, probability=0.0)
    if findings == "all-zero":
        for item in value["findings"]:
            item["probability"] = 0.0
    else:
        value["findings"] = [] if findings == "empty" else value["findings"][:3]

    result = asyncio.run(_analyzer(FakeClaudeClient(_response(value))).assess(b"raw-jpeg"))

    assert module.external_eye_probs(result, get_type("external_eye")) is None


def test_close_releases_analyzer_owned_http_client(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import app.analysis.claude_analyzer as module
    from app.config import Settings

    client = FakeClaudeClient(_response(_payload()))
    client.closed = False

    async def close() -> None:
        client.closed = True

    client.close = close
    monkeypatch.setattr(module, "ClaudeHTTPClient", lambda **_: client)
    analyzer = module.ClaudeExternalEyeAnalyzer(Settings(ANTHROPIC_API_KEY="test-key"))

    asyncio.run(analyzer.close())

    assert client.closed is True


def test_app_lifespan_closes_claude_http_clients(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Any
) -> None:
    from tests.contract._appkit import build_client

    app_context = build_client(
        monkeypatch,
        tmp_path,
        EYE_MODEL_SOURCE="claude",
        ANTHROPIC_API_KEY="test-key",
    )
    client = next(app_context)
    external_http = client.app.state.external_eye_analyzer._client._http
    engine_http = client.app.state.engine._client._http
    assert not external_http.is_closed
    assert not engine_http.is_closed

    app_context.close()

    assert external_http.is_closed
    assert engine_http.is_closed


def _external_eye_type() -> Any:
    from app.analysis.catalog import get_type

    return get_type("external_eye")


def test_external_eye_probs_follow_catalogue_order() -> None:
    from app.analysis.claude_analyzer import external_eye_probs

    atype = _external_eye_type()
    payload = _payload()
    payload["findings"].reverse()  # Claude's order must not matter
    probs = external_eye_probs(payload, atype)

    assert probs is not None
    assert len(probs) == len(atype.conditions)
    by_code = {item["code"]: item["probability"] for item in payload["findings"]}
    assert probs == [by_code[c.code] for c in atype.conditions]


def test_external_eye_probs_is_none_for_ungradable_or_non_eye() -> None:
    from app.analysis.claude_analyzer import external_eye_probs

    atype = _external_eye_type()
    assert external_eye_probs(_payload(gradable=False), atype) is None
    other = _payload()
    other["image_type"] = "other"
    assert external_eye_probs(other, atype) is None


def test_external_eye_risk_comes_from_the_catalogue_not_from_claude() -> None:
    """Claude labels a low-risk sign 'high': the server verdict must ignore that."""
    from app.analysis.claude_analyzer import external_eye_probs
    from app.api.analyze import overall_risk

    atype = _external_eye_type()
    payload = _payload()
    for item in payload["findings"]:
        item["probability"] = 0.6 if item["code"] == "pinguecula" else 0.02
        item["risk"] = "high"
    probs = external_eye_probs(payload, atype)

    assert probs is not None
    assert overall_risk(atype, probs) == "low"  # pinguecula is "low" in the catalogue


def test_ungradable_with_a_good_photo_does_not_blame_image_quality() -> None:
    """Quality gate passed but the model found no eye: 'retake, poor quality' is wrong."""
    from app.analysis.catalog import recommendation

    atype = _external_eye_type()
    poor = recommendation(atype, "ungradable")
    not_found = recommendation(atype, "ungradable", quality="good")

    assert "sifati" in poor
    assert "sifati" not in not_found
    assert "ko'rinmadi" in not_found
