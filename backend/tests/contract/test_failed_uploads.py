"""A request that fails after its photo is saved keeps the photo and records why.

Production, 2026-12-09: two photos stayed in Blob with nothing pointing to them, and
the reason was only in Vercel's logs, which the Hobby plan keeps for one hour.
"""

from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any

import pytest

from tests.contract.test_analyze_non_eye_photo import _analyze, _answer
from tests.contract.test_claude_wiring import ClaudeApp, claude_app  # noqa: F401
from tests.contract.conftest import upload
from tests.fakes import FakeAnthropic, make_assessment


def _failed_rows() -> list[Any]:
    import app.db.base as db_base
    from app.db.models import FailedUpload

    with db_base.get_session() as session:
        rows = list(session.query(FailedUpload).all())
        session.expunge_all()
    return rows


def _photos() -> list[Path]:
    from app.config import get_settings

    return sorted(get_settings().images_dir.iterdir())


def _text_of(row: Any) -> str:
    return " ".join(str(value) for key, value in vars(row).items() if not key.startswith("_"))


def _invalid_eye_answer() -> dict[str, Any]:
    """A gradable external-eye answer with one code missing: its findings would be used."""
    answer = _answer(image_type="external_eye", gradable=True, top=0.6, rest=0.02)
    answer["findings"] = answer["findings"][:-1]
    return answer


def test_a_failed_analysis_keeps_its_photo_and_records_why(
    claude_app: ClaudeApp,
    refer_jpeg_bytes: bytes,
) -> None:
    response, fake = _analyze(claude_app, refer_jpeg_bytes, _invalid_eye_answer())

    assert response.status_code == 500, response.text
    assert response.json()["error"] == "inference_error"
    assert len(fake.calls) == 1
    assert claude_app.client.get("/api/v1/analyses").json() == []
    [row] = _failed_rows()
    assert row.route == "analyze"
    assert row.analysis_type == "external_eye"
    assert row.error == "inference_error"
    assert row.error_type == "ClaudeExternalEyeOutputError"
    assert row.where.startswith("app/analysis/claude_analyzer.py:")
    assert row.content_sha256 == hashlib.sha256(refer_jpeg_bytes).hexdigest()
    assert row.created_at is not None
    [photo] = _photos()
    assert photo.stem == row.id
    assert row.image_path == f"/static/images/{photo.name}"
    assert photo.read_bytes() == refer_jpeg_bytes
    # Like the log lines, the record keeps the error's type and place, never its text.
    assert "exactly once" not in _text_of(row)
    assert response.json()["detail"] not in _text_of(row)


def test_a_failed_screening_keeps_its_photo_and_records_why(
    claude_app: ClaudeApp,
    refer_jpeg_bytes: bytes,
) -> None:
    from app.inference.claude_http import ClaudeAPIError

    claude_app.use(
        FakeAnthropic.failing(ClaudeAPIError(529, "overloaded_error", "Overloaded", "req_fake"))
    )

    response = claude_app.post(refer_jpeg_bytes, eye="right")

    assert response.status_code == 500, response.text
    assert response.json()["error"] == "inference_error"
    assert claude_app.client.get("/api/v1/exams").json() == []
    [row] = _failed_rows()
    assert row.route == "predict"
    assert row.analysis_type is None
    assert row.error == "inference_error"
    assert row.error_type == "ClaudeAPIError"
    assert row.where.startswith("app/inference/claude_engine.py:")
    assert row.content_sha256 == hashlib.sha256(refer_jpeg_bytes).hexdigest()
    [photo] = _photos()
    assert photo.stem == row.id
    assert row.image_path == f"/static/images/{photo.name}"
    assert "Overloaded" not in _text_of(row) and "req_fake" not in _text_of(row)


def test_a_successful_or_ungradable_request_writes_no_failure_record(
    claude_app: ClaudeApp,
    refer_jpeg_bytes: bytes,
    norefer_jpeg_bytes: bytes,
    blurry_jpeg_bytes: bytes,
) -> None:
    screening = claude_app.post(norefer_jpeg_bytes, eye="left")
    not_an_eye, _ = _analyze(
        claude_app, refer_jpeg_bytes, _answer(image_type="other", gradable=False, top=0.0, rest=0.0)
    )
    blurred, _ = _analyze(claude_app, blurry_jpeg_bytes, _invalid_eye_answer())

    assert screening.status_code == 200, screening.text
    assert not_an_eye.status_code == 200, not_an_eye.text
    assert blurred.status_code == 200, blurred.text  # the quality gate stops it before Claude
    assert _failed_rows() == []
    assert len(_photos()) == 3  # each photo belongs to its stored result


