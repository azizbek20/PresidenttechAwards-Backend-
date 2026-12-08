"""EYE_SESSION_SECRET signs the mini-app cookie: short secrets are refused,
an empty one (as in a copied .env.example) means "not configured"."""

from __future__ import annotations

from typing import Any

import pytest

NAMES = ("EYE_SESSION_SECRET", "BRB_CLIENT_ID", "BRB_CLIENT_SECRET")


@pytest.fixture(autouse=True)
def _clean_env(monkeypatch: pytest.MonkeyPatch) -> None:
    for name in NAMES:
        monkeypatch.delenv(name, raising=False)


def settings(monkeypatch: pytest.MonkeyPatch, **env: str) -> Any:
    from app.config import Settings

    for key, value in env.items():
        monkeypatch.setenv(key, value)
    return Settings(_env_file=None)  # type: ignore[call-arg]


def test_a_short_session_secret_refuses_to_start(monkeypatch: pytest.MonkeyPatch) -> None:
    with pytest.raises(ValueError, match="EYE_SESSION_SECRET"):
        settings(monkeypatch, EYE_SESSION_SECRET="secret")


def test_31_chars_is_too_short_and_32_is_enough(monkeypatch: pytest.MonkeyPatch) -> None:
    with pytest.raises(ValueError, match="EYE_SESSION_SECRET"):
        settings(monkeypatch, EYE_SESSION_SECRET="x" * 31)
    assert settings(monkeypatch, EYE_SESSION_SECRET="x" * 32).eye_session_secret == "x" * 32


@pytest.mark.parametrize("empty", ["", "   "])
def test_an_empty_session_secret_means_not_configured(
    monkeypatch: pytest.MonkeyPatch, empty: str
) -> None:
    s = settings(
        monkeypatch,
        EYE_SESSION_SECRET=empty,
        BRB_CLIENT_ID="id",
        BRB_CLIENT_SECRET="secret",
    )
    assert s.eye_session_secret is None
    assert s.brb_configured is False


def test_the_example_env_file_still_loads() -> None:
    from pathlib import Path

    from app.config import Settings

    example = Path(__file__).resolve().parents[2] / ".env.example"
    Settings(_env_file=example)  # type: ignore[call-arg]
