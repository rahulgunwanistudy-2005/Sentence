FROM node:24-slim AS frontend
WORKDIR /build
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY frontend/ ./
RUN npm run build

FROM ghcr.io/astral-sh/uv:0.11 AS uv
FROM python:3.11-slim
COPY --from=uv /uv /usr/local/bin/uv
WORKDIR /app
ENV UV_LINK_MODE=copy PYTHONUNBUFFERED=1 SIGNALKEPT_HOSTED=1 SIGNALKEPT_DB=/state/rescues.sqlite
ARG APP_COMMIT=unknown
ENV APP_COMMIT=${APP_COMMIT}
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev --all-extras && mkdir -m 700 /state && chown 65532:65532 /state
COPY signalkept ./signalkept
COPY eval/results.json eval/MISSES.md ./eval/
COPY --from=frontend /build/dist ./frontend/dist
USER 65532:65532
EXPOSE 8000
HEALTHCHECK --interval=15s --timeout=2s CMD ["/app/.venv/bin/python", "-c", "from urllib.request import urlopen; urlopen('http://127.0.0.1:8000/readyz', timeout=1).close()"]
CMD ["/app/.venv/bin/uvicorn", "signalkept.web.app:app", "--host", "0.0.0.0", "--port", "8000", "--no-access-log"]
