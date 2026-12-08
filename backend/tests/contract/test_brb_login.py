"""POST /api/brb/login: BRB Mobile mini-app sign-in.

The WebView opens the frontend with ``#web_session=<43 chars>``; the frontend
posts it here; the backend swaps it for the bank profile and sets our own
session cookie. The bank client is replaced by a fake on ``app.state``.
"""

from __future__ import annotations

import logging
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest

from tests.contract._appkit import build_client

URL = "/api/brb/login"
# The bank document's own example. Its text says 43 chars, the example has 47,
# so the check is "base64url, 16..128 chars" and the bank does the rest.
WS = "Q2hhbmdlTWUtNDMtY2hhcnMtYmFzZTY0dXJsLXNlc3Npb24"
WS_43 = "A" * 43
SUB = "au_7f3c1b9e2d4a"
SESSION_SECRET = "session-secret-for-tests-only-0123456789"
APP_KEY = "app-key-the-webview-does-not-have"

BRB_ENV = {
    "BRB_CLIENT_ID": "eye-test-client",
    "BRB_CLIENT_SECRET": "not-a-real-secret",
    "EYE_SESSION_SECRET": SESSION_SECRET,
}


class FakeBank:
    def __init__(self, answer: Any) -> None:
        self.answer = answer
        self.calls: list[str] = []

    async def profile(self, web_session: str) -> dict[str, Any]:
        self.calls.append(web_session)
        if isinstance(self.answer, Exception):
            raise self.answer
        return dict(self.answer)

    async def close(self) -> None:
        pass


