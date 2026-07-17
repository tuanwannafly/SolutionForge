# Contributing

This is a portfolio repo. External contributions are unlikely; the
content is structured for self-review and for technical interviewers
to read end-to-end.

## Local setup

1. Clone.
2. Install Docker Desktop.
3. Install Python 3.11 and Node 20.
4. Run `docker compose up -d qdrant postgres`.
5. Run `pip install -r backend/requirements.txt`.
6. Run `python backend/scripts/ingest_reference_docs.py`.
7. Run `uvicorn app.main:app --reload --port 8000` in one terminal.
8. Run `npm install && npm run dev` in another terminal, in
   `frontend/`.

## Commit message convention

See `solutionforge-sprint-plan.md`. Conventional Commits with an
explicit `AI-assisted:` / `Manual:` footer for commits where AI
assistance was material.

## Tests

```bash
cd backend
pytest tests/ --disable-warnings
```

The integration tests (not included in the suite) hit live Bedrock
and would require `aws sso login` + an active Qdrant + Postgres.
