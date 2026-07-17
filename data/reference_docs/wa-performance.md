# AWS Well-Architected Framework — Performance Efficiency Pillar

## Design principles

- **Democratise advanced technologies** — make it easy to adopt new
  services (managed databases, ML, streaming) without standing them
  up yourself.
- **Go global in minutes** — multi-Region deployments, edge caching
  with CloudFront, Global Accelerator for anycast routing.
- **Use serverless architectures** — Lambda, Fargate, Aurora Serverless
  v2, DynamoDB On-Demand pay for value not capacity.
- **Experiment more often** — A/B test with CloudWatch Evidently or
  CloudFront Functions / Lambda@Edge for variant selection.
- **Consider mechanical sympathy** — choose the right tool for the
  job: GPU instances for training, Inferentia for inference,
  Graviton for general-purpose cost savings.

## Compute selection cheat sheet

| Workload | Default choice |
|---|---|
| REST API with bursty traffic | Lambda + API Gateway HTTP API |
| Long-running container service | ECS Fargate behind ALB |
| Stateful batch jobs | EKS managed node groups with Spot |
| GPU training | EC2 P5 / Trainium on EC2 |
| Edge logic | Lambda@Edge / CloudFront Functions |

## Storage selection cheat sheet

| Access pattern | Service |
|---|---|
| Object store, infrequent reads | S3 Standard-IA / Glacier |
| Relational OLTP | Aurora PostgreSQL / MySQL |
| Key-value, single-digit-ms reads at any scale | DynamoDB |
| Time-series | Timestream |
| Graph | Neptune |
| Cold audit log | S3 + Glacier Deep Archive + Athena |
