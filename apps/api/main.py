import asyncio
import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware

from config import settings
from middleware.rate_limiter import limiter, rate_limit_exceeded_handler
from routers import chat, reports, users
from scripts.cleanup import daily_cleanup_loop

app = FastAPI(
    title="MedMind API",
    description="AI-powered medical knowledge assistant backend",
    version="0.1.0",
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, rate_limit_exceeded_handler)
app.add_middleware(SlowAPIMiddleware)


@app.on_event("startup")
async def start_cleanup_scheduler():
    asyncio.create_task(daily_cleanup_loop())
    logging.info("Daily cleanup scheduler started")

# ---------------------------------------------------------------------------
# CORS
# ---------------------------------------------------------------------------
origins = [
    "http://localhost:3000",  # Next.js dev server (default)
    "http://localhost:3001",  # Next.js fallback port
    "http://localhost:3002",  # Next.js fallback port
    "https://medmind.app",    # Production frontend
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------------------------------
# API routers
# ---------------------------------------------------------------------------
app.include_router(chat.router, prefix="/api/v1")
app.include_router(reports.router, prefix="/api/v1")
app.include_router(users.router, prefix="/api/v1")


# ---------------------------------------------------------------------------
# System routes
# ---------------------------------------------------------------------------
@app.get("/health", tags=["system"])
async def health_check():
    """Return service health status."""
    return {
        "status": "ok",
        "environment": settings.ENVIRONMENT,
        "version": "0.1.0",
    }


@app.get("/", tags=["system"])
async def root():
    """Root endpoint — redirect hint."""
    return {"message": "MedMind API is running. Visit /docs for Swagger UI."}
