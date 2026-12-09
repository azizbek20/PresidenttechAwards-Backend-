from __future__ import annotations

import asyncio
import logging
import time

from fastapi import APIRouter, Request
from pydantic import BaseModel, Field

from app.config import get_settings
from app.core.errors import ApiError
from app.inference.claude_http import ClaudeHTTPClient
from app.inference.claude_log import log_claude_call, ms_since

router = APIRouter()
logger = logging.getLogger("eyedetect.chat")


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

    started = time.perf_counter()
    try:
        result = await client.create_message(
            {
                "model": settings.claude_model,
                "max_tokens": 800,
                "system": SYSTEM_PROMPT,
                "messages": [{"role": "user", "content": body.message.strip()}],
            },
            timeout=settings.claude_timeout_s,
        )
    except (Exception, asyncio.CancelledError) as exc:
        log_claude_call(
            logger,
            exc=exc,
            task="chat",
            model_version=settings.claude_model,
            latency_ms=ms_since(started),
        )
        raise
    reply = "".join(
        block.get("text", "")
        for block in result.get("content", [])
        if isinstance(block, dict) and block.get("type") == "text"
    ).strip()
    usage = result.get("usage") or {}
    log_claude_call(
        logger,
        exc=None if reply else ValueError("empty reply"),
        task="chat",
        model_version=settings.claude_model,
        latency_ms=ms_since(started),
        input_tokens=usage.get("input_tokens"),
        output_tokens=usage.get("output_tokens"),
    )
    if not reply:
        raise ApiError(500, "inference_error", "AI javobini o'qib bo'lmadi")
    return ChatResponse(reply=reply)
