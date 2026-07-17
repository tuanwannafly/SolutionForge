"""FastAPI application entry point.

Wires routers, the LangGraph orchestrator, and CORS. Kept intentionally
thin — every domain concern lives in its own module.
"""
from __future__ import annotations

import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.health import router as health_router
from app.api.proposals import router as proposals_router
from app.api.ws import router as ws_router
from app.config import get_settings

logger = logging.getLogger("solutionforge")

settings = get_settings()
logging.basicConfig(
    level=settings.log_level,
    format="%(asctime)s %(levelname)s %(name)s :: %(message)s",
)

app = FastAPI(
    title="SolutionForge",
    description="AI Multi-Agent Cloud Solution Architect Copilot",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(proposals_router, prefix="/api/v1")
app.include_router(ws_router, prefix="/api/v1")
app.include_router(health_router)


@app.get("/health")
async def health() -> dict[str, str]:
    """Lightweight liveness probe — used by ECS task health checks."""
    return {"status": "ok", "service": "solutionforge-backend", "env": settings.app_env}


@app.get("/")
async def root() -> dict[str, str]:
    return {
        "service": "solutionforge",
        "docs": "/docs",
        "health": "/health",
    }
