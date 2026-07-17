# Operations Runbook

## Local development

```bash
docker compose up -d qdrant postgres
cd backend && pip install -r requirements.txt
python scripts/ingest_reference_docs.py
uvicorn app.main:app --reload --port 8000
# in another terminal
cd frontend && npm install && npm run dev
```

Open <http://localhost:3000>.

## Running the test suite

```bash
cd backend
pip install -r requirements.txt
pytest tests/ --disable-warnings -q
```

The graph test uses deterministic fake agents so it does not need
Bedrock access. The RAG test runs an in-memory Qdrant and a fake
embedder.

## Ingesting new reference docs

Drop a Markdown or PDF file into `data/reference_docs/`, then:

```bash
python scripts/ingest_reference_docs.py
```

The script is idempotent -- re-running it rewrites the vectors with
the same ids, so the dedup is by `(source, chunk_index)` not by
content.

## Checking Bedrock quota

Each pipeline run makes 4-6 LLM calls (depending on whether Cost /
Diagram are skipped). At ~5s/call, one proposal takes 20-30 s.
Bedrock has an on-demand TPS limit per account. If you start
seeing `ThrottlingException`, request a quota increase in the
console or add Step Functions retries.

## Deploying to prod

```bash
cd infra/terraform
terraform init
terraform plan -out=tfplan \
  -var="db_password=$(openssl rand -base64 24)" \
  -var="qdrant_api_key=$(openssl rand -base64 32)" \
  -var="container_image=$ECR_URI:$GIT_SHA"
terraform apply tfplan
```

CI deploys via GitHub Actions on merge to `main`. The deploy
workflow uses OIDC (`aws-actions/configure-aws-credentials`) so no
long-lived AWS access keys are stored in GitHub.

## Common incidents

### "Qdrant: Connection refused"

- The Qdrant instance may have been replaced. Check the ASG console.
  For now there is a single instance (no ASG); future work would
  add an ASG + EFS for hot storage.

### "Bedrock AccessDeniedException"

- Most likely the IAM role lacks `bedrock:InvokeModel`. Check the
  task role `aws_iam_role.task_inline` policy.

### "Postgres connection dropped"

- Aurora Serverless v2 can pause; the next cold-start adds 30-60s.
  Acceptable for demo. Production: lower the pause window or move
  to provisioned concurrency.
