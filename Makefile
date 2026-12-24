UV := env -u VIRTUAL_ENV UV_CACHE_DIR=$(CURDIR)/.cache/uv uv
RUN := $(UV) run --offline --no-sync
ENV_FILE := $(if $(wildcard .env),--env-file .env,)
PY := $(RUN) $(ENV_FILE) python

.PHONY: setup test run probe-agentboxd probe-gemini probe-sse
setup:
	$(UV) sync --locked --all-extras
	npm --prefix frontend ci --cache $(CURDIR)/.cache/npm --no-audit --no-fund
	npm --prefix frontend run build

test:
	$(RUN) ruff check .
	$(RUN) mypy
	$(RUN) lint-imports
	$(RUN) pytest
	npm --prefix frontend run check

run:
	$(RUN) $(ENV_FILE) uvicorn signalkept.web.app:app --host 127.0.0.1 --port 8000 --no-access-log

probe-agentboxd:
	$(PY) -m scripts.probes agentboxd

probe-gemini:
	$(UV) run --locked --extra gemini $(ENV_FILE) python -m scripts.probes gemini

probe-sse:
	$(PY) -m scripts.probes sse $(URL)

.PHONY: eval
eval:
	$(PY) -m scripts.evaluate

.PHONY: train
train:
	$(PY) -m scripts.train

.PHONY: test-web build
build:
	npm --prefix frontend run build

test-web: build
	npm --prefix frontend run test

.PHONY: eval-model eval-final measure
eval-model:
	$(PY) -m scripts.evaluate_models

eval-final:
	$(PY) -m scripts.evaluate --final

measure:
	$(PY) -m scripts.measure
