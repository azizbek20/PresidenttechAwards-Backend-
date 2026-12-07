"""BrbPartnerClient: BRB partner API (token + web_session -> profile). No network.

Every test uses ``httpx.MockTransport``. The contract follows the bank's
mini-app integration document (OAuth 2.0 client_credentials, then
POST /miniapp/session/profile with a one-time web_session).
"""

from __future__ import annotations

import asyncio
import base64
import json
from typing import Any
from urllib.parse import parse_qs

import httpx
import pytest

BASE = "https://dev-partner-api.brb.uz"
CLIENT_ID = "eye-test-client"
SECRET = "not-a-real-secret"
WS = "Q2hhbmdlTWUtNDMtY2hhcnMtYmFzZTY0dXJsLXNlc3Npb24"
PROFILE = {"sub": "au_7f3c1b9e2d4a", "app_user_id": "au_7f3c1b9e2d4a", "language": "uz"}


class Clock:
    def __init__(self) -> None:
        self.now = 1000.0

    def __call__(self) -> float:
        return self.now


class Bank:
    """A scripted bank: records requests, answers from per-path queues."""

    def __init__(self) -> None:
        self.requests: list[httpx.Request] = []
        self.token_n = 0
        self.profile_answers: list[httpx.Response] = []

    def handler(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        if request.url.path == "/miniapp/oauth2/token":
            self.token_n += 1
            return httpx.Response(
                200,
                json={
                    "access_token": f"tok-{self.token_n}",
                    "token_type": "Bearer",
                    "expires_in": 300,
                    "scope": "miniapp:userinfo:read",
                },
            )
        if request.url.path == "/miniapp/session/profile":
            if self.profile_answers:
                return self.profile_answers.pop(0)
            return httpx.Response(200, json=PROFILE)
        return httpx.Response(404)

    def calls(self, path: str) -> list[httpx.Request]:
        return [r for r in self.requests if r.url.path == path]


def make(bank: Bank, clock: Clock | None = None) -> Any:
    from app.brb.partner import BrbPartnerClient

    return BrbPartnerClient(
        BASE,
        CLIENT_ID,
        SECRET,
        transport=httpx.MockTransport(bank.handler),
        clock=clock or Clock(),
    )


def run(coro: Any) -> Any:
    return asyncio.run(coro)


async def _profiles(client: Any, n: int, clock: Clock | None = None, step: float = 0.0) -> list[Any]:
    out = []
    try:
        for _ in range(n):
            out.append(await client.profile(WS))
            if clock is not None:
                clock.now += step
    finally:
        await client.close()
    return out


# --------------------------------------------------------------------------
# token request (method 1)
# --------------------------------------------------------------------------
def test_token_request_is_client_credentials_with_basic_auth_in_the_body() -> None:
    bank = Bank()
    run(_profiles(make(bank), 1))

    (req,) = bank.calls("/miniapp/oauth2/token")
    assert req.method == "POST"
    assert str(req.url) == f"{BASE}/miniapp/oauth2/token"  # nothing in the query
    expected = base64.b64encode(f"{CLIENT_ID}:{SECRET}".encode()).decode()
    assert req.headers["authorization"] == f"Basic {expected}"
    assert req.headers["content-type"].startswith("application/x-www-form-urlencoded")
    form = parse_qs(req.content.decode())
    assert form["grant_type"] == ["client_credentials"]
    assert form["scope"] == ["miniapp:userinfo:read"]
    # credentials go in the header OR the form, never both (bank rule)
    assert "client_secret" not in form and "client_id" not in form


# --------------------------------------------------------------------------
# profile request (method 2)
# --------------------------------------------------------------------------
def test_profile_posts_the_web_session_as_json_with_the_bearer_token() -> None:
    bank = Bank()
    (profile,) = run(_profiles(make(bank), 1))

    assert profile == PROFILE
    (req,) = bank.calls("/miniapp/session/profile")
    assert req.method == "POST"
    assert str(req.url) == f"{BASE}/miniapp/session/profile"
    assert req.headers["authorization"] == "Bearer tok-1"
    assert json.loads(req.content) == {"web_session": WS}


def test_token_is_cached_between_logins() -> None:
    bank = Bank()
    run(_profiles(make(bank), 3))
    assert bank.token_n == 1
    assert len(bank.calls("/miniapp/session/profile")) == 3


def test_token_is_renewed_about_30_seconds_before_it_expires() -> None:
    bank = Bank()
    clock = Clock()
    # expires_in=300: still used at +260 s, renewed at +271 s (< 30 s left)
    client = make(bank, clock)

    async def go() -> None:
        try:
            await client.profile(WS)
            clock.now += 260
            await client.profile(WS)
            assert bank.token_n == 1
            clock.now += 11
            await client.profile(WS)
        finally:
            await client.close()

    run(go())
    assert bank.token_n == 2
    assert bank.calls("/miniapp/session/profile")[-1].headers["authorization"] == "Bearer tok-2"


# --------------------------------------------------------------------------
# errors
# --------------------------------------------------------------------------
def test_401_on_profile_renews_the_token_once_and_retries() -> None:
    bank = Bank()
    bank.profile_answers = [httpx.Response(401, json={"error": "invalid_client"})]
    (profile,) = run(_profiles(make(bank), 1))

    assert profile == PROFILE
    assert bank.token_n == 2
    auths = [r.headers["authorization"] for r in bank.calls("/miniapp/session/profile")]
    assert auths == ["Bearer tok-1", "Bearer tok-2"]


def test_a_second_401_is_an_error_not_a_loop() -> None:
    from app.brb.partner import BrbError

    bank = Bank()
    bank.profile_answers = [
        httpx.Response(401, json={"error": "invalid_client"}),
        httpx.Response(401, json={"error": "invalid_client"}),
    ]
    with pytest.raises(BrbError) as info:
        run(_profiles(make(bank), 1))
    assert info.value.status == 401
    assert len(bank.calls("/miniapp/session/profile")) == 2


def test_invalid_grant_is_raised_with_its_code_and_never_retried() -> None:
    from app.brb.partner import BrbError

    bank = Bank()
    bank.profile_answers = [
        httpx.Response(400, json={"error": "invalid_grant", "error_description": "used"})
    ]
    with pytest.raises(BrbError) as info:
        run(_profiles(make(bank), 1))
    assert (info.value.status, info.value.error) == (400, "invalid_grant")
    assert len(bank.calls("/miniapp/session/profile")) == 1


def test_token_endpoint_failure_is_a_brb_error() -> None:
    from app.brb.partner import BrbError

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(401, json={"error": "invalid_client"})

    from app.brb.partner import BrbPartnerClient

    client = BrbPartnerClient(BASE, CLIENT_ID, SECRET, transport=httpx.MockTransport(handler))
    with pytest.raises(BrbError) as info:
        run(_profiles(client, 1))
    assert (info.value.status, info.value.error) == (401, "invalid_client")


def test_network_failure_is_a_brb_error_with_status_0() -> None:
    from app.brb.partner import BrbError, BrbPartnerClient

    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("down", request=request)

    client = BrbPartnerClient(BASE, CLIENT_ID, SECRET, transport=httpx.MockTransport(handler))
    with pytest.raises(BrbError) as info:
        run(_profiles(client, 1))
    assert info.value.status == 0


def test_secrets_never_appear_in_repr_or_error_text() -> None:
    from app.brb.partner import BrbError

    bank = Bank()
    client = make(bank)
    assert SECRET not in repr(client)
    bank.profile_answers = [httpx.Response(400, json={"error": "invalid_grant"})]
    with pytest.raises(BrbError) as info:
        run(_profiles(client, 1))
    text = str(info.value) + repr(info.value)
    assert SECRET not in text and WS not in text and "tok-1" not in text


def test_a_non_numeric_expires_in_is_a_bank_error_not_a_crash() -> None:
    from app.brb.partner import BrbError, BrbPartnerClient

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"access_token": "tok", "expires_in": "300s"})

    client = BrbPartnerClient(BASE, CLIENT_ID, SECRET, transport=httpx.MockTransport(handler))
    with pytest.raises(BrbError) as info:
        run(_profiles(client, 1))
    assert info.value.error == "bad_token_response"


def test_concurrent_logins_share_one_token_request() -> None:
    from app.brb.partner import BrbPartnerClient

    bank = Bank()

    async def slow_bank(request: httpx.Request) -> httpx.Response:
        await asyncio.sleep(0.01)  # let the other logins run while the token is in flight
        return bank.handler(request)

    client = BrbPartnerClient(BASE, CLIENT_ID, SECRET, transport=httpx.MockTransport(slow_bank))

    async def go() -> list[Any]:
        try:
            return await asyncio.gather(*(client.profile(WS) for _ in range(5)))
        finally:
            await client.close()

    assert run(go()) == [PROFILE] * 5
    assert bank.token_n == 1
