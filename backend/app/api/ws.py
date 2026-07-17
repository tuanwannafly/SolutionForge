"""WebSocket streaming endpoint.

Clients connect to ``/ws/generate-proposal?session_id=...`` and send
a brief. Each agent node emits ``AgentEvent``s as it starts and
finishes, so the UI can show real-time progress (extracting ->
designing -> costing -> diagramming -> writing).
"""
from __future__ import annotations

import asyncio
import json
import logging
import uuid
from typing import Any

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.orchestrator.streaming_runner import run_pipeline_streaming
from app.schemas.models import AgentEvent

logger = logging.getLogger(__name__)
router = APIRouter()


async def _send(ws: WebSocket, event: AgentEvent) -> None:
    try:
        await ws.send_text(event.model_dump_json())
    except Exception:  # pragma: no cover - client may have disconnected
        logger.exception("ws send failed")


@router.websocket("/ws/generate-proposal")
async def stream(ws: WebSocket) -> None:
    """Stream pipeline progress for one brief.

    Client sends JSON ``{"brief": "..."}`` on connect. Server emits a
    sequence of ``AgentEvent``s then closes.
    """
    await ws.accept()
    session_id = str(uuid.uuid4())
    try:
        await _send(ws, AgentEvent(session_id=session_id, node="session", status="started"))
        payload = json.loads(await ws.receive_text())
        brief = (payload or {}).get("brief", "")
        if len(brief) < 10:
            await ws.send_text(json.dumps({"error": "brief too short"}))
            await ws.close(code=4400)
            return
        async for event in run_pipeline_streaming(brief, session_id=session_id):
            await _send(ws, event)
        await _send(ws, AgentEvent(session_id=session_id, node="session", status="completed"))
    except WebSocketDisconnect:
        logger.info("client disconnected mid-run %s", session_id)
    except Exception as exc:  # pragma: no cover - defensive
        logger.exception("ws pipeline failure")
        try:
            await ws.send_text(json.dumps({"error": str(exc)}))
        finally:
            await ws.close(code=1011)
    finally:
        try:
            await ws.close()
        except Exception:  # pragma: no cover
            pass
