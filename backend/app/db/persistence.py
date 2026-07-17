"""Persist a PipelineState to Postgres.

Called by the FastAPI / WebSocket entry points after the graph
finishes. Designed so the schema lives in Postgres but the agent
modules stay unaware of it -- keeps the agent code clean.
"""
from __future__ import annotations

import logging
from typing import Any

from app.db.session import (
    ProposalSession,
    finalise_session,
    record_architecture,
    record_requirement,
    record_session,
    session_scope,
)
from app.schemas.models import (
    ArchitectureSchema,
    CostSchema,
    DiagramSchema,
    ProposalSchema,
    RequirementSchema,
)

logger = logging.getLogger(__name__)


def persist_pipeline_result(
    *,
    brief: str,
    requirement: RequirementSchema,
    architecture: ArchitectureSchema,
    cost: CostSchema | None,
    diagram: DiagramSchema | None,
    proposal: ProposalSchema,
    status: str = "completed",
) -> str:
    """Persist a finished pipeline run; return the session id."""
    with session_scope() as db:
        row = record_session(db, brief=brief)
        sid = row.id

        record_requirement(
            db,
            session_id=sid,
            raw=requirement.model_dump(mode="json"),
            summary=requirement.summary,
            workload_type=requirement.workload_type.value,
        )
        record_architecture(
            db,
            session_id=sid,
            raw=architecture.model_dump(mode="json"),
            overview=architecture.overview,
        )
        # Cost / diagram persistence added in a follow-up.
        # Proposal markdown / pdf stored on ProposalSession as JSONB.
        row.proposal_markdown = proposal.proposal_markdown
        row.proposal_pdf_base64 = proposal.proposal_pdf_base64
        if cost is not None:
            row.cost_json = cost.model_dump(mode="json")
        if diagram is not None:
            row.diagram_json = diagram.model_dump(mode="json")
        finalise_session(db, session_id=sid, status=status)
        logger.info("persisted pipeline result session=%s", sid)
        return sid


def list_sessions(limit: int = 25) -> list[dict[str, Any]]:
    """Return the most recent N sessions, oldest last."""
    with session_scope() as db:
        rows = (
            db.query(ProposalSession)
            .order_by(ProposalSession.created_at.desc())
            .limit(limit)
            .all()
        )
        return [
            {
                "id": r.id,
                "brief_excerpt": (r.brief_text or "")[:200],
                "created_at": r.created_at.isoformat() if r.created_at else None,
                "status": r.status,
            }
            for r in rows
        ]


def fetch_session(session_id: str) -> dict[str, Any] | None:
    """Return a single session + its nested requirement / architecture
    rows, or None if no such session."""
    with session_scope() as db:
        row: ProposalSession | None = db.get(ProposalSession, session_id)
        if row is None:
            return None
        return {
            "id": row.id,
            "brief_text": row.brief_text,
            "created_at": row.created_at.isoformat() if row.created_at else None,
            "completed_at": row.completed_at.isoformat() if row.completed_at else None,
            "status": row.status,
            "requirement": row.requirement.raw_json if row.requirement else None,
            "architecture": row.architecture.raw_json if row.architecture else None,
            "cost": getattr(row, "cost_json", None),
            "diagram": getattr(row, "diagram_json", None),
            "proposal_markdown": row.proposal_markdown,
            "proposal_pdf_base64": row.proposal_pdf_base64,
        }
