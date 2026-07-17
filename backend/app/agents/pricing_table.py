"""Reference pricing table.

These are conservative, order-of-magnitude defaults used when the
AWS Pricing API is not available (e.g. local dev without AWS
credentials, or when a service is too new / niche to appear in the
public pricing catalogue).

Each line item has a low and high monthly USD figure reflecting the
recommended conservative-to-headroom range.

The numbers here were written by hand from the AWS pricing pages
captured during sprint 4; see ``ARCHITECTURE.md`` for the source
links and the assumptions behind the ranges.
"""

# Service rates are expressed as (low_usd, high_usd) PER MONTH at
# typical low and typical steady traffic. Multipliers in
# ``cost_estimator`` adjust these based on the requirement.

SERVICE_RATES: dict[str, dict[str, tuple[float, float]]] = {
    "Lambda": {
        "compute_requests": (5.0, 80.0),
        "compute_duration_gb_s": (3.0, 60.0),
    },
    "API Gateway HTTP API": {
        "requests": (1.0, 25.0),
    },
    "API Gateway REST API": {
        "requests": (3.5, 75.0),
        "data_transfer": (5.0, 40.0),
    },
    "DynamoDB": {
        "on_demand_reads_writes": (5.0, 200.0),
        "storage": (1.0, 50.0),
    },
    "Aurora PostgreSQL Serverless v2": {
        "acu_hours": (90.0, 540.0),
        "storage": (10.0, 100.0),
        "backup": (5.0, 40.0),
    },
    "S3": {
        "standard_storage": (2.0, 100.0),
        "requests": (1.0, 25.0),
    },
    "SQS": {
        "requests": (0.4, 20.0),
    },
    "SNS": {
        "publishes": (0.5, 25.0),
    },
    "EventBridge": {
        "events": (1.0, 50.0),
    },
    "CloudWatch": {
        "metrics": (3.0, 50.0),
        "logs": (5.0, 80.0),
        "dashboards": (3.0, 30.0),
    },
    "Kinesis Data Streams": {
        "shard_hours": (15.0, 200.0),
        "put_payload_units": (5.0, 80.0),
    },
    "Step Functions": {
        "state_transitions": (0.5, 30.0),
    },
    "Cognito": {
        "monthly_active_users": (0.0, 25.0),
    },
    "WAF": {
        "web_acl": (5.0, 25.0),
        "requests": (2.0, 50.0),
    },
    "NAT Gateway": {
        "hourly": (32.0, 65.0),
        "data_processed": (5.0, 80.0),
    },
    "Secrets Manager": {
        "secret": (0.4, 5.0),
        "api_calls": (1.0, 10.0),
    },
    "KMS": {
        "key": (1.0, 5.0),
        "api_calls": (1.0, 25.0),
    },
    "EC2 m6g.large (Graviton)": {
        "on_demand_hourly": (60.0, 220.0),
    },
    "Fargate": {
        "vcpu_hours": (15.0, 300.0),
        "memory_gb_hours": (5.0, 120.0),
    },
    "SageMaker Real-time Endpoint": {
        "instance_hours": (120.0, 800.0),
    },
    "Bedrock (Claude 3.5 Sonnet)": {
        "input_tokens": (50.0, 1200.0),
        "output_tokens": (50.0, 2400.0),
    },
    "Bedrock Titan Embeddings v2": {
        "input_tokens": (1.0, 25.0),
    },
    "Glue (ETL)": {
        "dpu_hours": (40.0, 350.0),
    },
    "Athena": {
        "terabytes_scanned": (5.0, 100.0),
    },
    "Redshift Serverless": {
        "rpu_hours": (150.0, 900.0),
        "storage": (10.0, 80.0),
    },
}


# Estimate of "low" vs "high" multiplier for the workload's RPS / volume.
# Keys: workload classes.
VOLUME_MULTIPLIERS = {
    "tiny": 0.10,
    "small": 0.50,
    "medium": 1.0,
    "large": 4.0,
    "bursty": 2.0,
}


def estimate_volume(requirement) -> tuple[float, str]:
    """Pick a volume multiplier based on the brief's expected_rps."""
    rps = requirement.expected_rps or 0
    if rps <= 1:
        return VOLUME_MULTIPLIERS["tiny"], "tiny (RPS <= 1)"
    if rps <= 50:
        return VOLUME_MULTIPLIERS["small"], f"small (RPS ~{rps})"
    if rps <= 500:
        return VOLUME_MULTIPLIERS["medium"], f"medium (RPS ~{rps})"
    if rps <= 5000:
        return VOLUME_MULTIPLIERS["large"], f"large (RPS ~{rps})"
    return VOLUME_MULTIPLIERS["bursty"], f"bursty (RPS ~{rps})"
