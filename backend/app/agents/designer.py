"""Architecture Designer agent (RAG-grounded).

Pulls the top-k reference chunks, builds a prompt that quotes them,
and asks the model to propose a service-by-service architecture with
explicit citations.
"""
from __future__ import annotations

import logging
from typing import Any

from pydantic import ValidationError

from app.agents.bedrock_helpers import invoke_with_tool
from app.agents.prompts import (
    DESIGNER_SYSTEM,
    architecture_tool_schema,
)
from app.rag.retriever import ReferenceRetriever
from app.schemas.models import ArchitectureSchema, RequirementSchema

logger = logging.getLogger(__name__)


def run(requirement: RequirementSchema, *, top_k: int = 6) -> ArchitectureSchema:
    """Propose an architecture grounded in the AWS reference corpus."""
    query = (
        f"{requirement.summary}\n"
        f"Workload type: {requirement.workload_type.value}\n"
        f"Compliance: {', '.join(c.value for c in requirement.compliance) or 'none'}\n"
        f"Latency target: {requirement.latency_target_ms or 'unspecified'} ms\n"
        f"Availability target: {requirement.availability_target or 'unspecified'}\n"
    )
    retriever = ReferenceRetriever()
    hits = retriever.get_relevant(query, k=top_k)
    context = retriever.format_for_prompt(hits) if hits else "(no reference context)"

    schema = architecture_tool_schema()
    user = (
        f"Structured requirement:\n{requirement.model_dump_json(indent=2)}\n\n"
        f"Retrieved AWS reference material (verbatim, with source headers):\n"
        f"{context}\n\n"
        f"Propose an architecture grounded in the retrieved context only."
    )

    try:
        raw: dict[str, Any] = invoke_with_tool(
            system=DESIGNER_SYSTEM,
            user=user,
            tool_name=schema["name"],
            tool_description=schema["description"],
            tool_input_schema=schema["input_schema"],
        )
        return ArchitectureSchema.model_validate(raw)
    except ValidationError as exc:
        logger.warning("designer returned invalid schema, retrying once: %s", exc)
        repaired = invoke_with_tool(
            system=DESIGNER_SYSTEM,
            user=(
                "Your previous response did not validate. Fix the following JSON:\n\n"
                f"{raw}"
            ),
            tool_name=schema["name"],
            tool_description=schema["description"],
            tool_input_schema=schema["input_schema"],
        )
        return ArchitectureSchema.model_validate(repaired)
