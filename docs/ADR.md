# Architecture Decision Records

These mirror the format popularized at https://adr.github.io. Each
ADR captures a single decision, its context, the chosen option, and
its consequences.

## ADR-0001: LangGraph as the orchestrator

**Status**: Accepted.

**Context**: We need to compose 5 LLM agents into a single customer-
facing workflow. Streamed progress matters: a slow Extract node
should not block the user from seeing that the Extractor is "still
thinking".

**Decision**: Use LangGraph with a ``StateGraph``. Each agent is a
small function on the graph; the graph itself is compiled and
checked-in once.

**Consequences**:
- Pros: clean state threading, per-node events, in-memory checkpointer
  for free.
- Cons: Another dependency. Pinning LangGraph versions matters.

## ADR-0002: Bedrock Titan Embeddings v2

**Status**: Accepted.

**Context**: We need an embedding model for RAG. Options: OpenAI
text-embedding-3, Cohere embed-v3 via Bedrock, Titan Embed v1/v2.

**Decision**: Titan Embed Text v2.

**Consequences**:
- Pros: Native Bedrock (no extra SDK), 1024 dims (good cosine
  behaviour), low cost.
- Cons: Slightly weaker on long technical text than Cohere v3.
  Mitigated by section-aware chunking.

## ADR-0003: Cost Estimator uses a hand-written pricing table

**Status**: Accepted.

**Context**: AWS has a Pricing API but it requires
``pricing:GetProducts`` plus pagination over thousands of SKUs.

**Decision**: Hand-write the most common service rates in
``pricing_table.SERVICE_RATES``. Use the Pricing API later for the
long tail.

**Consequences**:
- Pros: deterministic, reviewable, fast.
- Cons: out of date the moment AWS changes pricing. Documented in
  the table comments.

## ADR-0004: ECS Fargate over Lambda container

**Status**: Accepted.

**Context**: The pipeline makes 5-7 sequential LLM calls plus a
PDF render. Total latency target: 10-30 s.

**Decision**: ECS Fargate with a 2-task uvicorn deployment.

**Consequences**:
- Pros: persistent WebSocket lifecycle, simple gunicorn-style
  scaling, fewer cold starts.
- Cons: Always-on cost. Acceptable for a demo; revisit for a
  production scale-down.

## ADR-0005: Qdrant on EC2 over OpenSearch

**Status**: Accepted.

**Context**: Need a vector store that supports cosine distance,
has filterable payloads, and doesn't require a managed-service
minimum spend.

**Decision**: Qdrant 1.13 on a single EC2 instance.

**Consequences**:
- Pros: simple single-binary deployment, in-memory mode for tests.
- Cons: single point of failure. Future: ASG + snapshots.
