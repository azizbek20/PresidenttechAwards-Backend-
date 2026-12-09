"""Unit tests for ``eval/run_external_eye_eval.py``. No network, fake client only."""

from __future__ import annotations

import asyncio
import base64
import datetime
import hashlib
import importlib.util
import io
import json
import re
import sys
from collections.abc import Iterator
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest
from PIL import Image

from tests.fakes import FakeAnthropic, message_response

BACKEND = Path(__file__).resolve().parents[2]
SCRIPT = BACKEND / "eval" / "run_external_eye_eval.py"
MODNAME = "run_external_eye_eval"
JPEG_MAGIC = b"\xff\xd8\xff"


def _purge_app() -> None:
    for name in [n for n in sys.modules if n == "app" or n.startswith("app.")]:
        del sys.modules[name]


@pytest.fixture
def ev(monkeypatch: pytest.MonkeyPatch) -> Iterator[ModuleType]:
    for name in (
        "ANTHROPIC_API_KEY",
        "CLAUDE_MODEL",
        "CLAUDE_MAX_TOKENS",
        "CLAUDE_TIMEOUT_S",
        "PROMPT_VERSION",
        "MAX_UPLOAD_MB",
        "QUALITY_BLUR_MIN_VAR",
    ):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("EYE_ENV_FILE", "")
    _purge_app()
    spec = importlib.util.spec_from_file_location(MODNAME, SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[MODNAME] = module
    try:
        spec.loader.exec_module(module)
        yield module
    finally:
        sys.modules.pop(MODNAME, None)
        _purge_app()


def make_settings(**env: Any) -> Any:
    from app.config import Settings

    values: dict[str, Any] = {"EYE_MODE": "demo", "EYE_MODEL_SOURCE": "claude"}
    values.update(env)
    return Settings(**values)


def make_external_eye_assessment(
    top_finding: str = "normal",
    *,
    gradable: bool = True,
    image_type: str = "external_eye",
    top_prob: float = 0.60,
    quality_issues: list[str] | None = None,
) -> Any:
    """Build a valid ``ExternalEyeAssessment`` using the production Pydantic model."""
    from app.analysis.claude_analyzer import (
        EXTERNAL_EYE_CODES,
        ExternalEyeAssessment,
        ExternalEyeFinding,
    )

    n_other = len(EXTERNAL_EYE_CODES) - 1
    rest = round((1.0 - top_prob) / n_other, 6) if gradable else 0.0
    findings: list[ExternalEyeFinding] = []
    for code in EXTERNAL_EYE_CODES:
        prob = top_prob if (gradable and code == top_finding) else rest
        risk = "low" if code == "normal" else "medium"
        findings.append(ExternalEyeFinding(code=code, probability=prob, risk=risk))
    if gradable:
        # Correct any floating-point rounding residue on the top finding so sum == 1.0.
        delta = round(1.0 - sum(f.probability for f in findings), 6)
        findings = [
            f.model_copy(update={"probability": round(f.probability + delta, 6)})
            if f.code == top_finding
            else f
            for f in findings
        ]
        top_value = next(f.probability for f in findings if f.code == top_finding)
    else:
        top_value = 0.0
    findings.sort(key=lambda f: f.probability, reverse=True)
    return ExternalEyeAssessment(
        image_type=image_type,
        gradable=gradable,
        quality_issues=quality_issues if quality_issues is not None else ([] if gradable else ["blur"]),
        top_finding=top_finding,
        probability=top_value,
        findings=findings,
        rationale="Synthetic test assessment.",
    )


class SequenceFakeAnthropic(FakeAnthropic):
    """Subclass of ``tests.fakes.FakeAnthropic`` that pops per-call responses or errors."""

    def __init__(self, steps: list[dict[str, Any] | BaseException], *, delay: float = 0.0) -> None:
        super().__init__()
        self._steps = list(steps)
        self._delay = delay
        self.in_flight = 0
        self.max_in_flight = 0
        self.closed = 0

    async def create_message(self, body: dict[str, Any], *, timeout: float) -> dict[str, Any]:
        index = len(self.calls)
        self.calls.append(body)
        self.timeouts.append(timeout)
        self.in_flight += 1
        self.max_in_flight = max(self.max_in_flight, self.in_flight)
        try:
            if self._delay:
                await asyncio.sleep(self._delay)
            step = self._steps[index] if index < len(self._steps) else self._steps[-1]
            if isinstance(step, BaseException):
                raise step
            return step
        finally:
            self.in_flight -= 1

    async def close(self) -> None:
        self.closed += 1


def _sharp_small_jpeg(width: int = 80, height: int = 80) -> bytes:
    """High-contrast JPEG smaller than quality.MIN_SIDE_PX (300)."""
    img = Image.new("RGB", (width, height))
    px = img.load()
    assert px is not None
    for y in range(height):
        for x in range(width):
            v = 200 if (x + y) % 2 == 0 else 60
            px[x, y] = (v, v, v)
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=92)
    return buf.getvalue()


