"""Diagram Generator agent.

Emits a Mermaid ``flowchart`` from a structured architecture. We don't
need an LLM for this -- Mermaid is itself a small DSL, and the
structure of the architecture is already typed.
"""
from __future__ import annotations

import re

from app.schemas.models import ArchitectureSchema, DiagramSchema


# Service-to-typical-emoji maps to a uniform lay-out (top: ingress,
# left: data, right: async / fanout, bottom: ops).
# Group labels are used as Mermaid subgraphs.
_SERVICE_GROUP = {
    "CloudFront": "ingress",
    "API Gateway HTTP API": "ingress",
    "API Gateway REST API": "ingress",
    "Cognito": "ingress",
    "WAF": "ingress",
    "Lambda": "compute",
    "EC2 m6g.large (Graviton)": "compute",
    "Fargate": "compute",
    "Step Functions": "compute",
    "SageMaker Real-time Endpoint": "compute",
    "Bedrock (Claude 3.5 Sonnet)": "compute",
    "DynamoDB": "data",
    "Aurora PostgreSQL Serverless v2": "data",
    "S3": "data",
    "Redshift Serverless": "data",
    "SQS": "async",
    "SNS": "async",
    "EventBridge": "async",
    "Kinesis Data Streams": "async",
    "Secrets Manager": "ops",
    "KMS": "ops",
    "CloudWatch": "ops",
    "Glue (ETL)": "data",
    "Athena": "data",
}

_GROUP_TITLE = {
    "ingress": "Edge / Public Surface",
    "compute": "Compute",
    "data": "Data Stores & Analytics",
    "async": "Async / Fan-out",
    "ops": "Ops & Security",
}


def _safe_id(label: str, index: int) -> tuple[str, str]:
    """Return (node_id, displayed_label) — both safe for Mermaid."""
    safe_label = re.sub(r"[^A-Za-z0-9]", "_", label)[:40] or f"node_{index}"
    return safe_label, label.replace('"', "'")


def run(architecture: ArchitectureSchema) -> DiagramSchema:
    """Render a top-down Mermaid flowchart grouped by service purpose."""
    services = architecture.services
    if not services:
        return DiagramSchema(format="mermaid", source="flowchart TD\n  Empty[No services selected]")

    # Bucket services by group, preserving order.
    buckets: dict[str, list[tuple[int, str]]] = {}
    for i, s in enumerate(services):
        group = _SERVICE_GROUP.get(s.service, "compute")
        buckets.setdefault(group, []).append((i, s.service))

    lines: list[str] = ["flowchart TD"]
    seen_ids: dict[str, str] = {}

    def nid(index: int, service: str) -> str:
        key = f"{index}::{service}"
        if key not in seen_ids:
            seen_ids[key] = f"n{index}_{_safe_id(service, index)[0]}"
        return seen_ids[key]

    first_id = None
    prev_id = None
    group_order = ["ingress", "compute", "data", "async", "ops"]
    for group in group_order:
        bucket = buckets.get(group)
        if not bucket:
            continue
        title = _GROUP_TITLE[group]
        lines.append(f"  subgraph {group} [{title}]")
        for index, service in bucket:
            node_id = nid(index, service)
            lines.append(f'    {node_id}["{service}"]')
        lines.append("  end")
        # Connect the previous group's last node into the first node
        # of this group so the top-down arrows are continuous.
        bucket_first = nid(bucket[0][0], bucket[0][1])
        if prev_id:
            lines.append(f"  {prev_id} --> {bucket_first}")
        prev_id = nid(bucket[-1][0], bucket[-1][1])
        if first_id is None:
            first_id = bucket_first

    return DiagramSchema(format="mermaid", source="\n".join(lines))
