"""BRB partner API client: OAuth token + one-time web_session -> profile.

Follows the bank's mini-app integration document: ``client_credentials``
with HTTP Basic, the token cached until ~30 s before ``expires_in``, then
``POST /miniapp/session/profile``. Requests come only from our backend
(the bank allows listed outbound IPs only). Raw ``httpx``, no retries except
the single token renewal the document asks for on a 401.
"""

from __future__ import annotations

import asyncio
import time
from collections.abc import Callable
from typing import Any

import httpx

TOKEN_PATH = "/miniapp/oauth2/token"
PROFILE_PATH = "/miniapp/session/profile"
SCOPE = "miniapp:userinfo:read"
#: Renew the token this many seconds before the bank says it expires.
RENEW_MARGIN_S = 30.0
TIMEOUT_S = 10.0


class BrbError(Exception):
    """A failed bank call. ``status`` 0 means the bank was not reached."""

    def __init__(self, status: int, error: str | None) -> None:
        super().__init__(f"BRB partner API error: status={status} error={error}")
        self.status = status
        self.error = error


class BrbPartnerClient:
    def __init__(
        self,
        base_url: str,
        client_id: str,
        client_secret: str,
        *,
        transport: httpx.AsyncBaseTransport | None = None,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self._base = base_url.rstrip("/")
        self._auth = httpx.BasicAuth(client_id, client_secret)
        self._clock = clock
        self._token: str | None = None
        self._token_until = 0.0
        # One token request at a time: logins that arrive together wait for it.
        self._token_lock = asyncio.Lock()
        self._http = httpx.AsyncClient(transport=transport, timeout=TIMEOUT_S)

    def __repr__(self) -> str:  # never show the secret
        return f"BrbPartnerClient(base_url={self._base!r})"

    async def profile(self, web_session: str) -> dict[str, Any]:
        token = await self._get_token()
        response = await self._post_profile(token, web_session)
        if response.status_code == 401:
            # Token revoked or expired early: renew once, then give up.
            token = await self._get_token(rejected=token)
            response = await self._post_profile(token, web_session)
        data = _json_or_raise(response)
        if not isinstance(data, dict):
            raise BrbError(response.status_code, "bad_response")
        return data

    async def close(self) -> None:
        await self._http.aclose()

    async def _get_token(self, rejected: str | None = None) -> str:
        """The cached token, or a new one if it is stale or the bank ``rejected`` it."""
        async with self._token_lock:
            token = self._token
            if token and token != rejected and self._clock() < self._token_until:
                return token
            return await self._fetch_token()

    async def _fetch_token(self) -> str:
        response = await self._send(
            self._base + TOKEN_PATH,
            auth=self._auth,
            data={"grant_type": "client_credentials", "scope": SCOPE},
        )
        data = _json_or_raise(response)
        token = data.get("access_token") if isinstance(data, dict) else None
        if not isinstance(token, str) or not token:
            raise BrbError(response.status_code, "bad_token_response")
        try:
            expires_in = float(data.get("expires_in") or 0)
        except (TypeError, ValueError) as exc:
            raise BrbError(response.status_code, "bad_token_response") from exc
        self._token = token
        self._token_until = self._clock() + max(expires_in - RENEW_MARGIN_S, 0.0)
        return token

    async def _post_profile(self, token: str, web_session: str) -> httpx.Response:
        return await self._send(
            self._base + PROFILE_PATH,
            headers={"Authorization": f"Bearer {token}"},
            json={"web_session": web_session},
        )

    async def _send(self, url: str, **kwargs: Any) -> httpx.Response:
        try:
            return await self._http.post(url, **kwargs)
        except httpx.HTTPError as exc:
            raise BrbError(0, "network") from exc


def _json_or_raise(response: httpx.Response) -> Any:
    try:
        data = response.json()
    except ValueError:
        data = None
    if response.status_code // 100 != 2:
        error = data.get("error") if isinstance(data, dict) else None
        raise BrbError(response.status_code, error if isinstance(error, str) else None)
    return data