def _jpeg_with_exif_comment(base_jpeg: bytes, comment: str) -> bytes:
    """Embed a secret EXIF ImageDescription (tag 0x010E) into a sharp JPEG."""
    img = Image.open(io.BytesIO(base_jpeg))
    exif = img.getexif()
    exif[0x010E] = comment
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=92, exif=exif.tobytes())
    raw = buf.getvalue()
    assert comment.encode("ascii") in raw
    return raw


def _write_labels_csv(
    tmp_path: Path,
    entries: list[tuple[str, bytes | None, str, bool, str]],
) -> Path:
    lines = ["image_path,true_code,proxy,source_class,sha256"]
    for rel, data, true_code, proxy, source_class in entries:
        if data is not None:
            path = tmp_path / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
            digest = hashlib.sha256(data).hexdigest()
        else:
            digest = "0" * 64
        lines.append(f"{rel},{true_code},{'true' if proxy else 'false'},{source_class},{digest}")
    csv_path = tmp_path / "labels.csv"
    csv_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return csv_path


def _analyzer_with(client: FakeAnthropic, **settings_kw: Any) -> Any:
    from app.analysis.claude_analyzer import ClaudeExternalEyeAnalyzer

    settings = make_settings(**settings_kw).model_copy(
        update={"anthropic_api_key": "injected-fake-client"}
    )
    return ClaudeExternalEyeAnalyzer(settings, client=client)


# --------------------------------------------------------------------------
# wilson_ci, read_labels, classify_assessment
# --------------------------------------------------------------------------
def test_wilson_ci_matches_known_values(ev: ModuleType) -> None:
    low, high = ev.wilson_ci(90, 100)
    assert low == pytest.approx(0.8256, abs=1e-3)
    assert high == pytest.approx(0.9448, abs=1e-3)
    assert ev.wilson_ci(0, 0) is None
    assert ev.wilson_ci(0, 10)[0] == 0.0
    assert ev.wilson_ci(10, 10)[1] == 1.0


def test_read_labels_parses_valid_csv_and_resolves_relative_paths(
    ev: ModuleType, tmp_path: Path
) -> None:
    csv_path = tmp_path / "labels.csv"
    abs_img = tmp_path / "abs" / "b.png"
    csv_path.write_text(
        "image_path,true_code,proxy,source_class,sha256\n"
        "raw/Eyelid/1.jpeg,ptosis,true,Eyelid,abc123\n"
        f"{abs_img},out_of_catalogue,false,Uveitis,def456\n",
        encoding="utf-8",
    )
    rows = ev.read_labels(csv_path)
    assert len(rows) == 2
    assert rows[0].image_path == tmp_path / "raw" / "Eyelid" / "1.jpeg"
    assert rows[0].true_code == "ptosis"
    assert rows[0].proxy is True
    assert rows[0].source_class == "Eyelid"
    assert rows[1].image_path == abs_img
    assert rows[1].true_code == "out_of_catalogue"
    assert rows[1].proxy is False


@pytest.mark.parametrize("missing", ["image_path", "true_code", "proxy", "source_class", "sha256"])
def test_read_labels_rejects_missing_column(
    ev: ModuleType, tmp_path: Path, missing: str
) -> None:
    cols = [
        c for c in ("image_path", "true_code", "proxy", "source_class", "sha256") if c != missing
    ]
    csv_path = tmp_path / "labels.csv"
    csv_path.write_text(",".join(cols) + "\n" + ",".join("x" for _ in cols) + "\n", encoding="utf-8")
    with pytest.raises(ValueError, match=missing):
        ev.read_labels(csv_path)


@pytest.mark.parametrize(
    "bad_row",
    [
        "a.jpg,not_a_code,false,Normal,abc",
        "a.jpg,normal,maybe,Normal,abc",
        ",normal,false,Normal,abc",
        "a.jpg,normal,false,,abc",
        "a.jpg,normal,false,Normal,",
    ],
)
def test_read_labels_rejects_bad_row_naming_line(
    ev: ModuleType, tmp_path: Path, bad_row: str
) -> None:
    csv_path = tmp_path / "labels.csv"
    header = "image_path,true_code,proxy,source_class,sha256\n"
    good = "ok.jpg,normal,false,Normal,abc\n"
    csv_path.write_text(header + good * 2 + bad_row + "\n", encoding="utf-8")
    with pytest.raises(ValueError, match="4"):
        ev.read_labels(csv_path)


