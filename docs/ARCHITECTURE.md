# SolutionForge Architecture

## Goal

Turn a free-text customer brief into a structured requirement set, a
service-by-service cloud architecture, a Mermaid diagram, a monthly
cost estimate, and a one-page Markdown proposal -- all grounded in
the AWS Well-Architected reference material. The pipeline is exposed
through a FastAPI backend, a Next.js dashboard, and a deployable
AWS target (ECS Fargate + RDS Aurora + EC2-hosted Qdrant + S3
+ CloudFront frontend).

## Pipeline topology

```
             Brief (text or PDF)
                 |
                 v
        +------------------+
        |   Extractor      |  Bedrock + Claude 3.5 Sonnet
        | (function-call)  |  -> RequirementSchema
        +--------+---------+
                 |
                 v
        +------------------+
        |   Designer       |  RAG: Qdrant (top-k chunks)
        | (function-call)  |  -> ArchitectureSchema
        +----+--------+----+
             |        |
             v        v
   +-----------+  +-----------+
   |   Cost    |  |  Diagram  |
   | Estimator |  | Generator |
   +-----+-----+  +-----+-----+
         |              |
         +------+-------+
                v
        +------------------+
        | Proposal Writer  |  Markdown + PDF (WeasyPrint)
        +------------------+
                |
                v
        WebSocket stream + REST fallback
```

Each node is a small Python function. The graph is compiled once at
import time via ``app.orchestrator.graph.build_graph``. State is a
``PipelineState`` TypedDict; nodes return partial updates which
LangGraph merges.

## Why LangGraph?

- Replaces handwritten orchestration with a DAG whose checkpoint +
  replay is for free.
- Lets us swap execution semantics (sync, async, batch) without
  changing the node code.
- Streams per-node events out of the box, which is what the WebSocket
  needs.

## Why function-calling instead of free-text JSON?

For the two typed agents (Extractor, Designer, Cost Estimator) we ask
Claude for a structured tool call. That gives us parseable payloads
that we can validate directly with Pydantic. The Proposal Writer is
the exception: it's template-filling on already-structured inputs,
so we skip a second LLM call.

## RAG details

- **Embeddings**: Amazon Titan Embeddings v2 on Bedrock. 1024
  dimensions, cosine distance.
- **Vector store**: Qdrant 1.13, single ``aws_reference`` collection.
  We picked Qdrant because it has a clean in-memory mode for tests
  and a single-binary deployment path that fits in the EC2 launch
  template.
- **Chunking**: recursive character splitter, 800 chars per chunk,
  120 char overlap, with section-aware boundaries so each chunk
  carries its heading.
- **Citations**: the retriever embeds the source name and section in
  each chunk payload so the designer can echo them back to the
  caller.

## Streaming

``app.orchestrator.streaming_runner.run_pipeline_streaming``
yields ``AgentEvent``s as the graph runs. The frontend opens a
WebSocket and renders each node as a pill that flips from neutral to
green when its ``completed`` event arrives.

## Deployment

See ``infra/terraform``. High level:

- VPC + 2 AZs.
- ECS Fargate for the backend (2 tasks, ALB in front, autoscaling
  off by default).
- Aurora Postgres for session state.
- EC2 launch template running the official Qdrant container; the
  ALB ECS task role has IAM permission to talk only to that EC2
  instance.
- Secrets Manager holds DB password and Qdrant API key. Task
  definition reads them via SSM Parameter Store under ``/solutionforge/*``.
- S3 + CloudFront for the Next.js static export.

## Why ECS Fargate and not Lambda container?

The Designer node fans out 6 RAG lookups + a Claude Sonnet call
(2-4 s). Step Functions' Lambda retry machinery can't elegantly
stream progress back to the UI. ECS Fargate + uvicorn keeps the
codebase straightforward and the WebSocket lifecycle simple. We
will revisit Lambda container in v2 once we add per-tenant
quotas.

## AI-assisted vs hand-written

See ``AI_USAGE.md`` for the split. Short version: AI assisted with
prompt drafting and boilerplate; everything architectural (graph
topology, service selection rules, deployment target, pricing
table) is hand-written.
