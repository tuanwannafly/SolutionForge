"""Reusable Bedrock -> JSON helpers used by every agent.

An agent invokes Claude with a system prompt + a user message, then
extracts either:
- a structured tool-call payload (preferred for typed schemas), or
- a free-form JSON block from the assistant text (fallback).

``extract_json`` is the safety net that runs when no tool call is
emitted.
"""
from __future__ import annotations

import json
import logging
from typing import Any

from app.rag.bedrock_client import invoke_claude

logger = logging.getLogger(__name__)


def invoke_with_tool(
    *,
    system: str,
    user: str,
    tool_name: str,
    tool_description: str,
    tool_input_schema: dict[str, Any],
    max_tokens: int | None = None,
) -> dict[str, Any]:
    """Call Claude with a single tool definition and return the parsed
    tool-use input. Raises if no tool call was returned.
    """
    body = invoke_claude(
        system=system,
        messages=[{"role": "user", "content": user}],
        tools=[
            {
                "name": tool_name,
                "description": tool_description,
                "input_schema": tool_input_schema,
            }
        ],
        tool_choice={"type": "tool", "name": tool_name},
        max_tokens=max_tokens,
    )

    for block in body.get("content", []):
        if block.get("type") == "tool_use" and block.get("name") == tool_name:
            return block.get("input") or {}

    raise RuntimeError(
        f"Claude did not invoke tool {tool_name!r}; got content blocks: "
        f"{[b.get('type') for b in body.get('content', [])]}"
    )


def extract_json(*, system: str, user: str, max_tokens: int | None = None) -> dict[str, Any]:
    """Fall back to asking Claude for raw JSON, then parse.

    Some agents (especially when the schema is small) prefer this to a
    tool call because it preserves the model's free reasoning block.
    """
    body = invoke_claude(
        system=system,
        messages=[
            {
                "role": "user",
                "content": user + "\n\nReturn your response as a JSON object only — no prose.",
            }
        ],
        max_tokens=max_tokens,
    )
    text = "".join(b.get("text", "") for b in body.get("content", []))
    start = text.find("{")
    end = text.rfind("}")
    if start == -1 or end == -1:
        raise RuntimeError(f"Could not locate JSON in model output: {text[:200]!r}")
    return json.loads(text[start : end + 1])
