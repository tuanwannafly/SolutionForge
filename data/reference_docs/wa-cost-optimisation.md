# AWS Well-Architected Framework — Cost Optimisation Pillar

## Design principles

- **Implement cloud financial management** — central FinOps team or
  practice, tagging standards, cost-allocation categories.
- **Adopt a consumption model** — pay only for what you use; turn off
  dev environments with Instance Scheduler or AWS Cloud9 lifecycle.
- **Measure overall efficiency** — cost per business outcome, not
  cost per instance.
- **Stop spending on undifferentiated heavy lifting** — managed
  services over self-hosted (RDS instead of EC2 + MySQL).
- **Analyse and attribute expenditure** — Cost Explorer, AWS Budgets,
  Cost Anomaly Detection, custom CUR + Athena dashboards.

## Common levers

- Right-sizing via Compute Optimizer and the last 14 days of metrics.
- Savings Plans / Reserved Instances for predictable baseline.
- Spot for fault-tolerant, stateless, or flexible workloads
  (training, batch, CI runners).
- S3 Intelligent-Tiering for object stores with unknown access.
- Graviton for general-purpose compute savings (typically 20-40%).
- Data transfer: keep traffic inside one Region, use PrivateLink
  instead of public NAT egress.

## Per-service default pricing assumptions

When a Pricing API call is not available, use the following order-of-
magnitude rates. They are conservative defaults for engineering
estimates, not purchasing-grade quotes.

- Lambda: $0.20 per million requests + $0.0000166667 per GB-second.
- API Gateway HTTP API: $1.00 per million requests.
- DynamoDB on-demand write: $1.25 per million WCU; read: $0.25 per
  million RCU; storage: $0.25 / GB-month.
- Aurora PostgreSQL Serverless v2 ACU-hour: $0.12.
- S3 Standard: $0.023 / GB-month.
- CloudWatch metrics: $0.30 per metric per month for the first 10K.
- NAT Gateway: $0.045 / hour + $0.045 / GB processed.
