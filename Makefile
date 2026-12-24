UV := env -u VIRTUAL_ENV UV_CACHE_DIR=$(CURDIR)/.cache/uv uv
ENV_FILE := $(if $(wildcard .env),--env-file .env,)
PY := $(UV) run $(ENV_FILE) python

.PHONY: setup test run probe-agentboxd probe-gemini probe-sse
setup:
	$(UV) sync --locked

test:
	$(UV) run --locked ruff check .
	$(UV) run --locked mypy
	$(UV) run --locked lint-imports
	$(UV) run --locked pytest

run:
	$(UV) run --locked $(ENV_FILE) uvicorn signalkept.web.app:app --host 127.0.0.1 --port 8000

probe-agentboxd:
	$(PY) -m scripts.probes agentboxd

probe-gemini:
	$(UV) run --locked --extra gemini $(ENV_FILE) python -m scripts.probes gemini

probe-sse:
	$(PY) -m scripts.probes sse $(URL)
