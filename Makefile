COMPOSE = docker compose -f docker-compose.yml -f docker-compose.mvp.yml

.PHONY: setup db db-reset up dev worker lint fmt test check

setup:
	uv python install 3.12
	uv venv .venv --python 3.12
	uv pip install --python .venv/bin/python -r requirements.txt -r requirements-dev.txt

db:
	$(COMPOSE) up -d postgres redis

db-reset:
	$(COMPOSE) rm -fs postgres
	docker volume rm "$$($(COMPOSE) config --format json | .venv/bin/python -c 'import json, sys; print(json.load(sys.stdin)["volumes"]["pgdata"]["name"])')"
	$(MAKE) db

up:
	$(COMPOSE) up -d

dev:
	.venv/bin/uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

worker:
	.venv/bin/arq app.ingestion.worker.WorkerSettings

lint:
	.venv/bin/ruff check . && .venv/bin/ruff format --check .

fmt:
	.venv/bin/ruff check --fix . && .venv/bin/ruff format .

test:
	.venv/bin/pytest

check: lint test