def test_classify_assessment_prediction_rule(ev: ModuleType) -> None:
    assert ev.classify_assessment(None, quality_ok=False) == ("UNGRADABLE", "GATE")
    assert ev.classify_assessment(
        {"gradable": True, "image_type": "external_eye", "top_finding": "cataract"},
        quality_ok=False,
    ) == ("UNGRADABLE", "GATE")
    assert ev.classify_assessment(
        {"gradable": False, "image_type": "external_eye", "top_finding": "normal"},
        quality_ok=True,
    ) == ("UNGRADABLE", "UNGRADABLE")
    assert ev.classify_assessment(
        {"gradable": True, "image_type": "other", "top_finding": "normal"},
        quality_ok=True,
    ) == ("UNGRADABLE", "UNGRADABLE")
    assert ev.classify_assessment(
        {"gradable": True, "image_type": "external_eye", "top_finding": "conjunctivitis"},
        quality_ok=True,
    ) == ("conjunctivitis", "conjunctivitis")


# --------------------------------------------------------------------------
# evaluate (with production ClaudeExternalEyeAnalyzer + FakeAnthropic)
# --------------------------------------------------------------------------
def test_evaluate_covers_gradable_other_ungradable_gate_and_errors(
    ev: ModuleType,
    tmp_path: Path,
    refer_jpeg_bytes: bytes,
    blurry_jpeg_bytes: bytes,
    text_file_bytes: bytes,
) -> None:
    small_bytes = _sharp_small_jpeg(80, 80)
    p_ok = tmp_path / "ok.jpg"
    p_ungrad = tmp_path / "ungrad.jpg"
    p_other = tmp_path / "other.jpg"
    p_api_err = tmp_path / "api_err.jpg"
    p_bad_json = tmp_path / "bad_json.jpg"
    p_blur = tmp_path / "blur.jpg"
    p_small = tmp_path / "small.jpg"
    p_txt = tmp_path / "txt.jpg"

    for p, b in (
        (p_ok, refer_jpeg_bytes),
        (p_ungrad, refer_jpeg_bytes),
        (p_other, refer_jpeg_bytes),
        (p_api_err, refer_jpeg_bytes),
        (p_bad_json, refer_jpeg_bytes),
        (p_blur, blurry_jpeg_bytes),
        (p_small, small_bytes),
        (p_txt, text_file_bytes),
    ):
        p.write_bytes(b)

    fake = SequenceFakeAnthropic(
        [
            message_response(make_external_eye_assessment("cataract")),
            message_response(make_external_eye_assessment("normal", gradable=False)),
            message_response(make_external_eye_assessment("normal", gradable=True, image_type="other")),
            TimeoutError("request timed out"),
            {"stop_reason": "end_turn", "content": [{"type": "text", "text": "{bad json"}]},
        ]
    )
    rows = [
        ev.LabelRow(p_ok, "cataract", False, "Cataract", "h1"),
        ev.LabelRow(p_ungrad, "cataract", False, "Cataract", "h2"),
        ev.LabelRow(p_other, "normal", False, "Normal", "h3"),
        ev.LabelRow(p_api_err, "conjunctivitis", False, "Conjunctivitis", "h4"),
        ev.LabelRow(p_bad_json, "ptosis", True, "Eyelid", "h5"),
        ev.LabelRow(p_blur, "normal", False, "Normal", "h6"),
        ev.LabelRow(p_small, "normal", False, "Normal", "h7"),
        ev.LabelRow(p_txt, "cataract", False, "Cataract", "h8"),
    ]
    results = asyncio.run(
        ev.evaluate(rows, _analyzer_with(fake), make_settings(), concurrency=1)
    )
    assert len(fake.calls) == 5  # gate failures (blur, small) and invalid_image never hit Claude

    r_ok, r_ungrad, r_other, r_api_err, r_bad_json, r_blur, r_small, r_txt = results
    assert (r_ok.prediction, r_ok.outcome, r_ok.error, r_ok.called_claude) == (
        "cataract",
        "cataract",
        None,
        True,
    )
    assert r_ok.input_tokens == 1234 and r_ok.output_tokens == 321
    assert r_ok.latency_ms is not None and r_ok.latency_ms >= 0.0

    assert (r_ungrad.prediction, r_ungrad.outcome, r_ungrad.error, r_ungrad.called_claude) == (
        "UNGRADABLE",
        "UNGRADABLE",
        None,
        True,
    )
    assert (r_other.prediction, r_other.outcome, r_other.error, r_other.called_claude) == (
        "UNGRADABLE",
        "UNGRADABLE",
        None,
        True,
    )
    assert r_api_err.prediction is None and r_api_err.outcome == "ERROR"
    assert r_api_err.error == "TimeoutError" and r_api_err.called_claude is True

    assert r_bad_json.prediction is None and r_bad_json.outcome == "ERROR"
    assert r_bad_json.error == "ClaudeExternalEyeOutputError" and r_bad_json.called_claude is True

    for gated in (r_blur, r_small):
        assert gated.prediction == "UNGRADABLE"
        assert gated.outcome == "GATE"
        assert gated.quality_ok is False
        assert gated.error is None
        assert gated.called_claude is False

    assert r_txt.prediction is None and r_txt.outcome == "ERROR"
    assert r_txt.error == "invalid_image" and r_txt.called_claude is False


