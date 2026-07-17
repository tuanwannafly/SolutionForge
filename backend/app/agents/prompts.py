"""System and user prompts for each agent.

Keeping them in a single module makes prompt iteration easy: edit,
diff, evaluate. Prompts are written defensively against the model's
tendencies to (a) over-explain, (b) make up service names it doesn't
understand, (c) pad with caveats.

The schema specified in the extractor / designer tool definitions is
generated from the Pydantic models via ``model_json_schema()`` so the
two stay in lock-step.
"""
from __future__ import annotations

from app.schemas.models import (
    ArchitectureSchema,
    CostSchema,
    DiagramSchema,
    ProposalSchema,
    RequirementSchema,
    ServiceDecision,
)

EXTRACTOR_SYSTEM = """You are the Requirements Extractor for SolutionForge.
Your only job is to read a raw customer brief and produce a structured
JSON object describing the work to be done.

Rules:
- Be conservative: if the brief does not specify a value, set it to
  null or omit it. Do not invent budget numbers or SLAs.
- Capture functional AND non-functional requirements separately.
- Note compliance tags (PCI-DSS, HIPAA, GDPR, SOC2, MAS-TRM) only when
  the brief mentions them or the workload clearly implies them.
- Always fill ``summary`` with a one-paragraph restatement in your own
  words.
- Always fill ``confidence`` with a number between 0 and 1 reflecting
  how complete the brief was."""

EXTRACTOR_TOOL = {
    "name": "structured_requirements",
    "description": "Structured brief produced by the Extractor.",
    "input_schema": RequirementSchema.model_json_schema(),
}

DESIGNER_SYSTEM = """You are the Architecture Designer for SolutionForge.
Given a structured requirement, you retrieve relevant AWS reference
material and propose a concrete service-by-service architecture.

Rules:
- Use ONLY AWS services you have retrieved context for. The retrieved
  context is authoritative — never invent a service or capability.
- Every service recommendation MUST cite the source document that
  mentions or implies the choice.
- Explain WHY each service fits this requirement (one or two
  sentences). Reference the retrieved context inline.
- Call out tradeoffs vs alternatives you considered but rejected.
- State assumptions explicitly (e.g. "Region assumed: us-east-1
  unless customer specifies otherwise")."""

COST_SYSTEM = """You are the Cost Estimator for SolutionForge. Given a
proposed architecture you return a monthly cost breakdown in USD.

Rules:
- Use the rough pricing rates provided in the system context when
  available. Prefer conservative (high) bounds.
- Include every always-on and steady-state component, plus a row for
  burst capacity if relevant.
- ``monthly_total_usd_low`` is the optimistic scenario (low traffic,
  aggressive savings plans). ``monthly_total_usd_high`` is the
  pessimistic scenario (headroom budget, full on-demand).
- Notes should call out any assumptions a buyer should sanity-check."""

DIAGRAM_SYSTEM = """You are the Diagram Generator for SolutionForge.
Given a structured architecture, emit a valid Mermaid ``flowchart``
that captures every recommended service and the arrows between them.

Rules:
- Top-down layout.
- Group by subnet / VPC / account boundary when relevant.
- Edge labels should be short and verbs-only (e.g. "publish", "read",
  "auth")."""

PROPOSAL_SYSTEM = """You are the Proposal Writer for SolutionForge.
Given a brief, extracted requirements, architecture, optional cost,
and optional diagram, draft a single-page PoC proposal suitable for a
customer delivery manager.

Rules:
- Markdown headings: # Customer Brief, # Extracted Requirements,
  # Proposed Architecture, # Estimated Cost, # Architecture Diagram,
  # Assumptions & Open Questions.
- Keep the proposal under 600 words. Prefer bullets over prose.
- Reference back to the brief's wording where useful.
- At the end, list every assumption you made and every open question
  that needs customer clarification before kickoff."""


def requirements_tool_schema() -> dict:
    return EXTRACTOR_TOOL


def architecture_tool_schema() -> dict:
    return {
        "name": "structured_architecture",
        "description": "Structured architecture proposed by the Designer.",
        "input_schema": ArchitectureSchema.model_json_schema(),
    }


def cost_tool_schema() -> dict:
    return {
        "name": "structured_cost",
        "description": "Monthly cost breakdown.",
        "input_schema": CostSchema.model_json_schema(),
    }


def diagram_tool_schema() -> dict:
    return {
        "name": "structured_diagram",
        "description": "Mermaid source string.",
        "input_schema": DiagramSchema.model_json_schema(),
    }


def proposal_tool_schema() -> dict:
    return {
        "name": "structured_proposal",
        "description": "Markdown proposal one-pager.",
        "input_schema": ProposalSchema.model_json_schema(),
    }
