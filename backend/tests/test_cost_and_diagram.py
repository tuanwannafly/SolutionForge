"""Cost estimator + diagram generator tests."""
from __future__ import annotations

from app.agents.cost_estimator import run as run_cost
from app.agents.diagram_generator import run as run_diagram
from app.agents.pricing_table import estimate_volume
from app.schemas.models import (
    ArchitectureSchema,
    Citation,
    RequirementSchema,
    ServiceDecision,
    WorkloadType,
)


def req(*, rps: int | None = None) -> RequirementSchema:
    return RequirementSchema(
        summary="test workload",
        workload_type=WorkloadType.API_BACKEND,
        expected_rps=rps,
        budget={"confidence": 0.5},
        confidence=0.5,
    )


def arch(*services: str) -> ArchitectureSchema:
    return ArchitectureSchema(
        overview="test",
        services=[
            ServiceDecision(
                service=s,
                rationale="because",
                citations=[Citation(source_doc="wa-test.md", snippet="...")],
            )
            for s in services
        ],
    )


def test_volume_classes() -> None:
    assert estimate_volume(req(rps=0))[0] == 0.10
    assert estimate_volume(req(rps=20))[0] == 0.50
    assert estimate_volume(req(rps=200))[0] == 1.0
    assert estimate_volume(req(rps=2000))[0] == 4.0
    assert estimate_volume(req(rps=99999))[0] == 2.0


def test_cost_estimator_handles_unknown_service() -> None:
    cost = run_cost(req(rps=100), arch("BrandNewService"))
    assert cost.monthly_total_usd_high > 0
    assert any("BrandNewService" in (n) for n in cost.notes) or any(
        li.service == "BrandNewService" for li in cost.line_items
    )


def test_cost_estimator_scales_with_volume() -> None:
    small = run_cost(req(rps=10), arch("Lambda", "DynamoDB"))
    large = run_cost(req(rps=2000), arch("Lambda", "DynamoDB"))
    assert large.monthly_total_usd_low > small.monthly_total_usd_low


def test_diagram_groups_services() -> None:
    a = arch("CloudFront", "API Gateway HTTP API", "Lambda", "DynamoDB", "SQS", "CloudWatch")
    diagram = run_diagram(a)
    assert diagram.format == "mermaid"
    assert "flowchart TD" in diagram.source
    assert "subgraph ingress" in diagram.source
    assert "CloudFront" in diagram.source
    assert "Lambda" in diagram.source


def test_diagram_handles_empty() -> None:
    diagram = run_diagram(ArchitectureSchema(overview="x", services=[]))
    assert diagram.format == "mermaid"
    assert "No services" in diagram.source