def test_evaluate_too_large_and_empty_image_never_call_claude(
    ev: ModuleType, tmp_path: Path
) -> None:
    big = tmp_path / "big.jpg"
    big.write_bytes(JPEG_MAGIC + b"\x00" * (1024 * 1024 + 16))
    empty = tmp_path / "empty.jpg"
    empty.write_bytes(b"")
    fake = FakeAnthropic.returning(make_external_eye_assessment("normal"))
    rows = [
        ev.LabelRow(big, "normal", False, "Normal", "h1"),
        ev.LabelRow(empty, "normal", False, "Normal", "h2"),
    ]
    r_big, r_empty = asyncio.run(
        ev.evaluate(rows, _analyzer_with(fake, MAX_UPLOAD_MB=1), make_settings(MAX_UPLOAD_MB=1))
    )
    assert fake.calls == []
    assert (r_big.error, r_big.outcome, r_big.prediction) == ("too_large", "ERROR", None)
    assert (r_empty.error, r_empty.outcome, r_empty.prediction) == ("invalid_image", "ERROR", None)


def test_evaluate_concurrency_cap(
    ev: ModuleType, tmp_path: Path, refer_jpeg_bytes: bytes
) -> None:
    rows = []
    for i in range(6):
        p = tmp_path / f"img_{i}.jpg"
        p.write_bytes(refer_jpeg_bytes)
        rows.append(ev.LabelRow(p, "normal", False, "Normal", f"h{i}"))
    fake = SequenceFakeAnthropic(
        [message_response(make_external_eye_assessment("normal"))], delay=0.01
    )
    results = asyncio.run(
        ev.evaluate(rows, _analyzer_with(fake), make_settings(), concurrency=2)
    )
    assert len(results) == 6
    assert fake.max_in_flight == 2


def test_only_image_and_fixed_instructions_reach_fake_client(
    ev: ModuleType, tmp_path: Path, refer_jpeg_bytes: bytes
) -> None:
    from app.analysis.claude_analyzer import SYSTEM_PROMPT, USER_INSTRUCTION
    from app.inference.claude_engine import prepare_jpeg

    secret_exif = "SECRET_EXIF_PATIENT_ID_777"
    tagged_bytes = _jpeg_with_exif_comment(refer_jpeg_bytes, secret_exif)
    secret_rel = "secret_folder_alpha/SECRET_FILE_LABEL_CATARACT_999.jpg"
    csv_path = _write_labels_csv(
        tmp_path,
        [(secret_rel, tagged_bytes, "out_of_catalogue", False, "Uveitis")],
    )
    digest = hashlib.sha256(tagged_bytes).hexdigest()
    fake = FakeAnthropic.returning(make_external_eye_assessment("conjunctivitis"))
    rc = ev.main(["--labels", str(csv_path), "--out", str(tmp_path / "out")], client=fake)
    assert rc == 0
    assert len(fake.calls) == 1
    body = fake.calls[0]

    assert body["system"] == SYSTEM_PROMPT
    assert len(body["messages"]) == 1
    content = body["messages"][0]["content"]
    assert len(content) == 2
    assert content[0]["type"] == "image"
    assert content[0]["source"]["type"] == "base64"
    assert content[0]["source"]["media_type"] == "image/jpeg"
    assert content[1] == {"type": "text", "text": USER_INSTRUCTION}

    sent_jpeg = base64.standard_b64decode(content[0]["source"]["data"])
    assert sent_jpeg == prepare_jpeg(tagged_bytes)
    assert secret_exif.encode("ascii") not in sent_jpeg

    serialized = json.dumps(body)
    for forbidden in (
        "secret_folder_alpha",
        "SECRET_FILE_LABEL_CATARACT_999",
        "Uveitis",
        "out_of_catalogue",
        digest,
        secret_exif,
        "injected-fake-client",
    ):
        assert forbidden not in serialized


