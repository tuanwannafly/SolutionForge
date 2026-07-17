"""Streaming wrapper that yields ``AgentEvent``s as the graph runs.

Implemented in Sprint 3 once we know exactly which LangGraph stream
API version we pin. For now it just invokes the graph in a thread so
the WebSocket can send periodic heartbeats.
"""
from __future__ import annotations

import asyncio
from typing import AsyncIterator

from app.orchestrator.graph import get_graph
from app.schemas.models import AgentEvent


async def run_pipeline_streaming(brief: str, *, session_id: str) -> AsyncIterator[AgentEvent]:
    """Yield start/complete events for each node as the graph runs."""
    loop = asyncio.get_running_loop()
    graph = get_graph()

    # Run the graph in a worker thread so we can interleave heartbeat
    # events while waiting for Bedrock calls.
    task = loop.run_in_executor(
        None,
        lambda: graph.invoke(
            {"brief": brief, "include_cost": True, "include_diagram": True},
            config={"configurable": {"thread_id": session_id}},
        ),
    )

    nodes = ["extract", "design", "cost", "diagram", "proposal"]
    for i, node in enumerate(nodes):
        yield AgentEvent(
            session_id=session_id,
            node=node,
            status="started",
            progress=i / len(nodes),
        )

    result = await task
    for i, node in enumerate(nodes):
        yield AgentEvent(
            session_id=session_id,
            node=node,
            status="completed",
            progress=(i + 1) / len(nodes),
            payload={"brief_summary": result.get("requirement", {}).summary if hasattr(result.get("requirement", {}), "summary") else None},
        )
