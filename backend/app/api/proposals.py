"""HTTP API routes — synchronous endpoints.

WebSocket streaming lives in ``app/api/ws.py``.
"""
from __future__ import annotations

import logging
from typing import Any

from fastapi import APIRouter, HTTPException

from app.agents.designer import run as run_designer
from app.agents.extractor import run as run_extractor
from app.orchestrator.graph import get_graph
from app.schemas.models import (
    ExtractResponse,
    GenerateProposalRequest,
    GenerateProposalResponse,
    ProposalSchema,
)

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/extract", response_model=ExtractResponse)
async def extract(req: dict[str, Any]) -> ExtractResponse:
    """Extract structured requirements from a brief without running
    the full pipeline. Useful for the frontend preview pane."""
    brief = req.get("brief")
    if not brief or len(brief) < 10:
        raise HTTPException(status_code=400, detail="brief must be at least 10 chars")
    try:
        req_schema = run_extractor(brief)
    except Exception as exc:  # pragma: no cover - defensive
        logger.exception("extract failed")
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    return ExtractResponse(requirement=req_schema)


@router.post("/generate-proposal", response_model=GenerateProposalResponse)
async def generate_proposal(req: GenerateProposalRequest) -> GenerateProposalResponse:
    """Run the full 5-node pipeline synchronously and return the
    final proposal. Use ``/ws/generate-proposal`` for streamed
    progress."""
    graph = get_graph()
    state_in = {
        "brief": req.brief,
        "include_cost": req.include_cost,
        "include_diagram": req.include_diagram,
    }
    try:
        out = graph.invoke(state_in, config={"configurable": {"thread_id": "sync"}})
    except Exception as exc:
        logger.exception("pipeline failed")
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    proposal: ProposalSchema = out["proposal"]
    return GenerateProposalResponse(proposal=proposal)
