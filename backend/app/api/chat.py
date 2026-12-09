from __future__ import annotations

from fastapi import APIRouter, Request
from pydantic import BaseModel, Field

from app.config import get_settings
from app.core.errors import ApiError
from app.inference.claude_http import ClaudeHTTPClient

router = APIRouter()


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)


class ChatResponse(BaseModel):
    reply: str


SYSTEM_PROMPT = """You are a general eye-health assistant in an eye screening app.
Answer briefly and clearly in the user's language.
You may explain common eye symptoms and preventive care.
Never diagnose, prescribe, or claim a result is confirmed.
Do not encourage delaying urgent care.
For sudden vision loss, severe eye pain, flashes/floaters with loss of vision,
chemical exposure, or eye injury: advise immediate emergency/urgent medical care.
When symptoms persist or worry the user, advise an ophthalmologist.
Always state that advice is general and not a diagnosis."""


@router.post("/chat", response_model=ChatResponse)
async def chat(request: Request, body: ChatRequest) -> ChatResponse:
    settings = get_settings()
    api_key = (settings.anthropic_api_key or "").strip()
    if not api_key:
        raise ApiError(503, "model_unavailable", "AI yordamchi hozir faol emas")

    client = getattr(request.app.state, "chat_client", None)
    if not isinstance(client, ClaudeHTTPClient):
        client = ClaudeHTTPClient(api_key)

    result = await client.create_message(
        {
            "model": settings.claude_model,
            "max_tokens": 800,
            "system": SYSTEM_PROMPT,
            "messages": [{"role": "user", "content": body.message.strip()}],
        },
        timeout=settings.claude_timeout_s,
    )
    reply = "".join(
        block.get("text", "")
        for block in result.get("content", [])
        if isinstance(block, dict) and block.get("type") == "text"
    ).strip()
    if not reply:
        raise ApiError(500, "inference_error", "AI javobini o'qib bo'lmadi")
    return ChatResponse(reply=reply)
