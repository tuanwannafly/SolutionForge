# Security Notes

SolutionForge is a portfolio project, not a customer-facing service.
The deployment is configured for an internal demo audience. These
notes capture the threats we considered and the controls we picked.

## Credentials and secrets

- All AWS IAM permissions live in `infra/terraform/ecs.tf`. The task
  role is scoped to:
  - `bedrock:InvokeModel` and `bedrock:InvokeModelWithResponseStream`.
  - `secretsmanager:GetSecretValue` and `ssm:GetParameter`.
  - `logs:*` to CloudWatch.

- Database password and Qdrant API key are stored in AWS Secrets
  Manager (see `infra/terraform/secrets.tf`). They are mounted as
  environment variables into the ECS task definition so they never
  touch git or `.env`.

## PII handling

The pipeline accepts customer briefs from users. Those briefs are
NOT stored beyond the in-memory graph run unless the user explicitly
opt in to saving the session (a future feature). Future versions
should add a TTL-based scrubber on the `proposal_sessions` table.

## Model output as user content

The model can produce arbitrary text. We:

1. Force all structured agents to a Pydantic schema (function calling).
2. Validate the model output against that schema.
3. Sanitise any tool description / system prompt changes through code
   review.
4. Run WeasyPrint with HTML escaping on by default.

## Network

The ECS service sits in private subnets behind an ALB. Direct SSH
to ECS tasks is not possible; the only ingress is the ALB on 443.

## Bedrock region pinning

The pipeline pins `SF_AWS_REGION` to `us-east-1` for now because
Claude 3.5 Sonnet and Titan Embeddings v2 are both available
there. Multi-Region failover is a future item.
