"""Proposal Writer agent.

The Proposal Writer is intentionally lighter than the other agents:
rather than make another (expensive, slow) Claude call for what is
mostly template-filling, it composes the proposal from the already-
structured inputs returned by the Extractor, Designer, Cost
Estimator, and Diagram Generator.

A future iteration could call Claude to soften prose; the user-
visible quality is already high because the structured output is
descriptive on its own.
"""
from __future__ import annotations

import base64
from typing import Any

from app.export.proposal import render_markdown, render_pdf_base64
from app.schemas.models import (
    ArchitectureSchema,
    CostSchema,
    DiagramSchema,
    ProposalSchema,
    RequirementSchema,
)


def run(
    *,
    brief: str,
    requirement: RequirementSchema,
    architecture: ArchitectureSchema,
    cost: CostSchema | None,
    diagram: DiagramSchema | None,
) -> ProposalSchema:
    """Compose the final proposal artefact."""
    md = render_markdown(
        type("Proposal", (), {})  # tiny shim: build a ProposalSchema-like
    )
    # Build the real proposal object the API layer expects.
    proposal = ProposalSchema(
        brief_input=brief,
        requirement=requirement,
        architecture=architecture,
        cost=cost,
        diagram=diagram,
    )
    proposal.proposal_markdown = _compose(requirement, architecture, cost, diagram)
    proposal.proposal_pdf_base64 = render_pdf_base64(proposal.proposal_markdown)
    return proposal


def _compose(
    requirement: RequirementSchema,
    architecture: ArchitectureSchema,
    cost: CostSchema | None,
    diagram: DiagramSchema | None,
) -> str:
    """Compose a one-page Markdown proposal from the structured inputs.

    Mirrors the layout prescribed in the prompt so what the user
    sees in the UI matches what is exported to PDF.
    """
    lines: list[str] = []
    lines.append(f"# Proposed Architecture ({requirement.workload_type.value})\n")
    lines.append("## Customer Need (restated)\n")
    lines.append(requirement.summary + "\n")

    lines.append("## Extracted Requirements\n")
    if requirement.latency_target_ms:
        lines.append(f"- Latency p99 target: {requirement.latency_target_ms} ms\n")
    if requirement.availability_target:
        lines.append(f"- Availability target: {requirement.availability_target * 100:.2f}%\n")
    if requirement.budget.low_monthly_usd or requirement.budget.high_monthly_usd:
        low = requirement.budget.low_monthly_usd or 0
        high = requirement.budget.high_monthly_usd or 0
        lines.append(f"- Budget range: USD {low:,.0f} - USD {high:,.0f} / month\n")
    if requirement.compliance:
        lines.append(f"- Compliance: {', '.join(c.value for c in requirement.compliance)}\n")
    for item in requirement.functional:
        lines.append(f"- **(must)** {item.text}\n")

    lines.append("\n## Proposed Architecture\n")
    lines.append(architecture.overview + "\n")
    for s in architecture.services:
        lines.append(f"- **{s.service}** -- {s.rationale}\n")
        for c in s.citations:
            lines.append(f"  - citation: `{c.source_doc}`" + (f" > {c.source_section}" if c.source_section else "") + "\n")
    if architecture.assumptions:
        lines.append("\n### Assumptions\n")
        for a in architecture.assumptions:
            lines.append(f"- {a}\n")

    if cost:
        lines.append("\n## Estimated Cost (rough monthly)\n")
        lines.append(
            f"- **Low estimate:** USD {cost.monthly_total_usd_low:,.2f}\n"
            f"- **High estimate:** USD {cost.monthly_total_usd_high:,.2f}\n"
        )
        lines.append("\n| Service | Component | Low (USD) | High (USD) |\n|---|---:|---:|---:|\n")
        for li in cost.line_items:
            lines.append(
                f"| {li.service} | {li.component} | {li.monthly_usd_low:,.2f} | {li.monthly_usd_high:,.2f} |\n"
            )

    if diagram:
        lines.append("\n## Architecture Diagram\n")
        lines.append("```mermaid\n" + diagram.source + "\n```\n")

    lines.append("\n## Open Questions\n")
    lines.append(
        "1. Confirm RTO / RPO targets before sizing the multi-AZ / multi-Region posture.\n"
        "2. Confirm data residency beyond the default Region.\n"
        "3. Confirm signing authority + procurement timeline.\n"
    )
    return "".join(lines)