# --------------------------------------------------------------------------
# summarize: strict counting, confusion matrix, abnormal-vs-normal, OOC
# --------------------------------------------------------------------------
def _res(ev: ModuleType, image: str, true_code: str, **kw: Any) -> Any:
    fields: dict[str, Any] = {
        "image": image,
        "true_code": true_code,
        "proxy": true_code == "ptosis",
        "source_class": "Eyelid" if true_code == "ptosis" else true_code.title(),
        "prediction": true_code if true_code != "out_of_catalogue" else "conjunctivitis",
        "outcome": true_code if true_code != "out_of_catalogue" else "conjunctivitis",
        "image_type": "external_eye",
        "gradable": True,
        "top_probability": 0.7,
        "quality_ok": True,
        "called_claude": True,
        "latency_ms": 100.0,
        "input_tokens": 1000,
        "output_tokens": 200,
        "error": None,
    }
    fields.update(kw)
    return ev.ImageResult(**fields)


@pytest.fixture
def mixed_results(ev: ModuleType) -> list[Any]:
    return [
        # normal (4 total: 2 correct, 1 fp->pterygium, 1 gate)
        _res(ev, "n1.jpg", "normal", prediction="normal", outcome="normal", latency_ms=100.0),
        _res(ev, "n2.jpg", "normal", prediction="normal", outcome="normal", latency_ms=200.0),
        _res(ev, "n3.jpg", "normal", prediction="pterygium", outcome="pterygium", latency_ms=300.0),
        _res(
            ev,
            "n4.jpg",
            "normal",
            prediction="UNGRADABLE",
            outcome="GATE",
            quality_ok=False,
            called_claude=False,
            image_type=None,
            gradable=None,
            top_probability=None,
            latency_ms=None,
            input_tokens=0,
            output_tokens=0,
        ),
        # cataract (4 total: 1 correct, 1->normal, 1 model UNGRADABLE, 1 ERROR)
        _res(ev, "c1.jpg", "cataract", prediction="cataract", outcome="cataract", latency_ms=400.0),
        _res(ev, "c2.jpg", "cataract", prediction="normal", outcome="normal", latency_ms=500.0),
        _res(
            ev,
            "c3.jpg",
            "cataract",
            prediction="UNGRADABLE",
            outcome="UNGRADABLE",
            gradable=False,
            top_probability=0.0,
            latency_ms=600.0,
        ),
        _res(
            ev,
            "c4.jpg",
            "cataract",
            prediction=None,
            outcome="ERROR",
            image_type=None,
            gradable=None,
            top_probability=None,
            latency_ms=None,
            input_tokens=0,
            output_tokens=0,
            error="TimeoutError",
        ),
        # conjunctivitis (2 total: 1 correct, 1->cataract)
        _res(
            ev,
            "j1.jpg",
            "conjunctivitis",
            prediction="conjunctivitis",
            outcome="conjunctivitis",
            latency_ms=150.0,
        ),
        _res(
            ev,
            "j2.jpg",
            "conjunctivitis",
            prediction="cataract",
            outcome="cataract",
            latency_ms=250.0,
        ),
        # ptosis proxy (2 total: 1 correct, 1->hordeolum)
        _res(ev, "p1.jpg", "ptosis", prediction="ptosis", outcome="ptosis", latency_ms=350.0),
        _res(
            ev, "p2.jpg", "ptosis", prediction="hordeolum", outcome="hordeolum", latency_ms=450.0
        ),
        # out_of_catalogue (3 total: MUST NOT pollute catalogue precision/recall or abnormal-vs-normal)
        _res(
            ev,
            "u1.jpg",
            "out_of_catalogue",
            source_class="Uveitis",
            prediction="conjunctivitis",
            outcome="conjunctivitis",
            latency_ms=100.0,
        ),
        _res(
            ev,
            "u2.jpg",
            "out_of_catalogue",
            source_class="Uveitis",
            prediction="normal",
            outcome="normal",
            latency_ms=100.0,
        ),
        _res(
            ev,
            "u3.jpg",
            "out_of_catalogue",
            source_class="Uveitis",
            prediction="UNGRADABLE",
            outcome="GATE",
            quality_ok=False,
            called_claude=False,
            image_type=None,
            gradable=None,
            top_probability=None,
            latency_ms=None,
            input_tokens=0,
            output_tokens=0,
        ),
    ]


