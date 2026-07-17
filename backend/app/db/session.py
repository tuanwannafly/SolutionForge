"""SQLAlchemy database layer.

Tracks proposal sessions + agent outputs so the UI can resume a
recent run from history and so analytics can show how often the
Designer cites each reference chunk.
"""
from __future__ import annotations

import json
from contextlib import contextmanager
from datetime import datetime
from typing import Iterator
from uuid import UUID, uuid4

from sqlalchemy import (
    JSON,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    create_engine,
)
from sqlalchemy.orm import DeclarativeBase, Session, relationship, sessionmaker

from app.config import get_settings


class Base(DeclarativeBase):
    pass


class ProposalSession(Base):
    __tablename__ = "proposal_sessions"

    id: UUID = Column(String(36), primary_key=True, default=lambda: str(uuid4()))
    brief_text: str = Column(Text, nullable=False)
    created_at: datetime = Column(DateTime, default=datetime.utcnow, nullable=False)
    completed_at: datetime | None = Column(DateTime, nullable=True)
    status: str = Column(String(32), default="running", nullable=False)

    requirement = relationship("RequirementRow", back_populates="session", uselist=False)
    architecture = relationship("ArchitectureRow", back_populates="session", uselist=False)
    proposal_markdown: str | None = Column(Text, nullable=True)
    proposal_pdf_base64: str | None = Column(Text, nullable=True)
    cost_json: dict | None = Column(JSON, nullable=True)
    diagram_json: dict | None = Column(JSON, nullable=True)


class RequirementRow(Base):
    __tablename__ = "requirements"
    id: int = Column(Integer, primary_key=True, autoincrement=True)
    session_id: str = Column(String(36), ForeignKey("proposal_sessions.id"), unique=True)
    workload_type: str = Column(String(64))
    summary: str = Column(Text)
    raw_json: dict = Column(JSON)
    session = relationship("ProposalSession", back_populates="requirement")


class ArchitectureRow(Base):
    __tablename__ = "architectures"
    id: int = Column(Integer, primary_key=True, autoincrement=True)
    session_id: str = Column(String(36), ForeignKey("proposal_sessions.id"), unique=True)
    overview: str = Column(Text)
    raw_json: dict = Column(JSON)
    session = relationship("ProposalSession", back_populates="architecture")


_engine = None
_SessionLocal: sessionmaker | None = None


def _get_engine():
    global _engine
    if _engine is None:
        _engine = create_engine(get_settings().database_url, future=True)
    return _engine


def init_db() -> None:
    Base.metadata.create_all(bind=_get_engine())


@contextmanager
def session_scope() -> Iterator[Session]:
    """Context-managed session scope. Commits on success, rolls back on error."""
    global _SessionLocal
    if _SessionLocal is None:
        _SessionLocal = sessionmaker(bind=_get_engine(), autoflush=False, expire_on_commit=False)
    session = _SessionLocal()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()

def record_session(session: Session, *, brief: str) -> ProposalSession:
    row = ProposalSession(id=str(uuid4()), brief_text=brief, status="running")
    session.add(row)
    session.flush()
    return row


def record_requirement(session: Session, *, session_id: str, raw: dict, summary: str, workload_type: str) -> None:
    row = RequirementRow(
        session_id=session_id,
        workload_type=workload_type,
        summary=summary,
        raw_json=raw,
    )
    session.add(row)


def record_architecture(session: Session, *, session_id: str, raw: dict, overview: str) -> None:
    row = ArchitectureRow(
        session_id=session_id,
        overview=overview,
        raw_json=raw,
    )
    session.add(row)


def finalise_session(session: Session, *, session_id: str, status: str = "completed") -> None:
    row = session.get(ProposalSession, session_id)
    if row:
        row.status = status
        row.completed_at = datetime.utcnow()
