"""GET /api/brb/history: the mini-app user's own results, newest first.

Only the session cookie opens it (X-API-Key has no user), and a user sees
only the results recorded against their own ``sub`` in ``brb_uses``.
"""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest

from tests.contract._appkit import build_client
from tests.contract.conftest import upload

URL = "/api/brb/history"
SECRET = "session-secret-for-tests-only-0123456789"
APP_KEY = "app-key-the-webview-does-not-have"
SUB = "au_7f3c1b9e2d4a"
OTHER = "au_someone_else"
ENV = {
    "BRB_CLIENT_ID": "eye-test-client",
    "BRB_CLIENT_SECRET": "not-a-real-secret",
    "EYE_SESSION_SECRET": SECRET,
    "BRB_DAILY_LIMIT": "100",
    "DEDUP_WINDOW_MIN": "0",
}


@pytest.fixture
def app_client(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Iterator[Any]:
    yield from build_client(monkeypatch, tmp_path, api_key=APP_KEY, **ENV)


def as_user(sub: str = SUB) -> dict[str, str]:
    from app.brb.session import sign_session

    return {"Cookie": f"eye_session={sign_session(sub, SECRET, ttl_s=3600)}"}


def predict(client: Any, raw: bytes, sub: str = SUB) -> dict[str, Any]:
    resp = client.post("/api/v1/predict", files=upload(raw), headers=as_user(sub))
    assert resp.status_code == 200, resp.text
    return resp.json()  # type: ignore[no-any-return]


def analyze(client: Any, raw: bytes, sub: str = SUB) -> dict[str, Any]:
    resp = client.post(
        "/api/v1/analyze",
        files=upload(raw),
        data={"analysis_type": "nail"},
        headers=as_user(sub),
    )
    assert resp.status_code == 200, resp.text
    return resp.json()  # type: ignore[no-any-return]


# --------------------------------------------------------------------------
# content
# --------------------------------------------------------------------------
def test_an_empty_history(app_client: Any) -> None:
    resp = app_client.get(URL, headers=as_user())
    assert resp.status_code == 200
    assert resp.json() == {"items": []}


def test_history_lists_both_kinds_newest_first_with_the_full_results(
    app_client: Any, refer_jpeg_bytes: bytes, norefer_jpeg_bytes: bytes
) -> None:
    first = predict(app_client, refer_jpeg_bytes)
    second = analyze(app_client, norefer_jpeg_bytes)

    resp = app_client.get(URL, headers=as_user())
    assert resp.status_code == 200, resp.text
    items = resp.json()["items"]

    assert [i["kind"] for i in items] == ["analyze", "predict"]
    newest, oldest = items
    assert newest["analysis"]["analysis_id"] == second["analysis_id"]
    assert newest["analysis"]["risk_level"] == second["risk_level"]
    assert newest["predict"] is None
    assert oldest["predict"]["exam_id"] == first["exam_id"]
    assert oldest["predict"]["decision"] == first["decision"]
    assert oldest["analysis"] is None
    assert newest["created_at"] >= oldest["created_at"]


def test_a_user_never_sees_another_users_results(
    app_client: Any, refer_jpeg_bytes: bytes
) -> None:
    mine = predict(app_client, refer_jpeg_bytes, SUB)
    predict(app_client, refer_jpeg_bytes, OTHER)

    items = app_client.get(URL, headers=as_user()).json()["items"]
    assert [i["predict"]["exam_id"] for i in items] == [mine["exam_id"]]


def test_results_made_with_the_app_key_are_not_in_anyones_history(
    app_client: Any, refer_jpeg_bytes: bytes
) -> None:
    resp = app_client.post(
        "/api/v1/predict", files=upload(refer_jpeg_bytes), headers={"X-API-Key": APP_KEY}
    )
    assert resp.status_code == 200
    assert app_client.get(URL, headers=as_user()).json() == {"items": []}


# --------------------------------------------------------------------------
# limit
# --------------------------------------------------------------------------
def test_limit_returns_the_newest(app_client: Any, refer_jpeg_bytes: bytes) -> None:
    predict(app_client, refer_jpeg_bytes)
    newest = predict(app_client, refer_jpeg_bytes)
    items = app_client.get(URL, params={"limit": 1}, headers=as_user()).json()["items"]
    assert [i["predict"]["exam_id"] for i in items] == [newest["exam_id"]]


@pytest.mark.parametrize("limit", [0, 101, -1])
def test_an_out_of_range_limit_is_422(app_client: Any, limit: int) -> None:
    resp = app_client.get(URL, params={"limit": limit}, headers=as_user())
    assert resp.status_code == 422
    assert set(resp.json()) == {"error", "detail"}


# --------------------------------------------------------------------------
# access
# --------------------------------------------------------------------------
@pytest.mark.parametrize(
    "headers",
    [
        {},
        {"Cookie": "eye_session=garbage"},
        {"X-API-Key": APP_KEY},  # the app key has no user, so no history
    ],
)
def test_history_needs_a_valid_session_cookie(app_client: Any, headers: dict[str, str]) -> None:
    resp = app_client.get(URL, headers=headers)
    assert resp.status_code == 401
    assert resp.json()["error"] == "unauthorized"


def test_history_is_401_when_the_session_secret_is_unset(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    headers = as_user()
    env = {k: v for k, v in ENV.items() if k != "EYE_SESSION_SECRET"}
    monkeypatch.delenv("EYE_SESSION_SECRET", raising=False)
    for client in build_client(monkeypatch, tmp_path, api_key=APP_KEY, **env):
        assert client.get(URL, headers=headers).status_code == 401
