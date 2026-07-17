# Terraform: SolutionForge AWS deployment

Provisions:
- VPC + 2 public + 2 private subnets across two AZs.
- An ECS Fargate cluster + service for the backend, with an ALB in
  front.
- An RDS Postgres (managed) for session state, encrypted at rest.
- An EC2 launch template + ASG for Qdrant (the official Qdrant
  container image has no managed offering yet).
- A Secrets Manager secret for the database password and the Bedrock
  API key (read at task startup via env var injection).
- An S3 bucket for static frontend hosting (CloudFront can be added
  with the optional `cdn` module).
- IAM task role with `bedrock:InvokeModel` and `qdrant` access.

Usage:

```bash
cd infra/terraform
terraform init
terraform apply \
  -var="db_password=$(openssl rand -base64 24)" \
  -var="qdrant_api_key=$(openssl rand -base64 32)" \
  -var="aws_region=us-east-1" \
  -var="container_image=<ECR-uri>:latest"
```

The state is meant for a `local` workspace; for production,
switch to an S3-backed remote state file.
