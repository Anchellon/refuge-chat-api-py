import json
import logging
import uuid

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from app.rag.pipeline import stream_response

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/chat", tags=["chat"])


class Part(BaseModel):
    type: str
    text: str = ""


class Message(BaseModel):
    role: str
    content: str | None = None
    parts: list[Part] | None = None
    id: str | None = None

    def extract_content(self) -> str:
        if isinstance(self.content, str) and self.content:
            return self.content
        if self.parts:
            return "".join(p.text for p in self.parts if p.type == "text")
        return ""


class ChatRequest(BaseModel):
    messages: list[Message]
    provider: str = "ollama"


async def _sse_generator(question: str, history: list[dict], provider: str):
    msg_id = f"msg_{uuid.uuid4().hex}"
    chunk_count = 0
    total_length = 0

    logger.info(f"🚀 Starting stream — provider: {provider}, msg_id: {msg_id}")
    yield f"data: {json.dumps({'type': 'text-start', 'id': msg_id})}\n\n"

    try:
        async for token in stream_response(question, history, provider):
            chunk_count += 1
            total_length += len(token)
            if chunk_count <= 3 or chunk_count % 10 == 0:
                logger.info(f"📦 Chunk #{chunk_count} ({len(token)} chars): \"{token[:50]}\"")
            yield f"data: {json.dumps({'type': 'text-delta', 'id': msg_id, 'delta': token})}\n\n"
    except Exception as e:
        logger.error(f"❌ Stream error: {e}")
        yield f"data: {json.dumps({'type': 'error', 'errorText': str(e)})}\n\n"
        return

    logger.info(f"✅ Stream complete — {chunk_count} chunks, {total_length} chars")
    yield f"data: {json.dumps({'type': 'text-end', 'id': msg_id})}\n\n"
    yield f"data: {json.dumps({'type': 'finish', 'finishReason': 'stop'})}\n\n"


@router.post("")
async def chat(request: ChatRequest):
    if not request.messages:
        raise HTTPException(status_code=400, detail="messages cannot be empty")

    logger.info(f"=== CHAT REQUEST RECEIVED === total messages: {len(request.messages)}")

    *history_msgs, last = request.messages
    if last.role != "user":
        raise HTTPException(status_code=400, detail="last message must be from user")

    question = last.extract_content()
    logger.info(f"💬 Question: \"{question[:100]}\"")
    logger.info(f"📚 History: {len(history_msgs)} messages")

    history = [{"role": m.role, "content": m.extract_content()} for m in history_msgs]

    return StreamingResponse(
        _sse_generator(question, history, request.provider),
        media_type="text/event-stream",
    )
