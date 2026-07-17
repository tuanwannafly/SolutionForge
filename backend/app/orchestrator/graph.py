"""LangGraph state schema and graph builder.

A single ``PipelineState`` is passed between nodes. Each node returns
a partial update dict which LangGraph merges. The graph is declared
once, at module import time, and reused by both the synchronous and
the streaming entry points.
"""
from __future__ import annotations

import logging
from typing import Annotated, Any, TypedDict

from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages

from app.agents.cost_estimator import run as run_cost
from app.agents.designer import run as run_designer
from app.agents.diagram_generator import run as run_diagram
from app.agents.extractor import run as run_extractor
from app.agents.proposal_writer import run as run_proposal
from app.schemas.models import (
    ArchitectureSchema,
    CostSchema,
    DiagramSchema,
    ProposalSchema,
    RequirementSchema,
)

logger = logging.getLogger(__name__)


class PipelineState(TypedDict, total=False):
    """Mutable state threaded through every node."""

    brief: str
    include_cost: bool
    include_diagram: bool
    requirement: RequirementSchema
    architecture: ArchitectureSchema
    cost: CostSchema
    diagram: DiagramSchema
    proposal: ProposalSchema
    error: str
    messages: Annotated[list, add_messages]


# ---------- Node wrappers ----------
#
# LangGraph expects node functions to take (state) -> partial dict.
# Each wrapper catches exceptions so one failure doesn't kill the
# whole run; the error is recorded in ``error`` and the graph still
# returns whatever was produced so far.


def _safe_run(name: str, fn, state_key: str):
    def _node(state: PipelineState) -> dict[str, Any]:
        try:
            logger.info("node %s starting", name)
            value = fn(state)
            return {state_key: value}
        except Exception as exc:  # pragma: no cover - defensive
            logger.exception("node %s failed", name)
            return {"error": f"{name}: {exc!s}"}
    _node.__name__ = f"node_{name}"
    return _node


def extract_node(state: PipelineState) -> dict[str, Any]:
    return _safe_run(
        "extract",
        lambda s: run_extractor(s["brief"]),
        "requirement",
    )(state)


def design_node(state: PipelineState) -> dict[str, Any]:
    return _safe_run(
        "design",
        lambda s: run_designer(s["requirement"]),
        "architecture",
    )(state)


def cost_node(state: PipelineState) -> dict[str, Any]:
    if not state.get("include_cost", True):
        return {}
    return _safe_run(
        "cost",
        lambda s: run_cost(s["requirement"], s["architecture"]),
        "cost",
    )(state)


def diagram_node(state: PipelineState) -> dict[str, Any]:
    if not state.get("include_diagram", True):
        return {}
    return _safe_run(
        "diagram",
        lambda s: run_diagram(s["architecture"]),
        "diagram",
    )(state)


def proposal_node(state: PipelineState) -> dict[str, Any]:
    return _safe_run(
        "proposal",
        lambda s: run_proposal(
            brief=s["brief"],
            requirement=s["requirement"],
            architecture=s["architecture"],
            cost=s.get("cost"),
            diagram=s.get("diagram"),
        ),
        "proposal",
    )(state)


def build_graph() -> Any:
    """Compile the full 5-node graph with optional cost / diagram branches."""
    g = StateGraph(PipelineState)

    g.add_node("extract", extract_node)
    g.add_node("design", design_node)
    g.add_node("cost", cost_node)
    g.add_node("diagram", diagram_node)
    g.add_node("proposal", proposal_node)

    g.add_edge(START, "extract")
    g.add_edge("extract", "design")
    g.add_edge("design", "cost")
    g.add_edge("design", "diagram")
    g.add_edge("cost", "proposal")
    g.add_edge("diagram", "proposal")
    g.add_edge("proposal", END)

    return g.compile(checkpointer=MemorySaver())


_GRAPH = None


def get_graph():
    """Memoised compiled graph so callers don't pay recompilation cost."""
    global _GRAPH
    if _GRAPH is None:
        _GRAPH = build_graph()
    return _GRAPH
