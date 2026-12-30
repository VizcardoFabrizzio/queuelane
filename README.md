# Queuelane

Async job queue platform built with FastAPI, Celery, PostgreSQL, Redis and Kubernetes.

Queuelane accepts jobs over HTTP, persists their state in PostgreSQL, and executes them in Celery workers with retries, exponential backoff and a dead-letter queue. The target deployment runs on Kubernetes with Helm, ArgoCD and KEDA.

**Current status**

Early development. The repository provides the FastAPI application, the `/health` endpoint, typed configuration, structured JSON logging and CI for lint, type checks and unit tests.

**Development**

```bash
uv sync --all-groups
uv run uvicorn queuelane.main:app --reload
curl http://localhost:8000/health
```

Copy `.env.example` to `.env` to override defaults locally.

**License**

MIT