def test_a_persistence_error_writes_no_failure_record_and_keeps_the_photo(
    claude_app: ClaudeApp,
    refer_jpeg_bytes: bytes,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # The write may have committed before it failed, so a row may point at the photo:
    # this path neither records nor touches it.
    def broken_persist(**_: Any) -> Any:
        raise RuntimeError("database went away")

    monkeypatch.setattr("app.api.analyze._persist", broken_persist)

    response, _ = _analyze(
        claude_app, refer_jpeg_bytes, _answer(image_type="other", gradable=False, top=0.0, rest=0.0)
    )

    assert response.status_code == 500, response.text
    assert response.json()["error"] == "persistence_error"
    assert _failed_rows() == []
    assert len(_photos()) == 1


def test_a_failure_record_that_cannot_be_written_leaves_the_500_unchanged(
    claude_app: ClaudeApp,
    refer_jpeg_bytes: bytes,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def broken_record(*_: Any, **__: Any) -> Any:
        raise RuntimeError("cannot write the record")

    monkeypatch.setattr("app.db.crud.create_failed_upload", broken_record)

    response, _ = _analyze(claude_app, refer_jpeg_bytes, _invalid_eye_answer())

    assert response.status_code == 500, response.text
    assert response.json()["error"] == "inference_error"
    assert _failed_rows() == []


def test_a_failure_after_the_verdict_step_is_recorded_too(
    claude_app: ClaudeApp,
    refer_jpeg_bytes: bytes,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # The verdict, the model version and the claude_call log line run after
    # inference and before the result is written: a failure there is the same case.
    from fastapi.testclient import TestClient

    def broken_verdict(*_: Any, **__: Any) -> Any:
        raise RuntimeError("verdict went wrong")

    claude_app.use(FakeAnthropic.returning(make_assessment()))
    monkeypatch.setattr("app.api.predict.decide_from_assessment", broken_verdict)
    quiet = TestClient(claude_app.client.app, raise_server_exceptions=False)

    response = quiet.post("/api/v1/predict", files=upload(refer_jpeg_bytes), data={"eye": "right"})

    assert response.status_code == 500, response.text
    assert response.json()["error"] == "inference_error"
    assert claude_app.client.get("/api/v1/exams").json() == []
    [row] = _failed_rows()
    assert row.route == "predict"
    assert row.error == "inference_error"
    assert row.error_type == "RuntimeError"
    assert row.where.startswith("app/api/predict.py:")
    [photo] = _photos()
    assert photo.stem == row.id
    assert "went wrong" not in _text_of(row)


@pytest.mark.parametrize("route", ["predict", "analyze"])
def test_a_crash_after_the_photo_is_saved_is_recorded_without_its_text(
    claude_app: ClaudeApp,
    refer_jpeg_bytes: bytes,
    monkeypatch: pytest.MonkeyPatch,
    route: str,
) -> None:
    # A plain exception, not an ApiError: the phone gets the catch-all 500.
    from fastapi.testclient import TestClient

    def broken_gate(*_: Any, **__: Any) -> Any:
        raise ZeroDivisionError("boom-secret-text")

    monkeypatch.setattr("app.inference.quality.assess", broken_gate)
    quiet = TestClient(claude_app.client.app, raise_server_exceptions=False)
    form = {"eye": "right"} if route == "predict" else {"analysis_type": "external_eye"}

    response = quiet.post(f"/api/v1/{route}", files=upload(refer_jpeg_bytes), data=form)

    assert response.status_code == 500, response.text
    assert response.json()["error"] == "inference_error"
    [row] = _failed_rows()
    assert row.route == route
    assert row.error == "inference_error"
    assert row.error_type == "ZeroDivisionError"
    assert "boom-secret-text" not in _text_of(row)


def test_a_screening_persistence_error_writes_no_failure_record_and_keeps_the_photo(
    claude_app: ClaudeApp,
    refer_jpeg_bytes: bytes,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def broken_persist(**_: Any) -> Any:
        raise RuntimeError("database went away")

    claude_app.use(FakeAnthropic.returning(make_assessment()))
    monkeypatch.setattr("app.api.predict._persist", broken_persist)

    response = claude_app.post(refer_jpeg_bytes, eye="right")

    assert response.status_code == 500, response.text
    assert response.json()["error"] == "persistence_error"
    assert _failed_rows() == []
    assert len(_photos()) == 1


@pytest.mark.parametrize("route", ["predict", "analyze"])
def test_a_failure_before_the_photo_is_saved_writes_no_record(
    claude_app: ClaudeApp,
    refer_jpeg_bytes: bytes,
    monkeypatch: pytest.MonkeyPatch,
    route: str,
) -> None:
    def full_disk(*_: Any, **__: Any) -> Any:
        raise OSError("disk full")

    monkeypatch.setattr("app.storage.save_original", full_disk)
    form = {"eye": "right"} if route == "predict" else {"analysis_type": "external_eye"}

    response = claude_app.client.post(f"/api/v1/{route}", files=upload(refer_jpeg_bytes), data=form)

    assert response.status_code == 500, response.text
    assert _failed_rows() == []


def test_a_stalled_failure_record_does_not_hold_the_500(
    claude_app: ClaudeApp,
    refer_jpeg_bytes: bytes,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # The phone gives up at 30 s: a stalled database must not eat into that.
    import threading
    import time

    release = threading.Event()

    def stalled_record(*_: Any, **__: Any) -> Any:
        release.wait(10)
        raise RuntimeError("database stalled")

    monkeypatch.setattr("app.db.crud.create_failed_upload", stalled_record)
    started = time.monotonic()
    try:
        response, _ = _analyze(claude_app, refer_jpeg_bytes, _invalid_eye_answer())
    finally:
        release.set()
    elapsed = time.monotonic() - started

    assert response.status_code == 500, response.text
    assert response.json()["error"] == "inference_error"
    assert elapsed < 5
