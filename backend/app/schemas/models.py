"""Pydantic schemas shared across the pipeline.

Kept in one place so LangGraph state, API request/response, and DB
persistence all speak the same types.
"""
from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Any
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field


# ---------- Enums ----------


class WorkloadType(str, Enum):
    WEB_APP = "web_app"
    API_BACKEND = "api_backend"
    DATA_PIPELINE = "data_pipeline"
    ML_INFERENCE = "ml_inference"
    BATCH_JOB = "batch_job"
    STREAMING = "streaming"
    IOT = "iot"
    DESKTOP = "desktop"
    OTHER = "other"


class ComplianceTag(str, Enum):
    NONE = "none"
    PCI_DSS = "pci_dss"
    HIPAA = "hipaa"
    GDPR = "gdpr"
    SOC2 = "soc2"
    ISO_27001 = "iso_27001"
    MAS_TRM = "mas_trm"


# ---------- Requirements ----------


class BudgetSignal(BaseModel):
    """Budget hint extracted from the brief — preserved as a range
    because customers never give exact figures."""

    low_monthly_usd: float | None = Field(default=None, ge=0)
    high_monthly_usd: float | None = Field(default=None, ge=0)
    confidence: float = Field(default=0.5, ge=0.0, le=1.0)
    raw_quote: str | None = None


class ExtractedRequirement(BaseModel):
    text: str
    category: str = Field(description="functional | non-functional | constraint")
    priority: str = Field(default="must", description="must | should | could")


class RequirementSchema(BaseModel):
    """Structured brief produced by the Requirements Extractor."""

    summary: str = Field(description="One-paragraph restatement of the brief.")
    workload_type: WorkloadType = WorkloadType.OTHER
    functional: list[ExtractedRequirement] = Field(default_factory=list)
    non_functional: list[ExtractedRequirement] = Field(default_factory=list)
    constraints: list[ExtractedRequirement] = Field(default_factory=list)
    compliance: list[ComplianceTag] = Field(default_factory=list)
    expected_users: int | None = Field(default=None, ge=0)
    expected_rps: int | None = Field(default=None, ge=0)
    latency_target_ms: int | None = Field(default=None, ge=0)
    availability_target: float | None = Field(default=None, ge=0.0, le=1.0)
    data_residency: list[str] = Field(default_factory=list)
    budget: BudgetSignal = Field(default_factory=BudgetSignal)
    confidence: float = Field(
        default=0.6, ge=0.0, le=1.0,
        description="Model's self-reported confidence in the parse.",
    )


# ---------- Architecture ----------


class Citation(BaseModel):
    """Pointer from a service recommendation back to the source chunk."""

    source_doc: str
    source_section: str | None = None
    snippet: str


class ServiceDecision(BaseModel):
    """A single recommended AWS service within the proposed architecture."""

    service: str
    rationale: str
    citations: list[Citation] = Field(default_factory=list)


class ArchitectureSchema(BaseModel):
    """Architecture proposed by the Architecture Designer."""

    overview: str
    services: list[ServiceDecision]
    tradeoffs: list[str] = Field(default_factory=list)
    assumptions: list[str] = Field(default_factory=list)


# ---------- Cost ----------


class CostLineItem(BaseModel):
    service: str
    component: str
    monthly_usd_low: float
    monthly_usd_high: float
    assumptions: str = ""


class CostSchema(BaseModel):
    line_items: list[CostLineItem]
    monthly_total_usd_low: float
    monthly_total_usd_high: float
    notes: list[str] = Field(default_factory=list)


# ---------- Diagram ----------


class DiagramSchema(BaseModel):
    format: str = "mermaid"
    source: str


# ---------- Proposal (top-level output) ----------


class ProposalSchema(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    id: UUID = Field(default_factory=uuid4)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    brief_input: str
    requirement: RequirementSchema
    architecture: ArchitectureSchema
    cost: CostSchema | None = None
    diagram: DiagramSchema | None = None
    proposal_markdown: str | None = None
    proposal_pdf_base64: str | None = None


# ---------- API ----------


class BriefRequest(BaseModel):
    brief: str = Field(min_length=10)
    brief_pdf_base64: str | None = None


class ExtractResponse(BaseModel):
    requirement: RequirementSchema


class GenerateProposalRequest(BaseModel):
    brief: str = Field(min_length=10)
    brief_pdf_base64: str | None = None
    include_cost: bool = True
    include_diagram: bool = True


class GenerateProposalResponse(BaseModel):
    proposal: ProposalSchema


# ---------- Agent streaming events ----------


class AgentEvent(BaseModel):
    """Streaming event emitted by the orchestrator over WebSocket."""

    session_id: str
    node: str
    status: str  # "started" | "completed" | "error"
    progress: float = 0.0
    payload: dict[str, Any] | None = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)
