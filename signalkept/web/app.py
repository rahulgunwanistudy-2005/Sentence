import asyncio
import os
from collections.abc import AsyncIterator

from fastapi import FastAPI
from fastapi.responses import StreamingResponse

app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)


@app.get("/healthz")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/readyz")
def readiness() -> dict[str, str]:
    return {"status": "ready", "commit": os.environ.get("APP_COMMIT", "local")}


async def probe_events() -> AsyncIterator[str]:
    yield "event: probe\ndata: 1\n\n"
    await asyncio.sleep(0.65)
    yield "event: probe\ndata: 2\n\n"


@app.get("/api/probe/events")
def probe_stream() -> StreamingResponse:
    return StreamingResponse(
        probe_events(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache, no-transform", "X-Accel-Buffering": "no"},
    )
