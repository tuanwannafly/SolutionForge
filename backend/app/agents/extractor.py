"""Requirements Extractor agent.

Reads a free-text brief and produces a ``RequirementSchema``. Uses a
Bedrock tool call so the response is forced into the Pydantic schema
and validated on receipt.
"""
from __future__ import annotations

import logging
from typing import Any

from pydantic import ValidationError

from app.agents.bedrock_helpers import invoke_with_tool
from app.agents.prompts import EXTRACTOR_SYSTEM, requirements_tool_schema
from app.schemas.models import RequirementSchema

logger = logging.getLogger(__name__)


def run(brief: str, *, extra_user_notes: str | None = None) -> RequirementSchema:
    """Run the Extractor and return a validated ``RequirementSchema``."""
    schema = requirements_tool_schema()

    user = brief.strip()
    if extra_user_notes:
        user = f"{user}\n\nAdditional notes from operator:\n{extra_user_notes}"

    raw: dict[str, Any] = invoke_with_tool(
        system=EXTRACTOR_SYSTEM,
        user=user,
        tool_name=schema["name"],
        tool_description=schema["description"],
        tool_input_schema=schema["input_schema"],
    )

    try:
        return RequirementSchema.model_validate(raw)
    except ValidationError as exc:
        logger.warning("extractor returned invalid schema, retrying once: %s", exc)
        # Single repair attempt: ask Claude to fix the schema explicitly.
        from app.agents.bedrock_helpers import invoke_with_tool
        repaired = invoke_with_tool(
            system=EXTRACTOR_SYSTEM,
            user=(
                "Your previous response did not validate. Fix the following JSON to "
                "satisfy the schema:\n\n" + str(raw)
            ),
            tool_name=schema["name"],
            tool_description=schema["description"],
            tool_input_schema=schema["input_schema"],
        )
        return RequirementSchema.model_validate(repaired)
