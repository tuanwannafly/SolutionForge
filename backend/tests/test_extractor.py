"""Unit tests for the Requirements Extractor agent.

These exercise the agent against the hand-written fixtures with a
fake Claude stub so the test does not need live Bedrock access.
"""
from __future__ import annotations

import json
from typing import Any

import pytest

from app.agents import extractor
from app.agents.bedrock_helpers import invoke_with_tool
from app.schemas.models import RequirementSchema, WorkloadType
from tests.fixtures_briefs import BRIEF_FRUD_DETECTION, BRIEF_INTERNAL_TOOL, BRIEF_STREAMING_IOT


class StubBedrock:
    """Returns a deterministic schema for the fraud-detection brief and
    a generic schema for everything else."""

    def __init__(self):
        self.calls: list[dict[str, Any]] = []

    def __call__(self, **kwargs):
        self.calls.append(kwargs)
        # Parse the user message to find which brief we got
        user = kwargs["messages"][0]["content"]
        if "fraud detection" in user.lower():
            schema = {
                "summary": "Real-time fraud scoring + risk review dashboard for a Singapore bank.",
                "workload_type": WorkloadType.API_BACKEND.value,
                "functional": [
                    {"text": "Score transactions under 200ms p99", "category": "functional", "priority": "must"},
                    {"text": "Risk team review dashboard for flagged txns", "category": "functional", "priority": "must"},
                ],
                "non_functional": [
                    {"text": "Latency p99 under 200ms", "category": "non-functional", "priority": "must"},
                    {"text": "MAS-TRM retention 7 years", "category": "non-functional", "priority": "must"},
                ],
                "constraints": [
                    {"text": "Hard budget USD 25,000 / month", "category": "constraint", "priority": "must"},
                ],
                "compliance": ["mas_trm"],
                "expected_users": 50,
                "expected_rps": 2000,
                "latency_target_ms": 200,
                "availability_target": 0.999,
                "data_residency": ["Singapore"],
                "budget": {
                    "low_monthly_usd": 20000,
                    "high_monthly_usd": 25000,
                    "confidence": 0.9,
                    "raw_quote": "USD 25,000 per month",
                },
                "confidence": 0.85,
            }
            return {
                "content": [
                    {"type": "tool_use", "name": "structured_requirements", "input": schema}
                ]
            }
        # Generic fallback for other briefs.
        return {
            "content": [
                {
                    "type": "tool_use",
                    "name": "structured_requirements",
                    "input": {
                        "summary": "Internal rewrite of legacy app.",
                        "workload_type": WorkloadType.WEB_APP.value,
                        "functional": [],
                        "non_functional": [],
                        "constraints": [],
                        "compliance": ["hipaa"],
                        "expected_users": 8000,
                        "budget": {"confidence": 0.6},
                        "confidence": 0.7,
                    },
                }
            ]
        }


@pytest.fixture
def stub(monkeypatch):
    bedrock = StubBedrock()
    monkeypatch.setattr("app.agents.extractor.invoke_with_tool", bedrock)
    return bedrock


def test_extractor_fraud_detection(stub) -> None:
    out = extractor.run(BRIEF_FRUD_DETECTION)
    assert isinstance(out, RequirementSchema)
    assert out.workload_type == WorkloadType.API_BACKEND
    assert "mas_trm" in [c.value for c in out.compliance]
    assert out.latency_target_ms == 200
    assert out.budget.high_monthly_usd == 25000
    assert len(out.functional) >= 1


def test_extractor_iot(stub) -> None:
    out = extractor.run(BRIEF_STREAMING_IOT)
    assert isinstance(out, RequirementSchema)
    # generic stub returns hipaa but the brief is about IoT — at least
    # the schema validates.
    assert out.summary


def test_extractor_handles_invalid_payload(monkeypatch) -> None:
    """If the model returns something that does not validate, the
    extractor must repair rather than raise — see the retry path."""

    class BadThenGood:
        def __init__(self):
            self.n = 0

        def __call__(self, **kwargs):
            self.n += 1
            if self.n == 1:
                return {
                    "content": [
                        {
                            "type": "tool_use",
                            "name": "structured_requirements",
                            "input": {"workload_type": "this-is-not-an-enum"},
                        }
                    ]
                }
            return {
                "content": [
                    {
                        "type": "tool_use",
                        "name": "structured_requirements",
                        "input": {
                            "summary": "repaired",
                            "workload_type": WorkloadType.API_BACKEND.value,
                            "functional": [],
                            "non_functional": [],
                            "constraints": [],
                            "compliance": [],
                            "budget": {"confidence": 0.5},
                            "confidence": 0.5,
                        },
                    }
                ]
            }

    monkeypatch.setattr("app.agents.extractor.invoke_with_tool", BadThenGood())
    out = extractor.run(BRIEF_INTERNAL_TOOL)
    assert out.summary == "repaired"
