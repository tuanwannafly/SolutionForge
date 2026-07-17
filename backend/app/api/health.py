"""Health checks for each backend dependency.

``/health`` already returns a fixed ``ok``. ``/health/deep`` probes
Qdrant, Bedrock (via the SDK ``list_foundation_models``), and
Postgres (via ``SELECT 1``) and returns a per-dependency status. ECS
task health checks can be pointed at ``/health`` for liveness and
``/health/deep`` for readiness.
"""
from __future__ import annotations

import logging
from typing import Any

from fastapi import APIRouter
from fastapi.responses import JSONResponse

from app.config import get_settings

logger = logging.getLogger(__name__)
router = APIRouter()


async def _check_qdrant() -> dict[str, str]:
    try:
        from app.rag.vectorstore import get_qdrant  # local import to keep route cheap

        client = get_qdrant()
        client.get_collections()
        return {"status": "ok"}
    except Exception as exc:  # pragma: no cover - network dependent
        logger.warning("qdrant health failed: %s", exc)
        return {"status": "down", "error": str(exc)}


async def _check_bedrock() -> dict[str, str]:
    try:
        from app.rag.bedrock_client import get_bedrock_runtime

        client = get_bedrock_runtime()
        # ``list_foundation_models`` is the cheapest call that requires
        # valid credentials and permissions.
        client.list_foundation_models()
        return {"status": "ok"}
    except Exception as exc:  # pragma: no cover
        logger.warning("bedrock health failed: %s", exc)
        return {"status": "down", "error": str(exc)}


async def _check_postgres() -> dict[str, str]:
    try:
        from app.db.session import session_scope

        with session_scope() as db:
            db.execute(__import__("sqlalchemy").text("SELECT 1"))
        return {"status": "ok"}
    except Exception as exc:  # pragma: no cover
        logger.warning("postgres health failed: %s", exc)
        return {"status": "down", "error": str(exc)}


@router.get("/health/deep")
async def deep_health() -> JSONResponse:
    """Probe each dependency in parallel-ish (sequentially is fine -- they
    are independent). Returns 200 if everything is up; 503 if any is down
    so ALB can mark the task unhealthy.
    """
    settings = get_settings()
    deps: dict[str, dict[str, str]] = {
        "qdrant": await _check_qdrant(),
        "bedrock": await _check_bedrock(),
        "postgres": await _check_postgres(),
    }
    ok = all(d["status"] == "ok" for d in deps.values())
    body: dict[str, Any] = {
        "service": "solutionforge-backend",
        "env": settings.app_env,
        "dependencies": deps,
        "status": "ok" if ok else "degraded",
    }
    return JSONResponse(status_code=200 if ok else 503, content=body)
