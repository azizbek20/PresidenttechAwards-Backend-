import asyncio
from types import SimpleNamespace


def test_chat_requires_an_anthropic_key(monkeypatch):
    monkeypatch.setenv("EYE_ENV_FILE", "")
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)

    from app.api.chat import ChatRequest, chat
    from app.config import get_settings
    from app.core.errors import ApiError

    get_settings.cache_clear()
    request = SimpleNamespace(app=SimpleNamespace(state=SimpleNamespace()))

    try:
        asyncio.run(chat(request, ChatRequest(message="Qizil ko'z nima?")))
    except ApiError as exc:
        assert exc.status == 503
        assert exc.error == "model_unavailable"
    else:
        raise AssertionError("missing Anthropic key must return 503")