def test_summarize_strict_per_class_metrics_and_ooc_isolation(
    ev: ModuleType, mixed_results: list[Any]
) -> None:
    s = ev.summarize(mixed_results, 2.0, 10.0)
    assert s["n_images"] == 15
    assert s["n_in_catalogue"] == 12
    assert s["n_out_of_catalogue"] == 3
    assert s["n_errors"] == 1
    assert s["errors"] == {"TimeoutError": 1}

    # Ungradable breakdown: 2 GATE (n4, u3) + 1 model UNGRADABLE (c3) = 3 total
    assert s["gate_stopped"] == 2
    assert s["ungradable_model"] == 1
    assert s["ungradable_total"] == 3
    assert s["ungradable_rate"] == pytest.approx(3 / 15)

    pc = s["per_class"]
    # normal: 2/4 strict recall; predicted normal in-catalogue = 3 (n1, n2, c2) -> u2 excluded!
    assert pc["normal"]["n"] == 4 and pc["normal"]["tp"] == 2
    assert pc["normal"]["recall"] == pytest.approx(2 / 4)
    assert pc["normal"]["recall_ci"] == pytest.approx(list(ev.wilson_ci(2, 4)))
    assert pc["normal"]["precision"] == pytest.approx(2 / 3)

    # cataract: 1/4 strict recall (c3 UNGRADABLE and c4 ERROR count as failures!)
    assert pc["cataract"]["n"] == 4 and pc["cataract"]["tp"] == 1
    assert pc["cataract"]["recall"] == pytest.approx(1 / 4)
    assert pc["cataract"]["precision"] == pytest.approx(1 / 2)  # c1, j2

    # conjunctivitis: u1 (out_of_catalogue -> conjunctivitis) must NOT lower precision!
    assert pc["conjunctivitis"]["n"] == 2 and pc["conjunctivitis"]["tp"] == 1
    assert pc["conjunctivitis"]["recall"] == pytest.approx(1 / 2)
    assert pc["conjunctivitis"]["precision"] == pytest.approx(1 / 1)

    # ptosis is flagged as proxy
    assert pc["ptosis"]["proxy"] is True
    assert "proxy" in pc["ptosis"]["label"].lower()
    assert pc["ptosis"]["recall"] == pytest.approx(1 / 2)
    assert pc["ptosis"]["precision"] == pytest.approx(1 / 1)


def test_summarize_confusion_matrix_and_abnormal_vs_normal(
    ev: ModuleType, mixed_results: list[Any]
) -> None:
    s = ev.summarize(mixed_results, 2.0, 10.0)
    cm = s["confusion_matrix"]
    assert cm["rows"] == ["normal", "cataract", "conjunctivitis", "ptosis", "out_of_catalogue"]
    assert cm["columns"][-3:] == ["UNGRADABLE", "ERROR", "GATE"]
    assert "pterygium" in cm["columns"]
    assert "hordeolum" in cm["columns"]
    assert cm["counts"]["normal"]["normal"] == 2
    assert cm["counts"]["normal"]["pterygium"] == 1
    assert cm["counts"]["normal"]["GATE"] == 1
    assert cm["counts"]["cataract"]["UNGRADABLE"] == 1
    assert cm["counts"]["cataract"]["ERROR"] == 1
    assert cm["counts"]["ptosis"]["hordeolum"] == 1
    assert cm["counts"]["out_of_catalogue"]["conjunctivitis"] == 1
    assert cm["counts"]["out_of_catalogue"]["GATE"] == 1

    # Abnormal vs normal (in-catalogue only: 8 abnormal, 4 normal)
    # Abnormal predicted abnormal: c1(cataract), j1(conjunctivitis), j2(cataract), p1(ptosis), p2(hordeolum) = 5
    # Abnormal predicted normal: c2 = 1; UNGRADABLE: c3 = 1; ERROR: c4 = 1
    avn = s["abnormal_vs_normal"]
    assert avn["n_abnormal"] == 8 and avn["n_normal"] == 4
    assert avn["tp"] == 5 and avn["fn_normal"] == 1
    assert avn["abnormal_ungradable"] == 1 and avn["abnormal_error"] == 1
    assert avn["tn"] == 2 and avn["fp"] == 1 and avn["normal_gate"] == 1
    assert avn["sensitivity_strict"] == pytest.approx(5 / 8)
    assert avn["specificity_strict"] == pytest.approx(2 / 4)

    # Out of catalogue reported separately
    ooc = s["out_of_catalogue"]
    assert ooc["n"] == 3
    assert ooc["outcomes"] == {"conjunctivitis": 1, "normal": 1, "GATE": 1}

    # Cost, tokens, latency: 13 Claude calls (12 answered + 1 TimeoutError)
    assert s["claude_calls"] == 13
    assert s["claude_answered"] == 12
    assert s["mean_input_tokens"] == pytest.approx(1000.0)
    assert s["mean_output_tokens"] == pytest.approx(200.0)
    expected_cost = 12 * (1000 * 2.0 / 1e6 + 200 * 10.0 / 1e6)
    assert s["cost_total_usd"] == pytest.approx(expected_cost)
    assert s["cost_per_call_usd"] == pytest.approx(expected_cost / 12)
    assert s["mean_latency_ms"] is not None
    json.dumps(s)


