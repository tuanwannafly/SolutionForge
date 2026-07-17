"""HTTP API routes -- synchronous endpoints.

WebSocket streaming lives in ``app/api/ws.py``.
"""
from __future__ import annotations

import base64
import logging
from typing import Any

from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse, Response

from app.agents.designer import run as run_designer
from app.agents.extractor import run as run_extractor
from app.db.persistence import fetch_session, list_sessions, persist_pipeline_result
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

    # Persist for the session history endpoints.
    try:
        sid = persist_pipeline_result(
            brief=req.brief,
            requirement=out.get("requirement"),
            architecture=out.get("architecture"),
            cost=out.get("cost"),
            diagram=out.get("diagram"),
            proposal=proposal,
        )
        # Patch the proposal with the persisted id so the client can
        # call /sessions/{id}/pdf or /sessions/{id}/markdown later.
        proposal.id = __import__("uuid").UUID(sid)
    except Exception as exc:  # pragma: no cover - persistence is best-effort
        logger.warning("persistence skipped: %s", exc)

    return GenerateProposalResponse(proposal=proposal)


@router.get("/sessions")
async def sessions(limit: int = 25) -> dict[str, Any]:
    """List the most recent proposal sessions."""
    try:
        items = list_sessions(limit=limit)
    except Exception as exc:
        logger.warning("list sessions failed (DB may be down): %s", exc)
        return {"items": [], "degraded": True, "error": str(exc)}
    return {"items": items}


@router.get("/sessions/{session_id}")
async def session_detail(session_id: str) -> dict[str, Any]:
    try:
        data = fetch_session(session_id)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    if data is None:
        raise HTTPException(status_code=404, detail="session not found")
    return data


@router.get("/sessions/{session_id}/markdown")
async def session_markdown(session_id: str) -> Response:
    data = fetch_session(session_id)
    if data is None:
        raise HTTPException(status_code=404, detail="session not found")
    md = data.get("proposal_markdown") or ""
    if not md:
        raise HTTPException(status_code=404, detail="no markdown stored for this session")
    return Response(content=md, media_type="text/markdown; charset=utf-8")


@router.get("/sessions/{session_id}/pdf")
async def session_pdf(session_id: str) -> Response:
    data = fetch_session(session_id)
    if data is None:
        raise HTTPException(status_code=404, detail="session not found")
    pdf_b64 = data.get("proposal_pdf_base64")
    if not pdf_b64:
        raise HTTPException(status_code=404, detail="no pdf stored for this session")
    try:
        raw = base64.b64decode(pdf_b64)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"invalid base64: {exc}") from exc
    if not raw:
        raise HTTPException(status_code=404, detail="empty pdf artefact")
    return Response(
        content=raw,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="solutionforge-{session_id[:8]}.pdf"'},
    )


@router.get("/ping")
async def ping() -> JSONResponse:
    """Lightweight liveness probe used by the dashboard before
    opening the WebSocket."""
    return JSONResponse({"status": "ok"})
