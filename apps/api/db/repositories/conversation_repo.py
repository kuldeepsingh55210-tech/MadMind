"""Conversation repository — data-access helpers for Conversation and Message."""

from __future__ import annotations

import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from db.models import Conversation, Message


async def create_conversation(
    session: AsyncSession,
    user_id: uuid.UUID | None = None,
    report_id: uuid.UUID | None = None,
) -> Conversation:
    """Create a new Conversation thread, optionally linked to a Report."""
    convo = Conversation(
        id=uuid.uuid4(),
        user_id=user_id,
        report_id=report_id,
    )
    session.add(convo)
    await session.flush()
    await session.refresh(convo)
    return convo


async def add_message(
    session: AsyncSession,
    conversation_id: uuid.UUID,
    role: str,
    content: str,
    language: str = "en",
) -> Message:
    """Append a Message to an existing Conversation and return it."""
    msg = Message(
        id=uuid.uuid4(),
        conversation_id=conversation_id,
        role=role,
        content=content,
        language=language,
    )
    session.add(msg)
    await session.flush()
    await session.refresh(msg)
    return msg


async def get_messages(
    session: AsyncSession,
    conversation_id: uuid.UUID,
    limit: int = 20,
) -> list[Message]:
    """Return the most recent *limit* messages for a conversation, oldest first."""
    result = await session.execute(
        select(Message)
        .where(Message.conversation_id == conversation_id)
        .order_by(Message.created_at.desc())
        .limit(limit)
    )
    # Reverse so the caller receives messages in chronological order
    return list(reversed(result.scalars().all()))
