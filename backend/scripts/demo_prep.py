"""End-to-end smoke test that does not require live Bedrock.

Useful for demo prep -- run after every dependency change to confirm
the pipeline still composes correctly. Skips tests that need real
AWS credentials; everything else is exercised.
"""
from __future__ import annotations

import json
import sys

from app.agents.diagram_generator import run as run_diagram
from app.agents.cost_estimator import run as run_cost
from app.agents.extractor import run as run_extractor
from app.agents.designer import run as run_designer
from app.agents.proposal_writer import run as run_proposal
from app.export.proposal import render_markdown
from app.orchestrator.graph import build_graph
from app.rag.vectorstore import retrieve
from app.schemas.models import (
    ArchitectureSchema,
    Citation,
    RequirementSchema,
    ServiceDecision,
    WorkloadType,
)

FAKE_REQUIREMENT = RequirementSchema(
    summary="Real-time fraud scoring + risk review dashboard for a regional bank in Singapore.",
    workload_type=WorkloadType.API_BACKEND,
    functional=[
        {
            "text": "Score transactions under 200ms p99",
            "category": "functional",
            "priority": "must",
        },
        {
            "text": "Risk team review dashboard for flagged transactions",
            "category": "functional",
            "priority": "must",
        },
    ],
    non_functional=[
        {"text": "Latency p99 under 200ms", "category": "non-functional", "priority": "must"},
    ],
    constraints=[
        {"text": "Budget USD 25,000 / month", "category": "constraint", "priority": "must"},
    ],
    compliance=["mas_trm"],
    expected_rps=2000,
    latency_target_ms=200,
    availability_target=0.999,
    budget={
        "low_monthly_usd": 20000,
        "high_monthly_usd": 25000,
        "confidence": 0.9,
    },
    confidence=0.85,
)

FAKE_ARCHITECTURE = ArchitectureSchema(
    overview="Public traffic -> API Gateway -> Lambda scoring -> Aurora primary + DynamoDB cache. S3 cold archive. CloudWatch observability.",
    services=[
        ServiceDecision(
            service="API Gateway HTTP API",
            rationale="Throttles public traffic; JWT via Cognito.",
            citations=[Citation(source_doc="wa-serverless-lens.md", snippet="HTTP API for REST endpoints")],
        ),
        ServiceDecision(
            service="Lambda",
            rationale="Score transactions in <200ms with managed scaling.",
            citations=[Citation(source_doc="wa-performance.md", snippet="Lambda for bursty API compute")],
        ),
        ServiceDecision(
            service="Aurora PostgreSQL Serverless v2",
            rationale="Primary OLTP for transactions.",
            citations=[Citation(source_doc="wa-performance.md", snippet="Aurora Serverless for variable load")],
        ),
        ServiceDecision(
            service="DynamoDB",
            rationale="Risk-scoring cache.",
            citations=[],
        ),
        ServiceDecision(
            service="S3",
            rationale="7-year MAS-TRM cold archive via lifecycle policy.",
            citations=[],
        ),
        ServiceDecision(
            service="CloudWatch",
            rationale="Composite p99 alarms.",
            citations=[],
        ),
    ],
    tradeoffs=["Lambda cold starts -> consider Provisioned Concurrency if p99 budget tight."],
    assumptions=["Region assumed us-east-1; customer can change at deploy time."],
)


def main() -> None:
    print("1) extractor (stubbed)")
    req = FAKE_REQUIREMENT
    print(f"   summary={req.summary[:60]}...")
    print(f"   compliance={[c.value for c in req.compliance]} budget={req.budget.high_monthly_usd}")

    print("2) designer (stubbed)")
    arch = FAKE_ARCHITECTURE
    print(f"   services={len(arch.services)} citations={sum(len(s.citations) for s in arch.services)}")

    print("3) cost estimator")
    cost = run_cost(req, arch)
    print(f"   total low/high = USD {cost.monthly_total_usd_low:.2f} / USD {cost.monthly_total_usd_high:.2f}")
    print(f"   line items = {len(cost.line_items)}")

    print("4) diagram generator")
    diagram = run_diagram(arch)
    print(f"   format={diagram.format} source_chars={len(diagram.source)}")

    print("5) proposal writer")
    proposal = run_proposal(
        brief="We are a regional bank in Singapore...",
        requirement=req,
        architecture=arch,
        cost=cost,
        diagram=diagram,
    )
    print(f"   markdown_chars={len(proposal.proposal_markdown or '')}")
    print(f"   pdf_bytes={(len(proposal.proposal_pdf_base64 or '') * 3) // 4}")

    print("6) markdown render (HTML)")
    html = render_markdown(proposal)
    print(f"   html_chars={len(html)}")

    print("7) graph compile")
    graph = build_graph()
    print(f"   nodes={len(graph.nodes)}")

    print("8) RAG retrieve (may be empty if not ingested)")
    try:
        hits = retrieve("serverless event processing", top_k=3)
        print(f"   hits={len(hits)} top_score={hits[0]['score'] if hits else None}")
    except Exception as exc:
        print(f"   qdrant unreachable: {exc}")

    print()
    print("DEMO READY")


if __name__ == "__main__":
    main()
