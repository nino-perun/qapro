# QA-001: the cheap checks, cheapest first. No database, no provider, no network.
# QA-002: the integration tests against a throwaway PostgreSQL 16 (tools/test-db.sh).
PY := .venv/bin/python

.PHONY: check check-db test-db lint types unit

check: lint types unit

lint:
	.venv/bin/ruff check src tests
	.venv/bin/ruff format --check src tests

types:
	.venv/bin/mypy

unit:
	$(PY) -m pytest -q

test-db:
	tools/test-db.sh

check-db: test-db
	set -a && . ./.test-db.env && set +a && $(PY) -m pytest -q -m integration -p no:cacheprovider
