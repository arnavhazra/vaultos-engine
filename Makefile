.PHONY: setup dev lint typecheck test eval smoke audit

setup:
	python3 -m pip install --user uv
	uv venv --python 3.12 .venv
	uv pip install --python .venv/bin/python -r requirements.txt pytest pytest-asyncio ruff

dev:
	.venv/bin/uvicorn app.main:app --reload

lint:
	.venv/bin/ruff check app scripts tests

typecheck:
	.venv/bin/python -m compileall -q app scripts tests

test:
	.venv/bin/python -m pytest -q

eval:
	.venv/bin/python scripts/measure_legibility_fixtures.py

smoke:
	.venv/bin/python -c "from fastapi.testclient import TestClient; from app.main import app; c=TestClient(app); assert c.get('/health').status_code == 200; assert c.get('/readyz').status_code == 200; assert c.get('/verification-demo').status_code == 200; print('smoke ok: 3 routes')"

audit:
	.venv/bin/python -m pip_audit || true
