# QA-001: the cheap checks, cheapest first. No database, no provider, no network.
# QA-002: the integration tests against a throwaway PostgreSQL 16 (tools/test-db.sh).
# QA-030: the browser check of a slice, headless, on the test database with the fake provider.
PY := .venv/bin/python
SLICE ?= slice-1

.PHONY: check check-db browser-check test-db lint types unit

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

browser-check: test-db
	set -a && . ./.test-db.env && set +a && env -u DISPLAY $(PY) docs/slices/$(SLICE)/browser_check.py