@pytest.fixture
def brb(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Iterator[Any]:
    yield from build_client(monkeypatch, tmp_path, api_key=APP_KEY, **BRB_ENV)


def bank_error(status: int, error: str | None) -> Exception:
    from app.brb.partner import BrbError

    return BrbError(status, error)


def use_bank(client: Any, answer: Any) -> FakeBank:
    fake = FakeBank(answer)
    client.app.state.brb_client = fake
    return fake


# --------------------------------------------------------------------------
# success
# --------------------------------------------------------------------------
def test_login_swaps_the_web_session_and_sets_a_session_cookie(brb: Any) -> None:
    fake = use_bank(brb, {"sub": SUB, "app_user_id": SUB, "language": "ru"})

    resp = brb.post(URL, json={"web_session": WS})  # no X-API-Key: the WebView has none

    assert resp.status_code == 200, resp.text
    assert resp.json() == {"language": "ru"}
    assert fake.calls == [WS]

    cookie = resp.headers["set-cookie"]
    low = cookie.lower()
    assert cookie.startswith("eye_session=")
    assert "httponly" in low and "secure" in low and "samesite=lax" in low
    assert "max-age=" in low and "path=/" in low
    assert SUB not in cookie  # the cookie carries a signed token, not the raw sub in clear

    from app.brb.session import read_session

    value = cookie.split(";", 1)[0].split("=", 1)[1].strip('"')
    assert read_session(value, SESSION_SECRET) == SUB


def test_login_stores_the_user_by_sub_and_a_second_login_updates_it(brb: Any) -> None:
    use_bank(brb, {"sub": SUB, "language": "uz"})
    assert brb.post(URL, json={"web_session": WS}).status_code == 200
    use_bank(brb, {"sub": SUB, "language": "en"})
    assert brb.post(URL, json={"web_session": WS}).status_code == 200

    from app.db.base import get_session_factory
    from app.db.models import BrbUser

    with get_session_factory()() as db:
        users = db.query(BrbUser).all()
    assert [(u.sub, u.language) for u in users] == [(SUB, "en")]


def test_only_sub_and_language_are_kept_from_the_profile(brb: Any) -> None:
    use_bank(
        brb,
        {"sub": SUB, "language": "uz", "phone": "998901234567", "first_name": "ALISHER"},
    )
    resp = brb.post(URL, json={"web_session": WS})
    assert resp.status_code == 200
    assert "998901234567" not in resp.text and "ALISHER" not in resp.text

    from app.db.models import BrbUser

    assert set(BrbUser.__table__.columns.keys()) <= {"sub", "language", "created_at", "last_login_at"}


# --------------------------------------------------------------------------
# bad input
# --------------------------------------------------------------------------
@pytest.mark.parametrize("ws", [WS, WS_43])
def test_the_documented_and_the_example_lengths_are_both_accepted(brb: Any, ws: str) -> None:
    fake = use_bank(brb, {"sub": SUB, "language": "uz"})
    assert brb.post(URL, json={"web_session": ws}).status_code == 200
    assert fake.calls == [ws]


@pytest.mark.parametrize(
    "body",
    [
        {},
        {"web_session": ""},
        {"web_session": "short"},
        {"web_session": "A" * 129},
        {"web_session": WS[:-1] + "+"},  # not base64url
        {"web_session": WS[:-1] + "="},
        {"web_session": WS + "#x"},
        {"web_session": 12345},
    ],
)
def test_a_malformed_web_session_is_422_and_never_reaches_the_bank(brb: Any, body: Any) -> None:
    fake = use_bank(brb, {"sub": SUB})
    resp = brb.post(URL, json=body)
    assert resp.status_code == 422
    assert set(resp.json()) == {"error", "detail"}
    assert fake.calls == []
    assert "set-cookie" not in resp.headers


# --------------------------------------------------------------------------
# bank errors -> short Uzbek detail, no cookie
# --------------------------------------------------------------------------
@pytest.mark.parametrize(
    ("status", "error", "expect_status", "expect_error"),
    [
        (400, "invalid_grant", 401, "session_expired"),
        (429, None, 503, "brb_unavailable"),
        (503, "temporarily_unavailable", 503, "brb_unavailable"),
        (500, "server_error", 503, "brb_unavailable"),
        (0, "network", 503, "brb_unavailable"),
        (401, "invalid_client", 502, "brb_error"),
        (400, "unauthorized_client", 502, "brb_error"),
        (403, "insufficient_scope", 502, "brb_error"),
    ],
)
def test_bank_errors_map_to_our_envelope(
    brb: Any, status: int, error: str | None, expect_status: int, expect_error: str
) -> None:
    use_bank(brb, bank_error(status, error))
    resp = brb.post(URL, json={"web_session": WS})
    assert resp.status_code == expect_status
    body = resp.json()
    assert body["error"] == expect_error
    assert isinstance(body["detail"], str) and body["detail"]
    assert "set-cookie" not in resp.headers


def test_a_profile_without_sub_is_a_bank_error(brb: Any) -> None:
    use_bank(brb, {"language": "uz"})
    resp = brb.post(URL, json={"web_session": WS})
    assert resp.status_code == 502
    assert resp.json()["error"] == "brb_error"


# --------------------------------------------------------------------------
# configuration
# --------------------------------------------------------------------------
@pytest.mark.parametrize("missing", sorted(BRB_ENV))
def test_login_is_503_when_brb_is_not_configured(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, missing: str
) -> None:
    env = {k: v for k, v in BRB_ENV.items() if k != missing}
    monkeypatch.delenv(missing, raising=False)
    for client in build_client(monkeypatch, tmp_path, api_key=APP_KEY, **env):
        resp = client.post(URL, json={"web_session": WS})
        assert resp.status_code == 503
        assert resp.json()["error"] == "brb_unavailable"


def test_the_app_key_still_guards_the_rest_of_the_api(brb: Any) -> None:
    assert brb.get("/api/v1/analysis/types").status_code == 401


# --------------------------------------------------------------------------
# privacy
# --------------------------------------------------------------------------
def test_web_session_and_sub_never_reach_the_logs(
    brb: Any, caplog: pytest.LogCaptureFixture
) -> None:
    caplog.set_level(logging.DEBUG)
    use_bank(brb, {"sub": SUB, "language": "uz"})
    brb.post(URL, json={"web_session": WS})
    use_bank(brb, bank_error(400, "invalid_grant"))
    brb.post(URL, json={"web_session": WS})

    text = caplog.text
    assert WS not in text
    assert SUB not in text
    assert SESSION_SECRET not in text


def test_login_is_rate_limited_per_client(brb: Any) -> None:
    use_bank(brb, bank_error(400, "invalid_grant"))
    codes = [brb.post(URL, json={"web_session": WS}).status_code for _ in range(40)]
    assert 429 in codes


def test_a_first_login_racing_another_still_succeeds(
    brb: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Two first logins of one user: both read "no row", the second insert collides."""
    use_bank(brb, {"sub": SUB, "language": "uz"})
    assert brb.post(URL, json={"web_session": WS}).status_code == 200

    from sqlalchemy.orm import Session

    monkeypatch.setattr(Session, "get", lambda *a, **k: None)  # the row "is not there yet"
    use_bank(brb, {"sub": SUB, "language": "ru"})
    resp = brb.post(URL, json={"web_session": WS})
    assert resp.status_code == 200, resp.text
    monkeypatch.undo()

    from app.db.base import get_session_factory
    from app.db.models import BrbUser

    with get_session_factory()() as db:
        users = db.query(BrbUser).all()
    assert [(u.sub, u.language) for u in users] == [(SUB, "ru")]
