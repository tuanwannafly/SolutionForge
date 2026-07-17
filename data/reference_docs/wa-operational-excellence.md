# AWS Well-Architected Framework — Operational Excellence Pillar

## Design principles

- **Perform operations as code** — define infrastructure and operations
  in code (CloudFormation, CDK, Terraform). Same artefact can be
  reviewed, version-controlled, and audited.
- **Make frequent, small, reversible changes** — refactor in
  increments so each change can be triaged on failure. Serverless and
  container-based workloads make this cheaper than ever.
- **Refine operations procedures frequently** — runbooks, incident
  postmortems, and dashboards should all be living artefacts.
- **Anticipate failure** — game-day exercises, chaos engineering with
  AWS Fault Injection Service, blast-radius-aware deployments.
- **Learn from all operational failures** — feed findings back into
  architecture improvements.

## Best areas

1. **Organising workloads and teams** — version control everything,
   design small autonomous teams owning a service end-to-end.
2. **Preparation** — Terraform / CDK modules per workload, immutable
   AMIs, golden pipelines (CodePipeline + CodeBuild + CodeDeploy).
3. **Operating** — observability stack: CloudWatch metrics + logs +
   X-Ray traces + Contributor Insights. Use CloudWatch alarms backed
   by Composite Alarms.
4. **Evolving** — use AWS Resilience Hub to track workload posture,
   and AWS Well-Architected Tool to do self-service reviews.

## When to apply

Use this material whenever a brief mentions a cloud-native workload,
microservices, SRE, CI/CD, observability, or on-call rotation.
