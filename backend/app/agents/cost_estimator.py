"""Cost Estimator agent.

Conservative order-of-magnitude cost estimator. Pulls each recommended
service out of the architecture, looks it up in
``pricing_table.SERVICE_RATES``, scales by the workload's RPS-derived
volume, and produces a low/high monthly range.

Not a purchase-grade quote. Notes call out which assumptions the
buyer should sanity-check.
"""
from __future__ import annotations

import logging
from typing import Any

from pydantic import ValidationError

from app.agents.bedrock_helpers import invoke_with_tool
from app.agents.pricing_table import SERVICE_RATES, estimate_volume
from app.agents.prompts import COST_SYSTEM, cost_tool_schema
from app.schemas.models import (
    ArchitectureSchema,
    CostLineItem,
    CostSchema,
    RequirementSchema,
    ServiceDecision,
)

logger = logging.getLogger(__name__)


def _estimate_for_service(
    svc: ServiceDecision,
    volume_mult: float,
    notes: list[str],
) -> list[CostLineItem]:
    """Return one CostLineItem per billable component of a service."""
    rates = SERVICE_RATES.get(svc.service)
    if rates is None:
        notes.append(f"Unknown service {svc.service!r} -- not in pricing table; using USD 100-500 placeholder.")
        return [
            CostLineItem(
                service=svc.service,
                component="(unknown)",
                monthly_usd_low=100.0,
                monthly_usd_high=500.0,
                assumptions="no reference rate; estimate only",
            )
        ]
    out: list[CostLineItem] = []
    for component, (low, high) in rates.items():
        out.append(
            CostLineItem(
                service=svc.service,
                component=component,
                monthly_usd_low=low * volume_mult,
                monthly_usd_high=high * volume_mult,
                assumptions=f"scaled by workload volume multiplier {volume_mult}",
            )
        )
    return out


def _tune_with_model(
    requirement: RequirementSchema,
    architecture: ArchitectureSchema,
    items: list[CostLineItem],
) -> list[str]:
    """Optionally ask Claude to flag obvious off-by-orders-of-magnitude entries.

    Kept as a soft signal -- if the model returns junk we ignore it
    and stick with the deterministic table.
    """
    try:
        schema = cost_tool_schema()
        prompt = (
            "I have an estimated cost breakdown for the architecture below. "
            "Do any line items look wildly off for the described workload? "
            "Return only the list of services that warrant a manual sanity check.\n\n"
            f"Workload: {requirement.summary}\n"
            f"Latency target: {requirement.latency_target_ms} ms, "
            f"availability: {requirement.availability_target}\n\n"
            "Current breakdown:\n"
            + "\n".join(
                f"- {li.service}: USD {li.monthly_usd_low:.0f} - {li.monthly_usd_high:.0f} (component: {li.component})"
                for li in items
            )
        )
        response = invoke_with_tool(
            system=COST_SYSTEM,
            user=prompt,
            tool_name=schema["name"],
            tool_description=schema["description"],
            tool_input_schema=schema["input_schema"],
        )
        notes = response.get("notes", [])
        # Render in case the model used dict keys.
        return [str(n) for n in notes]
    except (RuntimeError, ValidationError, Exception) as exc:
        logger.debug("cost tuning skipped: %s", exc)
        return []


def run(requirement: RequirementSchema, architecture: ArchitectureSchema) -> CostSchema:
    volume_mult, volume_label = estimate_volume(requirement)
    line_items: list[CostLineItem] = []
    notes: list[str] = [f"Volume multiplier: {volume_label}"]
    for svc in architecture.services:
        line_items.extend(_estimate_for_service(svc, volume_mult, notes))

    total_low = sum(li.monthly_usd_low for li in line_items)
    total_high = sum(li.monthly_usd_high for li in line_items)

    extra = _tune_with_model(requirement, architecture, line_items)
    if extra:
        notes.extend(extra)

    return CostSchema(
        line_items=line_items,
        monthly_total_usd_low=round(total_low, 2),
        monthly_total_usd_high=round(total_high, 2),
        notes=notes,
    )
