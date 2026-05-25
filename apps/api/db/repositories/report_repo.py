"""Report repository — data-access helpers for the Report model."""

from __future__ import annotations

import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from db.models import Report


async def create(
    session: AsyncSession,
    user_id: uuid.UUID,
    file_name: str,
    storage_path: str,
) -> Report:
    """Create and persist a new Report, returning the instance."""
    report = Report(
        id=uuid.uuid4(),
        user_id=user_id,
        file_name=file_name,
        storage_path=storage_path,
        status="pending",
    )
    session.add(report)
    await session.flush()
    await session.refresh(report)
    return report


async def update_status(
    session: AsyncSession,
    report_id: uuid.UUID,
    status: str,
) -> None:
    """Update the status field of an existing Report."""
    result = await session.execute(
        select(Report).where(Report.id == report_id)
    )
    report = result.scalar_one_or_none()
    if report:
        report.status = status
        await session.flush()


async def get_by_id(
    session: AsyncSession,
    report_id: uuid.UUID,
) -> Report | None:
    """Return a Report by its primary key, or None if not found."""
    result = await session.execute(
        select(Report).where(Report.id == report_id)
    )
    return result.scalar_one_or_none()


async def list_by_user(
    session: AsyncSession,
    user_id: uuid.UUID,
) -> list[Report]:
    """Return all Reports belonging to a given user, newest first."""
    result = await session.execute(
        select(Report)
        .where(Report.user_id == user_id)
        .order_by(Report.created_at.desc())
    )
    return list(result.scalars().all())
