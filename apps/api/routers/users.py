"""Users router — placeholder for authenticated user endpoints."""

from __future__ import annotations

from fastapi import APIRouter

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me")
async def get_me():
    """Return the current authenticated user's profile (stub)."""
    return {"message": "user endpoint - coming soon"}
