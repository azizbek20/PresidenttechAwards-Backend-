"""Dedup replay never crosses users.

Without a patient_id the dedup lookup matches on the photo bytes alone, so two
people uploading the same photo would share one result. A replay is only
given to the result's owner: the cookie user whose ``sub`` recorded it, or,
for a result with no mini-app owner, an X-API-Key request.
"""

from __future__ import annotations

from collections.abc import Iterator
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
    "BRB_DAILY_LIMIT": "100",
    "DEDUP_WINDOW_MIN": "10",
}
KEY = {"X-API-Key": APP_KEY}


@pytest.fixture
def app_client(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Iterator[Any]:
    yield from build_client(monkeypatch, tmp_path, api_key=APP_KEY, **ENV)


def as_user(sub: str) -> dict[str, str]:
    from app.brb.session import sign_session

    return {"Cookie": f"eye_session={sign_session(sub, SECRET, ttl_s=3600)}"}


def exam_id(client: Any, raw: bytes, headers: dict[str, str]) -> str:
    resp = client.post("/api/v1/predict", files=upload(raw), headers=headers)
    assert resp.status_code == 200, resp.text
    return str(resp.json()["exam_id"])


def analysis_id(client: Any, raw: bytes, headers: dict[str, str]) -> str:
    resp = client.post(
        "/api/v1/analyze", files=upload(raw), data={"analysis_type": "nail"}, headers=headers
    )
    assert resp.status_code == 200, resp.text
    return str(resp.json()["analysis_id"])


def history_ids(client: Any, sub: str) -> list[str]:
    items = client.get("/api/brb/history", headers=as_user(sub)).json()["items"]
    return [(i["predict"] or {}).get("exam_id") or i["analysis"]["analysis_id"] for i in items]


# --------------------------------------------------------------------------
# the owner still gets the replay
# --------------------------------------------------------------------------
def test_the_same_user_sending_the_same_photo_gets_the_replay(
    app_client: Any, refer_jpeg_bytes: bytes
) -> None:
    first = exam_id(app_client, refer_jpeg_bytes, as_user(SUB))
    assert exam_id(app_client, refer_jpeg_bytes, as_user(SUB)) == first


def test_app_key_requests_still_replay_each_other(
    app_client: Any, refer_jpeg_bytes: bytes
) -> None:
    first = exam_id(app_client, refer_jpeg_bytes, KEY)
    assert exam_id(app_client, refer_jpeg_bytes, KEY) == first


# --------------------------------------------------------------------------
# nobody else does
# --------------------------------------------------------------------------
def test_another_user_with_the_same_photo_gets_their_own_exam(
    app_client: Any, refer_jpeg_bytes: bytes
) -> None:
    mine = exam_id(app_client, refer_jpeg_bytes, as_user(SUB))
    theirs = exam_id(app_client, refer_jpeg_bytes, as_user(OTHER))
    assert theirs != mine
    assert history_ids(app_client, SUB) == [mine]
    assert history_ids(app_client, OTHER) == [theirs]


def test_another_user_with_the_same_photo_gets_their_own_analysis(
    app_client: Any, refer_jpeg_bytes: bytes
) -> None:
    mine = analysis_id(app_client, refer_jpeg_bytes, as_user(SUB))
    theirs = analysis_id(app_client, refer_jpeg_bytes, as_user(OTHER))
    assert theirs != mine
    assert history_ids(app_client, OTHER) == [theirs]


def test_a_mini_app_user_does_not_get_an_app_key_result(
    app_client: Any, refer_jpeg_bytes: bytes
) -> None:
    android = exam_id(app_client, refer_jpeg_bytes, KEY)
    mine = exam_id(app_client, refer_jpeg_bytes, as_user(SUB))
    assert mine != android
    assert history_ids(app_client, SUB) == [mine]


def test_an_app_key_request_does_not_get_a_mini_app_users_result(
    app_client: Any, refer_jpeg_bytes: bytes
) -> None:
    mine = exam_id(app_client, refer_jpeg_bytes, as_user(SUB))
    assert exam_id(app_client, refer_jpeg_bytes, KEY) != mine


def test_an_app_key_analyze_does_not_get_a_mini_app_users_result(
    app_client: Any, refer_jpeg_bytes: bytes
) -> None:
    mine = analysis_id(app_client, refer_jpeg_bytes, as_user(SUB))
    assert analysis_id(app_client, refer_jpeg_bytes, KEY) != mine
