.PHONY: install dev migrate format lint typecheck test check

install:
	uv sync --all-groups

dev:
	uv run uvicorn queuelane.main:app --reload --host 0.0.0.0 --port 8000

migrate:
	uv run alembic upgrade head

format:
	uv run ruff check --fix .
	uv run ruff format .

lint:
	uv run ruff check .
	uv run ruff format --check .

typecheck:
	uv run mypy src

test:
	uv run pytest

check: lint typecheck test
