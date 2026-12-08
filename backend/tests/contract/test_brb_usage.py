"""Mini-app usage: each /predict and /analyze made with the session cookie is
recorded against the user's ``sub`` (table ``brb_uses``) and counted against
BRB_DAILY_LIMIT over the last 24 hours. Requests made with X-API-Key (the
Android app) are neither recorded nor limited.
"""

from __future__ import annotations

from collections.abc import Iterator
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import pytest

from tests.contract._appkit import build_client
from tests.contract.conftest import upload

SECRET = "session-secret-for-tests-only-0123456789"
APP_KEY = "app-key-the-webview-does-not-have"
SUB = "au_7f3c1b9e2d4a"
OTHER = "au_someone_else"
ENV = {
    "BRB_CLIENT_ID": "eye-test-client",
    "BRB_CLIENT_SECRET": "not-a-real-secret",
    "EYE_SESSION_SECRET": SECRET,
    "BRB_DAILY_LIMIT": "2",
    "DEDUP_WINDOW_MIN": "0",
}


@pytest.fixture
def app_client(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Iterator[Any]:
    yield from build_client(monkeypatch, tmp_path, api_key=APP_KEY, **ENV)


def as_user(sub: str = SUB) -> dict[str, str]:
    from app.brb.session import sign_session

    return {"Cookie": f"eye_session={sign_session(sub, SECRET, ttl_s=3600)}"}


def predict(client: Any, raw: bytes, headers: dict[str, str]) -> Any:
    return client.post("/api/v1/predict", files=upload(raw), headers=headers)


def analyze(client: Any, raw: bytes, headers: dict[str, str]) -> Any:
    return client.post(
        "/api/v1/analyze", files=upload(raw), data={"analysis_type": "nail"}, headers=headers
    )


def uses() -> list[Any]:
    from app.db.base import get_session_factory
    from app.db.models import BrbUse

    with get_session_factory()() as db:
        return db.query(BrbUse).order_by(BrbUse.created_at).all()


# --------------------------------------------------------------------------
# recording
# --------------------------------------------------------------------------
def test_a_cookie_predict_is_recorded_with_its_exam_id(
    app_client: Any, refer_jpeg_bytes: bytes
) -> None:
    resp = predict(app_client, refer_jpeg_bytes, as_user())
    assert resp.status_code == 200, resp.text
    [use] = uses()
    assert (use.sub, use.kind, use.ref_id) == (SUB, "predict", resp.json()["exam_id"])


def test_a_cookie_analyze_is_recorded_with_its_analysis_id(
    app_client: Any, refer_jpeg_bytes: bytes
) -> None:
    resp = analyze(app_client, refer_jpeg_bytes, as_user())
    assert resp.status_code == 200, resp.text
    [use] = uses()
    assert (use.sub, use.kind, use.ref_id) == (SUB, "analyze", resp.json()["analysis_id"])


def test_app_key_requests_are_not_recorded_or_limited(
    app_client: Any, refer_jpeg_bytes: bytes
) -> None:
    key = {"X-API-Key": APP_KEY}
    for _ in range(3):  # above BRB_DAILY_LIMIT=2
        assert predict(app_client, refer_jpeg_bytes, key).status_code == 200
    assert uses() == []


def test_a_failed_request_is_not_recorded(app_client: Any) -> None:
    resp = predict(app_client, b"not an image", as_user())
    assert resp.status_code == 400
    assert uses() == []


# --------------------------------------------------------------------------
# the daily limit
# --------------------------------------------------------------------------
def test_the_limit_counts_predict_and_analyze_together(
    app_client: Any, refer_jpeg_bytes: bytes, norefer_jpeg_bytes: bytes
) -> None:
    assert predict(app_client, refer_jpeg_bytes, as_user()).status_code == 200
    assert analyze(app_client, norefer_jpeg_bytes, as_user()).status_code == 200

    for resp in (
        predict(app_client, refer_jpeg_bytes, as_user()),
        analyze(app_client, refer_jpeg_bytes, as_user()),
    ):
        assert resp.status_code == 429
        body = resp.json()
        assert body["error"] == "daily_limit_reached"
        assert isinstance(body["detail"], str) and body["detail"]
    assert len(uses()) == 2  # the refused requests did no work


def test_the_limit_is_per_user(app_client: Any, refer_jpeg_bytes: bytes) -> None:
    for _ in range(2):
        assert predict(app_client, refer_jpeg_bytes, as_user()).status_code == 200
    assert predict(app_client, refer_jpeg_bytes, as_user()).status_code == 429
    assert predict(app_client, refer_jpeg_bytes, as_user(OTHER)).status_code == 200


def test_uses_older_than_24_hours_do_not_count(
    app_client: Any, refer_jpeg_bytes: bytes
) -> None:
    from app.db.base import get_session_factory
    from app.db.models import BrbUse

    old = datetime.now(timezone.utc) - timedelta(hours=24, minutes=1)
    with get_session_factory()() as db:
        for i in range(5):
            db.add(BrbUse(sub=SUB, kind="predict", ref_id=f"old-{i}", created_at=old))
        db.commit()

    assert predict(app_client, refer_jpeg_bytes, as_user()).status_code == 200


def test_the_same_result_is_recorded_once(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, refer_jpeg_bytes: bytes
) -> None:
    """A dedup replay returns the same exam: it must not be recorded twice."""
    env = {**ENV, "DEDUP_WINDOW_MIN": "10", "BRB_DAILY_LIMIT": "5"}
    for client in build_client(monkeypatch, tmp_path, api_key=APP_KEY, **env):
        ids = set()
        for _ in range(2):
            resp = client.post(
                "/api/v1/predict",
                files=upload(refer_jpeg_bytes),
                data={"patient_id": "PT-1", "eye": "left"},
                headers=as_user(),
            )
            assert resp.status_code == 200, resp.text
            ids.add(resp.json()["exam_id"])
        assert len(uses()) == len(ids)