# --------------------------------------------------------------------------
# write_report: naming, proxy labeling everywhere, required limitations
# --------------------------------------------------------------------------
def test_write_report_names_proxy_everywhere_and_states_limitations(
    ev: ModuleType, mixed_results: list[Any], tmp_path: Path
) -> None:
    meta = {
        "model": "claude-sonnet-5-5",
        "prompt_version": "external-eye-prompt-v1",
        "model_version": "claude-sonnet-5-5/external-eye-prompt-v1",
        "labels": "labels.csv",
    }
    today = datetime.date(2026, 12, 8)
    summary = ev.summarize(mixed_results, 2.0, 10.0)
    j1, m1 = ev.write_report(summary, meta, mixed_results, tmp_path, today)
    assert j1.name == "2026-12-08-claude-sonnet-5-5-external-eye.json"
    assert m1.name == "2026-12-08-claude-sonnet-5-5-external-eye.md"

    # Never overwrites
    j2, m2 = ev.write_report(summary, meta, mixed_results, tmp_path, today)
    assert j2.name == "2026-12-08-claude-sonnet-5-5-external-eye-2.json"
    assert m2.name == "2026-12-08-claude-sonnet-5-5-external-eye-2.md"

    md = m1.read_text(encoding="utf-8")
    # Every single occurrence of "ptosis" in Markdown must be accompanied by "proxy".
    matches = list(re.finditer(r"ptosis", md, flags=re.IGNORECASE))
    assert matches, "expected ptosis to appear in report"
    for match in matches:
        window = md[match.start() : match.end() + 12].lower()
        assert "proxy" in window, f"ptosis without proxy near: {md[match.start()-20:match.end()+30]!r}"

    lower = md.lower()
    assert "web search" in lower
    assert "phone" in lower
    assert "one professor" in lower
    assert "one run" in lower or "single run" in lower
    assert "smoke test" in lower
    assert "clinical accuracy" in lower
    assert "patient" in lower
    assert "external-eye-prompt-v1" in md


# --------------------------------------------------------------------------
# main: cost cap, --yes, --limit, estimate before first call, unset key
# --------------------------------------------------------------------------
def test_main_refuses_above_max_cost_without_yes_and_runs_with_yes(
    ev: ModuleType, tmp_path: Path, refer_jpeg_bytes: bytes, capsys: pytest.CaptureFixture[str]
) -> None:
    csv_path = _write_labels_csv(
        tmp_path,
        [
            ("a.jpg", refer_jpeg_bytes, "cataract", False, "Cataract"),
            ("b.jpg", refer_jpeg_bytes, "normal", False, "Normal"),
        ],
    )
    out = tmp_path / "out"
    fake = FakeAnthropic.returning(make_external_eye_assessment("normal"))

    assert ev.main(["--labels", str(csv_path), "--out", str(out), "--max-cost", "0.0001"], client=fake) == 3
    assert fake.calls == []
    assert not list(out.glob("*.json")) if out.exists() else True
    printed = capsys.readouterr().out.lower()
    assert "estimate" in printed and "--yes" in printed

    assert (
        ev.main(
            ["--labels", str(csv_path), "--out", str(out), "--max-cost", "0.0001", "--yes"],
            client=fake,
        )
        == 0
    )
    assert len(fake.calls) == 2


