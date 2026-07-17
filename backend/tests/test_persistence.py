"""Persistence layer tests -- use SQLite in-memory so we don't need
Postgres for the unit test."""
from __future__ import annotations

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db import persistence, session as db_session
from app.schemas.models import (
    ArchitectureSchema,
    CostSchema,
    DiagramSchema,
    ProposalSchema,
    RequirementSchema,
    ServiceDecision,
    WorkloadType,
    Citation,
    CostLineItem,
)


@pytest.fixture(autouse=True)
def _in_memory_db(monkeypatch):
    """Swap the global engine for an in-memory SQLite one."""
    engine = create_engine("sqlite:///:memory:", future=True)
    sessionmaker_local = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
    monkeypatch.setattr(db_session, "_get_engine", lambda: engine)
    monkeypatch.setattr(db_session, "_SessionLocal", sessionmaker_local)
    db_session.Base.metadata.create_all(bind=engine)
    yield


def test_persist_and_fetch():
    req = RequirementSchema(
        summary="summary",
        workload_type=WorkloadType.WEB_APP,
        functional=[],
        non_functional=[],
        constraints=[],
        compliance=[],
        budget={"confidence": 0.5},
        confidence=0.5,
    )
    arch = ArchitectureSchema(
        overview="o",
        services=[ServiceDecision(service="Lambda", rationale="r", citations=[])],
    )
    cost = CostSchema(
        line_items=[CostLineItem(service="Lambda", component="req", monthly_usd_low=1, monthly_usd_high=2)],
        monthly_total_usd_low=1.0,
        monthly_total_usd_high=2.0,
        notes=[],
    )
    diagram = DiagramSchema(format="mermaid", source="graph TD; A")
    proposal = ProposalSchema(
        brief_input="hi",
        requirement=req,
        architecture=arch,
        cost=cost,
        diagram=diagram,
        proposal_markdown="# Markdown",
        proposal_pdf_base64="",
    )

    sid = persistence.persist_pipeline_result(
        brief="hi", requirement=req, architecture=arch, cost=cost, diagram=diagram, proposal=proposal
    )
    assert sid
    fetched = persistence.fetch_session(sid)
    assert fetched is not None
    assert fetched["brief_text"] == "hi"
    assert fetched["proposal_markdown"] == "# Markdown"
    assert fetched["requirement"]["summary"] == "summary"
    assert fetched["cost"]["monthly_total_usd_low"] == 1.0


def test_list_sessions_returns_recent_first():
    for i in range(3):
        req = RequirementSchema(
            summary=f"s{i}",
            workload_type=WorkloadType.WEB_APP,
            functional=[],
            non_functional=[],
            constraints=[],
            compliance=[],
            budget={"confidence": 0.5},
            confidence=0.5,
        )
        arch = ArchitectureSchema(overview="o", services=[])
        persistence.persist_pipeline_result(
            brief=f"brief-{i}",
            requirement=req,
            architecture=arch,
            cost=None,
            diagram=None,
            proposal=ProposalSchema(
                brief_input=f"brief-{i}",
                requirement=req,
                architecture=arch,
            ),
        )
    items = persistence.list_sessions(limit=10)
    assert len(items) == 3


def test_fetch_unknown_session_returns_none():
    assert persistence.fetch_session("nonexistent-uuid") is None
