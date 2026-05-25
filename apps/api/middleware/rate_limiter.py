"""Redis-backed request rate limiting."""

from fastapi import Request
from fastapi.responses import JSONResponse
from slowapi import Limiter
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address

from config import settings

RATE_LIMIT_EXCEEDED_MESSAGE = "Too many requests. Please try again later."

limiter = Limiter(
    key_func=get_remote_address,
    storage_uri=settings.REDIS_URL,
)


async def rate_limit_exceeded_handler(
    request: Request,
    exc: RateLimitExceeded,
) -> JSONResponse:
    """Return a consistent API response when an IP exceeds its quota."""
    return JSONResponse(
        status_code=429,
        content={"detail": RATE_LIMIT_EXCEEDED_MESSAGE},
    )
