"""Pipeline wiring test using a deterministic fake agent stack.

Confirms that the graph visits every node in the planned order and
that the state is correctly threaded between them.
"""
from __future__ import annotations

from typing import Any

import pytest

from app.orchestrator.graph import PipelineState, get_graph


class FakeAgents:
    def __init__(self):
        self.calls: list[str] = []

    def extract(self, brief: str) -> dict[str, Any]:
        self.calls.append(f"extract:{brief[:20]}")
        return {
            "summary": brief[:30],
            "workload_type": "web_app",
            "functional": [],
            "non_functional": [],
            "constraints": [],
            "compliance": [],
            "budget": {"confidence": 0.5},
            "confidence": 0.5,
        }

    def design(self, requirement) -> dict[str, Any]:
        self.calls.append("design")
        return {
            "overview": "test",
            "services": [
                {
                    "service": "Lambda",
                    "rationale": "small api",
                    "citations": [],
                }
            ],
            "tradeoffs": [],
            "assumptions": [],
        }

    def cost(self, requirement, architecture) -> dict[str, Any]:
        self.calls.append("cost")
        return {
            "line_items": [],
            "monthly_total_usd_low": 100.0,
            "monthly_total_usd_high": 200.0,
            "notes": [],
        }

    def diagram(self, architecture) -> dict[str, Any]:
        self.calls.append("diagram")
        return {"format": "mermaid", "source": "graph TD; A-->B"}

    def proposal(self, brief, requirement, architecture, cost, diagram) -> dict[str, Any]:
        self.calls.append("proposal")
        return {"brief_input": brief, "requirement": requirement, "architecture": architecture}


@pytest.fixture(autouse=True)
def fake_bedrock(monkeypatch):
    agents = FakeAgents()
    monkeypatch.setattr("app.orchestrator.graph.run_extractor", agents.extract)
    monkeypatch.setattr("app.orchestrator.graph.run_designer", agents.design)
    monkeypatch.setattr("app.orchestrator.graph.run_cost", agents.cost)
    monkeypatch.setattr("app.orchestrator.graph.run_diagram", agents.diagram)
    monkeypatch.setattr("app.orchestrator.graph.run_proposal", agents.proposal)
    return agents


def test_graph_full_pipeline(fake_bedrock) -> None:
    graph = get_graph()
    state_in: PipelineState = {
        "brief": "Build a hello world API",
        "include_cost": True,
        "include_diagram": True,
    }
    out = graph.invoke(state_in, config={"configurable": {"thread_id": "t1"}})
    assert "requirement" in out
    assert "architecture" in out
    assert "cost" in out
    assert "diagram" in out
    assert "proposal" in out
    assert fake_bedrock.calls[0].startswith("extract:")
    assert fake_bedrock.calls.index("design") > fake_bedrock.calls.index("extract:Build a hello world")
    assert "cost" in fake_bedrock.calls and "diagram" in fake_bedrock.calls
    assert fake_bedrock.calls[-1] == "proposal"


def test_graph_skips_optional_nodes(fake_bedrock) -> None:
    state_in: PipelineState = {
        "brief": "Test brief",
        "include_cost": False,
        "include_diagram": False,
    }
    out = get_graph().invoke(state_in, config={"configurable": {"thread_id": "t2"}})
    assert "cost" not in out
    assert "diagram" not in out
    assert "proposal" in out


@pytest.mark.asyncio
async def test_streaming_runner_emits_events(monkeypatch, fake_bedrock) -> None:
    """Verify the streaming wrapper produces a deterministic sequence
    of events when the graph is faked."""
    from app.orchestrator.streaming_runner import run_pipeline_streaming

    events = []
    async for ev in run_pipeline_streaming("hello brief", session_id="sess-1"):
        events.append(ev)

    statuses = [(e.node, e.status) for e in events]
    # Make sure all 5 nodes show up at least once.
    nodes = {n for n, _ in statuses}
    assert nodes == {"extract", "design", "cost", "diagram", "proposal", "pipeline"}
    # Final event is the pipeline-level completion.
    assert statuses[-1] == ("pipeline", "completed")
