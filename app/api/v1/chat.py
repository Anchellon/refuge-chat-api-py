import json
import uuid

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from app.rag.pipeline import stream_response

router = APIRouter(prefix="/chat", tags=["chat"])


class Message(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    messages: list[Message]
    provider: str = "ollama"


async def _sse_generator(question: str, history: list[dict], provider: str):
    msg_id = f"msg_{uuid.uuid4().hex}"

    yield f"data: {json.dumps({'type': 'text-start', 'id': msg_id})}\n\n"

    try:
        async for token in stream_response(question, history, provider):
            yield f"data: {json.dumps({'type': 'text-delta', 'id': msg_id, 'delta': token})}\n\n"
    except Exception as e:
        yield f"data: {json.dumps({'type': 'error', 'error': str(e)})}\n\n"
        return

    yield f"data: {json.dumps({'type': 'text-end', 'id': msg_id})}\n\n"
    yield f"data: {json.dumps({'type': 'finish', 'finishReason': 'stop'})}\n\n"


@router.post("")
async def chat(request: ChatRequest):
    if not request.messages:
        raise HTTPException(status_code=400, detail="messages cannot be empty")

    # Last user message is the question, everything before is history
    *history_msgs, last = request.messages
    if last.role != "user":
        raise HTTPException(status_code=400, detail="last message must be from user")

    question = last.content
    history = [{"role": m.role, "content": m.content} for m in history_msgs]

    return StreamingResponse(
        _sse_generator(question, history, request.provider),
        media_type="text/event-stream",
    )
