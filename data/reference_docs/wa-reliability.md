# AWS Well-Architected Framework — Reliability Pillar

## Design principles

- **Automatically recover from failure** — self-healing via Auto
  Scaling groups, Lambda retries with exponential backoff and DLQs.
- **Test recovery procedures** — game-days, AWS Resilience Hub, FiS.
- **Scale horizontally** — prefer scaling-out patterns; replace
  stateful with stateless compute whenever possible.
- **Stop guessing capacity** — let Auto Scaling handle capacity based
  on demand signals.
- **Manage change via automation** — CloudFormation change-sets with
  manual approval; deploy via CodePipeline with rollback alarms.

## Key patterns

- **Multi-AZ** for compute and data stores: RDS Multi-AZ, ElastiCache
  replication group, Aurora cluster.
- **Multi-Region** for DR: Route 53 weighted or failover routing,
  Aurora Global Database, S3 Cross-Region Replication.
- **Bulkhead** — SQS queues per tenant; Lambda concurrency limits per
  queue consumer.
- **Circuit breaker** — wrap downstream calls with a breaker
  (e.g. AWS Step Functions catch + retry, Polly for Java/Python).
- **Graceful degradation** — cached fallback responses, static
  emergency page.

## RTO / RPO targets

Discuss with customers before designing. Tier-1 workloads often want
RTO < 1h and RPO < 5 min, which means Multi-Region active-passive.
Tier-3 internal tools can tolerate RTO 8h / RPO 24h with backups.
