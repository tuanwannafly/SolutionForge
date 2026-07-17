#!/usr/bin/env pwsh
# SolutionForge local dev convenience script.
# Usage:
#   pwsh scripts/dev.ps1 up         # docker compose up -d qdrant postgres
#   pwsh scripts/dev.ps1 backend    # install + run backend on :8000
#   pwsh scripts/dev.ps1 frontend   # install + run frontend on :3000
#   pwsh scripts/dev.ps1 test       # run backend tests
#   pwsh scripts/dev.ps1 ingest     # re-ingest RAG reference docs
#   pwsh scripts/dev.ps1 fmt        # ruff + prettier
#   pwsh scripts/dev.ps1 status     # curl /health

param([string]$Cmd = "up")

$RepoRoot = Resolve-Path "$PSScriptRoot/.."
$Backend = Resolve-Path "$RepoRoot/backend"
$Frontend = Resolve-Path "$RepoRoot/frontend"

function Step($msg) { Write-Host ">> $msg" -ForegroundColor Cyan }

switch ($Cmd) {
  "up" {
    Step "docker compose up -d qdrant postgres"
    Push-Location $RepoRoot
    try { docker compose up -d qdrant postgres } finally { Pop-Location }
  }
  "down" {
    Step "docker compose down"
    Push-Location $RepoRoot
    try { docker compose down } finally { Pop-Location }
  }
  "backend" {
    Step "install + run backend on :8000"
    Push-Location $Backend
    try {
      py -m pip install -q -r requirements.txt
      py -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
    } finally { Pop-Location }
  }
  "frontend" {
    Step "install + run frontend on :3000"
    Push-Location $Frontend
    try {
      npm install
      npm run dev
    } finally { Pop-Location }
  }
  "test" {
    Step "pytest"
    Push-Location $Backend
    try {
      py -m pip install -q -r requirements.txt
      py -m pytest tests/ --disable-warnings -q
    } finally { Pop-Location }
  }
  "ingest" {
    Step "ingest reference docs"
    Push-Location $Backend
    try {
      py scripts/ingest_reference_docs.py
    } finally { Pop-Location }
  }
  "fmt" {
    Step "ruff --fix"
    Push-Location $Backend
    try { py -m pip install -q ruff; ruff check . --fix } finally { Pop-Location }
    Step "prettier"
    Push-Location $Frontend
    try { npx --yes prettier --write "**/*.{ts,tsx,json,md}" } finally { Pop-Location }
  }
  "status" {
    Step "GET /health"
    try {
      $r = Invoke-WebRequest -Uri "http://localhost:8000/health" -UseBasicParsing -TimeoutSec 5
      Write-Host $r.Content
    } catch {
      Write-Host "unreachable: $_"
    }
    Step "GET /health/deep"
    try {
      $r = Invoke-WebRequest -Uri "http://localhost:8000/health/deep" -UseBasicParsing -TimeoutSec 5
      Write-Host $r.Content
    } catch {
      Write-Host "unreachable: $_"
    }
  }
  default {
    Write-Host "Unknown command: $Cmd"
    Write-Host "Commands: up down backend frontend test ingest fmt status"
    exit 1
  }
}
