"""/miniapp/: the BRB mini-app page, same origin as the API, with a strict CSP."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest

from tests.contract._appkit import build_client

CSP = (
    "default-src 'self'; img-src 'self' blob: data: "
    "https://*.public.blob.vercel-storage.com; connect-src 'self'; frame-ancestors 'none'"
)


@pytest.fixture
def app_client(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Iterator[Any]:
    yield from build_client(monkeypatch, tmp_path, api_key="some-app-key")


def test_the_page_is_served_with_the_csp(app_client: Any) -> None:
    resp = app_client.get("/miniapp/")
    assert resp.status_code == 200
    assert resp.headers["content-type"].startswith("text/html")
    assert resp.headers["content-security-policy"] == CSP


def test_the_script_is_served(app_client: Any) -> None:
    resp = app_client.get("/miniapp/app.js")
    assert resp.status_code == 200
    assert "javascript" in resp.headers["content-type"]
    assert resp.headers["content-security-policy"] == CSP


def test_api_responses_get_no_page_csp(app_client: Any) -> None:
    assert "content-security-policy" not in app_client.get("/health/live").headers


@pytest.mark.parametrize("path", ["/miniapp/", "/miniapp/app.js", "/miniapp/style.css"])
def test_page_files_are_revalidated_on_every_load(app_client: Any, path: str) -> None:
    # Without it, a phone keeps an old style.css or app.js after a deploy.
    resp = app_client.get(path)
    assert resp.status_code == 200
    assert resp.headers["cache-control"] == "no-cache"
