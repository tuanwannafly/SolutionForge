# AI Usage Disclosure

This repository uses AI (Claude, Anthropic) as a coding assistant. The
intent of this document is to make that split transparent to reviewers
and to align git history with the authorship story told in interviews.

## Where AI was used

- **Boilerplate scaffolding** for FastAPI / Next.js / LangGraph wiring
  (file structure, import statements, type stubs).
- **Prompt drafting** for each Bedrock-backed agent — the prompts were
  iterated on with the model and then hand-edited, unit-tested, and
  pinned with examples.
- **Test fixture generation** for the agent unit tests — the fixtures
  themselves (customer briefs, expected schemas) are hand-written.
- **Docs drafting** (this README, ARCHITECTURE.md) — the AI produced
  the first pass; final wording was edited by the author.

## Where AI was **not** used

- **Architecture decisions** — service selection, graph topology, RAG
  chunking strategy, deployment target, CI/CD layout.
- **Debugging** — all runtime bugs (Bedrock throttling, Qdrant payload
  field mismatch, WebSocket lifecycle) were investigated by reading the
  logs, reproducing locally, and fixing by hand.
- **Schema design** for the Requirements Extractor output — the
  `RequirementSchema` field-by-field layout, especially which signals
  the agent must emit (budget hint, latency target, regulatory tag),
  was hand-designed around how Solution Architects actually brief.
- **Cost lookups** — the AWS pricing tables are deliberately hard-coded
  for the major services; the API wrapper is a thin shell so reviewers
  can audit the numbers.
- **Deployment configuration** — ECS vs Lambda-container, IAM policy,
  Secrets Manager mapping, Terraform choices were authored manually.

## Commit message convention

Every commit that meaningfully involved AI assistance carries an
explicit footer:

```
AI-assisted: <what the model produced>
Manual:      <what the author wrote/edited/fixed>
```

Pure mechanical commits (config bumps, typo fixes) omit the trailer.
See `solutionforge-sprint-plan.md` for the full convention rationale.