def test_main_prints_settings_and_estimate_before_first_call(
    ev: ModuleType, tmp_path: Path, refer_jpeg_bytes: bytes, capsys: pytest.CaptureFixture[str]
) -> None:
    csv_path = _write_labels_csv(
        tmp_path, [("a.jpg", refer_jpeg_bytes, "normal", False, "Normal")]
    )
    fake = FakeAnthropic.returning(make_external_eye_assessment("normal"))
    seen: list[str] = []
    original = fake.create_message

    async def spying(body: dict[str, Any], *, timeout: float) -> dict[str, Any]:
        seen.append(capsys.readouterr().out)
        return await original(body, timeout=timeout)

    fake.create_message = spying  # type: ignore[method-assign]
    assert ev.main(["--labels", str(csv_path), "--out", str(tmp_path / "out")], client=fake) == 0
    assert seen
    out_before = seen[0].lower()
    assert "estimate" in out_before
    assert "external-eye-prompt-v1" in out_before


def test_main_limit_and_no_leftover_partial_file(
    ev: ModuleType, tmp_path: Path, refer_jpeg_bytes: bytes
) -> None:
    csv_path = _write_labels_csv(
        tmp_path,
        [(f"i{n}.jpg", refer_jpeg_bytes, "cataract", False, "Cataract") for n in range(4)],
    )
    out = tmp_path / "out"
    fake = FakeAnthropic.returning(make_external_eye_assessment("cataract"))
    assert ev.main(["--labels", str(csv_path), "--out", str(out), "--limit", "2"], client=fake) == 0
    assert len(fake.calls) == 2
    assert list(out.glob("*.partial.jsonl")) == []
    payload = json.loads(next(out.glob("*.json")).read_text(encoding="utf-8"))
    assert payload["summary"]["n_images"] == 2
    assert payload["meta"]["prompt_version"] == "external-eye-prompt-v1"


def test_main_missing_api_key_without_injected_client_returns_2(
    ev: ModuleType, tmp_path: Path, refer_jpeg_bytes: bytes, capsys: pytest.CaptureFixture[str]
) -> None:
    csv_path = _write_labels_csv(
        tmp_path, [("a.jpg", refer_jpeg_bytes, "normal", False, "Normal")]
    )
    rc = ev.main(["--labels", str(csv_path), "--out", str(tmp_path / "out")])
    assert rc == 2
    assert "ANTHROPIC_API_KEY" in capsys.readouterr().out


def test_main_injected_client_not_closed_and_missing_file_returns_2(
    ev: ModuleType, tmp_path: Path, refer_jpeg_bytes: bytes
) -> None:
    missing_csv = _write_labels_csv(
        tmp_path, [("gone.jpg", None, "normal", False, "Normal")]
    )
    fake = SequenceFakeAnthropic([message_response(make_external_eye_assessment("normal"))])
    assert ev.main(["--labels", str(missing_csv), "--out", str(tmp_path / "out")], client=fake) == 2
    assert fake.calls == []

    ok_csv = _write_labels_csv(
        tmp_path, [("ok.jpg", refer_jpeg_bytes, "normal", False, "Normal")]
    )
    assert ev.main(["--labels", str(ok_csv), "--out", str(tmp_path / "out")], client=fake) == 0
    assert fake.closed == 0


def test_summarize_empty_has_none_for_zero_denominators(ev: ModuleType) -> None:
    s = ev.summarize([], 2.0, 10.0)
    assert s["n_images"] == 0
    assert s["claude_calls"] == 0
    assert s["cost_total_usd"] == 0.0
    assert s["ungradable_rate"] is None
    assert s["cost_per_call_usd"] is None
    assert s["mean_latency_ms"] is None
    assert s["mean_input_tokens"] is None
    assert s["mean_output_tokens"] is None
    for code in ("normal", "cataract", "conjunctivitis", "ptosis"):
        assert s["per_class"][code]["recall"] is None
        assert s["per_class"][code]["precision"] is None
    json.dumps(s)


def test_main_report_failure_keeps_partial_file(
    ev: ModuleType,
    tmp_path: Path,
    refer_jpeg_bytes: bytes,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    csv_path = _write_labels_csv(
        tmp_path, [("a.jpg", refer_jpeg_bytes, "normal", False, "Normal")]
    )
    out = tmp_path / "out"
    fake = FakeAnthropic.returning(make_external_eye_assessment("normal"))

    def boom(*args: Any, **kwargs: Any) -> Any:
        raise RuntimeError("disk full")

    monkeypatch.setattr(ev, "write_report", boom)
    with pytest.raises(RuntimeError, match="disk full"):
        ev.main(["--labels", str(csv_path), "--out", str(out)], client=fake)
    partials = list(out.glob("*.partial.jsonl"))
    assert len(partials) == 1
    lines = [json.loads(line) for line in partials[0].read_text(encoding="utf-8").splitlines() if line]
    assert [line["image"] for line in lines] == ["a.jpg"]
