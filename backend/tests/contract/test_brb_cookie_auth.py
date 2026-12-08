"""The mini-app session cookie opens /predict, /analyze and /analysis/types.

The WebView has no X-API-Key; after /api/brb/login it holds ``eye_session``.
Nothing else under /api/v1 opens with the cookie: with no EYE_ADMIN_API_KEY
the exam and analysis history routes are guarded by the app key alone.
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
BRB_ENV = {
    "BRB_CLIENT_ID": "eye-test-client",
    "BRB_CLIENT_SECRET": "not-a-real-secret",
    "EYE_SESSION_SECRET": SECRET,
}


@pytest.fixture
def app_client(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Iterator[Any]:
    monkeypatch.delenv("EYE_ADMIN_API_KEY", raising=False)
    yield from build_client(monkeypatch, tmp_path, api_key=APP_KEY, **BRB_ENV)


def cookie(value: str | None = None, *, secret: str = SECRET, ttl_s: int = 3600) -> dict[str, str]:
    from app.brb.session import sign_session

    if value is None:
        value = sign_session(SUB, secret, ttl_s=ttl_s)
    return {"Cookie": f"eye_session={value}"}


# --------------------------------------------------------------------------
# the three mini-app routes open with a valid cookie
# --------------------------------------------------------------------------
def test_predict_accepts_the_session_cookie(app_client: Any, refer_jpeg_bytes: bytes) -> None:
    resp = app_client.post("/api/v1/predict", files=upload(refer_jpeg_bytes), headers=cookie())
    assert resp.status_code == 200, resp.text


def test_analyze_accepts_the_session_cookie(app_client: Any, refer_jpeg_bytes: bytes) -> None:
    resp = app_client.post(
        "/api/v1/analyze",
        files=upload(refer_jpeg_bytes),
        data={"analysis_type": "nail"},
        headers=cookie(),
    )
    assert resp.status_code == 200, resp.text


def test_analysis_types_accepts_the_session_cookie(app_client: Any) -> None:
    assert app_client.get("/api/v1/analysis/types", headers=cookie()).status_code == 200


def test_the_app_key_still_works_without_a_cookie(app_client: Any) -> None:
    resp = app_client.get("/api/v1/analysis/types", headers={"X-API-Key": APP_KEY})
    assert resp.status_code == 200


# --------------------------------------------------------------------------
# a bad cookie is no cookie
# --------------------------------------------------------------------------
@pytest.mark.parametrize(
    "headers",
    [
        {},
        {"Cookie": "eye_session="},
        {"Cookie": "eye_session=garbage"},
        {"Cookie": "other_cookie=1"},
    ],
)
def test_missing_or_garbage_cookie_is_401(app_client: Any, headers: dict[str, str]) -> None:
    resp = app_client.get("/api/v1/analysis/types", headers=headers)
    assert resp.status_code == 401
    assert resp.json()["error"] == "unauthorized"


def test_an_expired_cookie_is_401(app_client: Any) -> None:
    from app.brb.session import sign_session

    old = sign_session(SUB, SECRET, ttl_s=60, now=1_000_000)
    assert app_client.get("/api/v1/analysis/types", headers=cookie(old)).status_code == 401


def test_a_cookie_signed_with_another_secret_is_401(app_client: Any) -> None:
    other = cookie(secret="another-secret-another-secret-0000")
    assert app_client.get("/api/v1/analysis/types", headers=other).status_code == 401


def test_a_cookie_is_401_when_the_session_secret_is_unset(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    headers = cookie()  # signed while the module is importable, before the env changes
    env = {k: v for k, v in BRB_ENV.items() if k != "EYE_SESSION_SECRET"}
    monkeypatch.delenv("EYE_SESSION_SECRET", raising=False)
    for client in build_client(monkeypatch, tmp_path, api_key=APP_KEY, **env):
        assert client.get("/api/v1/analysis/types", headers=headers).status_code == 401


# --------------------------------------------------------------------------
# the cookie never opens anything else
# --------------------------------------------------------------------------
@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("GET", "/api/v1/exams"),
        ("GET", "/api/v1/exams/whatever"),
        ("GET", "/api/v1/analyses"),
        ("GET", "/api/v1/analyses/whatever"),
        ("POST", "/api/v1/predict/async"),
        ("GET", "/api/v1/predict/status/whatever"),
    ],
)
def test_the_cookie_does_not_open_other_routes(app_client: Any, method: str, path: str) -> None:
    resp = app_client.request(method, path, headers=cookie())
    assert resp.status_code == 401, (path, resp.status_code)
