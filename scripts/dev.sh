#!/usr/bin/env bash
# Linux / macOS version of scripts/dev.ps1.
# Mirrors every PowerShell command.

set -euo pipefail
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BACKEND="$REPO_ROOT/backend"
FRONTEND="$REPO_ROOT/frontend"

step() { echo -e "\033[36m>> $*\033[0m"; }

case "${1:-up}" in
  up)
    step "docker compose up -d qdrant postgres"
    (cd "$REPO_ROOT" && docker compose up -d qdrant postgres) ;;
  down)
    step "docker compose down"
    (cd "$REPO_ROOT" && docker compose down) ;;
  backend)
    step "install + run backend on :8000"
    (cd "$BACKEND" && pip install -r requirements.txt && uvicorn app.main:app --reload --host 0.0.0.0 --port 8000) ;;
  frontend)
    step "install + run frontend on :3000"
    (cd "$FRONTEND" && npm install && npm run dev) ;;
  test)
    step "pytest"
    (cd "$BACKEND" && pip install -r requirements.txt && pytest tests/ -q) ;;
  ingest)
    step "ingest reference docs"
    (cd "$BACKEND" && python scripts/ingest_reference_docs.py) ;;
  fmt)
    step "ruff --fix"
    (cd "$BACKEND" && pip install ruff && ruff check . --fix)
    step "prettier"
    (cd "$FRONTEND" && npx --yes prettier --write "**/*.{ts,tsx,json,md}") ;;
  status)
    step "GET /health"
    curl -sS --max-time 5 http://localhost:8000/health || echo "unreachable"
    echo
    step "GET /health/deep"
    curl -sS --max-time 5 http://localhost:8000/health/deep || echo "unreachable" ;;
  *)
    echo "Unknown command: $1"
    echo "Commands: up down backend frontend test ingest fmt status"
    exit 1 ;;
esac
