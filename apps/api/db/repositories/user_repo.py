"""User repository — data-access helpers for the User model."""

from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from db.models import User


async def get_by_clerk_id(session: AsyncSession, clerk_id: str) -> User | None:
    """Return the User with the given Clerk ID, or None if not found."""
    result = await session.execute(
        select(User).where(User.clerk_id == clerk_id, User.deleted_at.is_(None))
    )
    return result.scalar_one_or_none()


async def create(
    session: AsyncSession,
    clerk_id: str,
    email: str,
    language: str = "en",
) -> User:
    """Create and persist a new User, returning the instance."""
    user = User(
        id=uuid.uuid4(),
        clerk_id=clerk_id,
        email=email,
        language_preference=language,
    )
    session.add(user)
    await session.flush()  # obtain DB-generated values without committing
    await session.refresh(user)
    return user


async def soft_delete(session: AsyncSession, user_id: uuid.UUID) -> None:
    """Mark a User as deleted by setting deleted_at to now (soft delete)."""
    result = await session.execute(
        select(User).where(User.id == user_id)
    )
    user = result.scalar_one_or_none()
    if user:
        user.deleted_at = datetime.now(tz=timezone.utc)
        await session.flush()
