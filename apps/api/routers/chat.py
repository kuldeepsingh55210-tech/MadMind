"""Chat router â€” SSE-streamed RAG responses for the MedMind AI assistant."""

from __future__ import annotations

import json

from pydantic import BaseModel
import uuid

from db.connection import get_db
from db.repositories.conversation_repo import (
    create_conversation, add_message, get_messages
)
from sqlalchemy import func
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import APIRouter, Depends, Request
from fastapi.responses import StreamingResponse

from middleware.rate_limiter import limiter
from services.rag import pipeline

router = APIRouter(prefix="/chat", tags=["chat"])


# ---------------------------------------------------------------------------
# Request / response models
# ---------------------------------------------------------------------------
class ChatRequest(BaseModel):
    query: str
    language: str = "en"
    history: list[dict] = []
    report_context: str | None = None
    conversation_id: str | None = None


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------
@router.post("/message")
@limiter.limit("10/hour")
async def chat_message(
    request: Request,
    payload: ChatRequest,
    db: AsyncSession = Depends(get_db),
):
    """Stream a RAG-grounded, safety-filtered answer as Server-Sent Events.

    SSE event types (in order):
        1. ``token``     â€” one word at a time from the answer
        2. ``citations`` â€” list of source citations (relevance > 0.4)
        3. ``done``      â€” signals end of stream; includes emergency flag
    """
    # 1. Setup conversation
    conv_id = payload.conversation_id
    if not conv_id:
        conv = await create_conversation(db, user_id=None)
        conv_id = str(conv.id)
    
    # 2. Fetch history if needed
    history_msgs = []
    if payload.conversation_id:
        try:
            db_msgs = await get_messages(db, uuid.UUID(conv_id), limit=10)
            history_msgs = [{"role": m.role, "content": m.content} for m in db_msgs]
        except Exception:
            pass # Use passed history or empty if invalid UUID

    # Use DB history if available, else fallback to request history
    effective_history = history_msgs if history_msgs else payload.history

    # 3. Save user message
    try:
        conv_uuid = uuid.UUID(conv_id)
    except ValueError:
        conv_id = None
        conv_uuid = None

    if conv_uuid:
        await add_message(db, conv_uuid, "user", payload.query, payload.language)

    result = await pipeline.run(
        query=payload.query,
        language=payload.language,
        report_context=payload.report_context,
        history=effective_history,
    )

    # 4. Save assistant message
    if conv_uuid:
        await add_message(db, conv_uuid, "assistant", result.answer, payload.language)

    async def event_stream():
        try:
            # ── 0. Send conversation ID ──────────────────────────────────
            yield f"data: {json.dumps({'type': 'conversation_id', 'conversation_id': conv_id})}\n\n"

            # ── 1. Stream answer tokens word-by-word ──────────────────────
            words = result.answer.split(" ")
            for word in words:
                payload_token = json.dumps({"type": "token", "content": word + " "})
                yield f"data: {payload_token}\n\n"

            # ── 2. Send citations ──────────────────────────────────────────
            citations_payload = json.dumps(
                {"type": "citations", "citations": result.citations}
            )
            yield f"data: {citations_payload}\n\n"

            # ── 3. Done signal ─────────────────────────────────────────────
            yield f"data: {json.dumps({'type': 'confidence', 'confidence': result.confidence})}\n\n"
        except Exception as e:
            error_payload = json.dumps({
                "type": "error",
                "message": "Something went wrong. Please try again."
            })
            yield f"data: {error_payload}\n\n"
        finally:
            done_payload = json.dumps({
                "type": "done",
                "emergency": getattr(result, "emergency", False)
            })
            yield f"data: {done_payload}\n\n"

    return StreamingResponse(event_stream(), media_type="text/event-stream")


@router.get("/conversations/{conversation_id}/messages")
async def get_conversation_messages(
    conversation_id: str,
    db: AsyncSession = Depends(get_db)
):
    """Return the last 20 messages for a conversation."""
    try:
        msgs = await get_messages(db, uuid.UUID(conversation_id), limit=20)
        return [
            {
                "id": str(m.id),
                "role": m.role,
                "content": m.content,
                "language": m.language,
                "created_at": m.created_at.isoformat() if m.created_at else None
            }
            for m in msgs
        ]
    except Exception:
        return []

@router.get("/history")
async def get_recent_conversations(db: AsyncSession = Depends(get_db)):
    """Return list of recent conversations (last 10)."""
    # Quick stub since repo doesn't have `get_recent_conversations` yet
    # Normally we'd query Conversation table directly
    from sqlalchemy import select
    from db.models import Conversation, Message
    
    result = await db.execute(
        select(Conversation)
        .order_by(Conversation.created_at.desc())
        .limit(10)
    )
    convos = result.scalars().all()
    
    history = []
    for c in convos:
        # Get first message preview
        msg_result = await db.execute(
            select(Message)
            .where(Message.conversation_id == c.id)
            .order_by(Message.created_at.asc())
            .limit(1)
        )
        first_msg = msg_result.scalars().first()
        
        # Get count
        count_result = await db.execute(
            select(func.count(Message.id))
            .where(Message.conversation_id == c.id)
        )
        count = count_result.scalar() or 0
        
        history.append({
            "id": str(c.id),
            "first_message": first_msg.content[:50] + "..." if first_msg else "New Conversation",
            "created_at": c.created_at.isoformat() if c.created_at else None,
            "message_count": count
        })
        
    return history

