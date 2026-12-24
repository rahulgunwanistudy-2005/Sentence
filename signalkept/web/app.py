import asyncio
import hashlib
import json
import logging
import os
import re
import secrets
import time
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager, suppress
from dataclasses import asdict
from functools import lru_cache
from pathlib import Path
from typing import Annotated, Literal
from urllib.parse import urlsplit

import httpx
from fastapi import FastAPI, Header, HTTPException, Query, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from signalkept.adapters.agentboxd import Agentboxd, verify_signature, webhook_target
from signalkept.adapters.files import read_file
from signalkept.adapters.gemini import GeminiDecisions
from signalkept.adapters.local import LocalOnly, load_classifier
from signalkept.adapters.replay import DEMO_SEED, replay
from signalkept.adapters.store import SQLiteRescues
from signalkept.application.rescue import MAX_MESSAGES, Received, RescueQueue, Snapshot

from .limits import Visits, body_bytes, upload_files

ROOT = Path(__file__).resolve().parents[2]
WEB_DIST = ROOT / "frontend" / "dist"
SESSION = re.compile(r"^[a-zA-Z0-9_-]{32}$")


def build_commit() -> str:
    revision = os.getenv("APP_COMMIT")
    if revision and revision != "unknown":
        return revision
    exported = ROOT / "signalkept" / "_release_commit.txt"
    return exported.read_text().strip() if exported.is_file() else "local"


NOTICE_SUBJECT = "Please check in with me"
NOTICE_BODY = (
    "I'm reviewing a sudden email flood. Please contact me through our usual channel. "
    "I'm checking my accounts directly."
)
CSP = (
    "default-src 'self'; object-src 'none'; base-uri 'none'; "
    "frame-ancestors 'none'; form-action 'self'"
)


class Runtime:
    def __init__(self, db_path: str) -> None:
        self.hosted = os.getenv("SIGNALKEPT_HOSTED") == "1"
        self.uploads = not self.hosted or os.getenv("SIGNALKEPT_ENABLE_UPLOADS") == "1"
        self.store = SQLiteRescues(db_path)
        self.store.expire()
        self.store.recover()
        key = os.environ.get("GEMINI_API_KEY")
        self.model = GeminiDecisions(key) if key else None
        self.queue = RescueQueue(self.store, load_classifier(), self.model or LocalOnly())
        self.visits = Visits()
        self.upload_slots = asyncio.Semaphore(2)
        read_key = os.getenv("AGENTBOXD_READ_KEY")
        create_key = os.getenv("AGENTBOXD_INBOX_KEY", "")
        send_key = os.getenv("AGENTBOXD_SEND_KEY", "")
        self.agent = Agentboxd(read_key, create_key, send_key) if read_key else None
        self.secret = os.getenv("AGENTBOXD_WEBHOOK_SECRET", "")
        self.notify_to = frozenset(
            value.strip().casefold()
            for value in os.getenv("AGENTBOXD_NOTIFY_TO", "").split(",")
            if value.strip()
        )
        self.notify_inbox = os.getenv("AGENTBOXD_NOTIFY_INBOX_ID", "")
        self.rescue_enabled = bool(self.agent and create_key)

    async def sweep(self) -> None:
        next_expiry = time.monotonic() + 60
        while True:
            for session, inbox, snapshot in self.store.due_inboxes():
                with suppress(HTTPException):
                    collect(self, session, snapshot, inbox)
            if time.monotonic() >= next_expiry:
                self.store.expire()
                next_expiry = time.monotonic() + 60
            await asyncio.sleep(4)


@asynccontextmanager
async def lifespan(application: FastAPI) -> AsyncIterator[None]:
    logging.getLogger("signalkept").setLevel(logging.INFO)
    path = os.getenv("SIGNALKEPT_DB", str(ROOT / "data" / "signalkept.sqlite"))
    active = Runtime(path)
    application.state.runtime = active
    active.queue.start()
    sweep = asyncio.create_task(active.sweep())
    try:
        yield
    finally:
        sweep.cancel()
        with suppress(asyncio.CancelledError):
            await sweep
        await active.queue.close()
        if active.model:
            await active.model.close()
        if active.agent:
            await active.agent.close()
        active.store.expire()
        active.store.db.close()


app = FastAPI(lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)


def runtime(request: Request) -> Runtime:
    return request.app.state.runtime


@app.middleware("http")
async def headers(request: Request, call_next):
    origin = request.headers.get("origin")
    if (
        request.method in {"POST", "PUT", "DELETE"}
        and origin
        and urlsplit(origin).netloc != request.headers.get("host")
    ):
        return JSONResponse({"detail": "Request must come from this site."}, status_code=403)
    response = await call_next(request)
    response.headers["Content-Security-Policy"] = CSP
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
    if request.url.scheme == "https":
        response.headers["Strict-Transport-Security"] = "max-age=31536000"
    if request.url.path.startswith("/api/"):
        response.headers.setdefault("Cache-Control", "no-store")
    return response


@app.exception_handler(RequestValidationError)
async def bad_request(request: Request, error: RequestValidationError) -> JSONResponse:
    return JSONResponse({"detail": "Check the fields and try again."}, status_code=422)


def gate(request: Request, action: str, limit: int, span: int) -> None:
    peer = request.client.host if request.client else "unknown"
    runtime(request).visits.check(peer, action, limit, span)


def state(request: Request, session: str) -> tuple[int, Snapshot]:
    saved = runtime(request).store.get(session) if SESSION.fullmatch(session) else None
    if saved is None:
        raise HTTPException(404, "This rescue link is missing or has expired.")
    return saved


def submit(
    active: Runtime,
    session: str,
    snapshot: Snapshot,
    received: Received,
    *,
    target: str | None = None,
    second_pass: bool = False,
) -> None:
    async def intake() -> Received:
        return received

    try:
        active.queue.enqueue(
            session,
            snapshot,
            intake,
            target=target,
            second_pass=second_pass,
            priority=2 if snapshot.source == "replay" else 1,
        )
    except asyncio.QueueFull:
        raise HTTPException(503, "The reader is busy. Try again shortly.") from None


@app.get("/healthz")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/readyz")
async def readiness(request: Request) -> dict[str, str]:
    active = runtime(request)
    active.store.db.execute("SELECT 1")
    if not active.queue.workers or any(worker.done() for worker in active.queue.workers):
        raise HTTPException(503, "Reader unavailable.")
    return {"status": "ready", "commit": build_commit()}


@lru_cache(maxsize=1)
def preview_count() -> int:
    received, _ = replay("one", DEMO_SEED)
    return len(received.messages)


@app.get("/api/replay-preview")
async def replay_preview() -> dict[str, int]:
    return {"count": await asyncio.to_thread(preview_count)}


@app.get("/api/config")
def config(request: Request) -> dict[str, bool | str]:
    active = runtime(request)
    return {
        "model_available": active.model is not None,
        "upload_available": active.uploads,
        "forward_available": active.rescue_enabled,
        "notification_available": bool(
            active.agent and active.agent.send_key and active.notify_to and active.notify_inbox
        ),
        "commit": build_commit(),
    }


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


class ReplayRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    scenario: Literal["one", "none", "several"] = "one"


class ChallengeRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    subject: str = Field(min_length=1, max_length=120, pattern=r"^[^\r\n]+$")
    body: str = Field(min_length=6, max_length=1200)
    consent: Literal[True]
    use_model: bool = False


async def parse_json(request: Request, schema: type[ReplayRequest] | type[ChallengeRequest]):
    try:
        return schema.model_validate_json(await body_bytes(request, 8192))
    except ValidationError:
        raise HTTPException(422, "Check the fields and try again.") from None


@app.post("/api/replay", status_code=202)
@app.post("/demo/reset", status_code=202)
async def start_replay(request: Request) -> dict[str, str]:
    gate(request, "replay", 20, 60)
    active = runtime(request)
    args = await parse_json(request, ReplayRequest)
    received, _ = await asyncio.to_thread(replay, args.scenario, DEMO_SEED)
    session = secrets.token_urlsafe(24)
    snapshot = Snapshot("replay", count=len(received.messages))
    submit(active, session, snapshot, received, second_pass=True)
    active.store.create(session, snapshot)
    return {"id": session}


@app.post("/api/challenge", status_code=202)
async def challenge(request: Request) -> dict[str, str]:
    gate(request, "challenge", 3, 600)
    active = runtime(request)
    values = await parse_json(request, ChallengeRequest)
    assert isinstance(values, ChallengeRequest)
    received, target = await asyncio.to_thread(
        replay,
        "custom",
        DEMO_SEED,
        (values.subject, values.body),
    )
    session = secrets.token_urlsafe(24)
    snapshot = Snapshot("custom", count=len(received.messages))
    submit(active, session, snapshot, received, target=target, second_pass=values.use_model)
    active.store.create(session, snapshot)
    return {"id": session}


@app.post("/api/upload", status_code=202)
async def upload(
    request: Request,
    idempotency_key: Annotated[str | None, Header(min_length=32, max_length=120)] = None,
) -> dict[str, str]:
    gate(request, "upload", 8, 600)
    active = runtime(request)
    if not active.uploads:
        raise HTTPException(403, "Use a local copy of SignalKept to upload your mail.")
    if active.upload_slots.locked():
        raise HTTPException(503, "The reader is busy. Try again shortly.")
    async with active.upload_slots:
        originals = await upload_files(request)
        try:
            inputs = await asyncio.to_thread(
                lambda: tuple(
                    message for name, content in originals for message in read_file(name, content)
                )
            )
        except ValueError as error:
            raise HTTPException(400, str(error)) from None
    if len(inputs) > MAX_MESSAGES:
        raise HTTPException(413, "Send no more than 5,000 original emails per rescue.")
    key = hashlib.sha256(idempotency_key.encode()).hexdigest() if idempotency_key else None
    digest = hashlib.sha256(
        b"".join(sorted({hashlib.sha256(item.blob).digest() for item in inputs}))
    ).hexdigest()
    if key and (existing := active.store.by_key(key)):
        if digest != existing[1]:
            raise HTTPException(409, "This upload retry contains different files.")
        return {"id": existing[0]}
    session = secrets.token_urlsafe(24)
    snapshot = Snapshot("upload", count=len(inputs))
    submit(active, session, snapshot, Received(inputs))
    active.store.create(session, snapshot, key=key, digest=digest)
    return {"id": session}


@app.post("/api/rescue-address", status_code=201)
async def rescue_address(request: Request) -> dict[str, str]:
    gate(request, "address", 3, 3600)
    active = runtime(request)
    if not active.rescue_enabled or not active.agent:
        raise HTTPException(503, "Rescue addresses are unavailable on this instance.")
    try:
        inbox = await active.agent.create_inbox()
    except (httpx.HTTPError, KeyError, ValueError):
        raise HTTPException(503, "Agentboxd couldn't create a rescue address.") from None
    session = secrets.token_urlsafe(24)
    active.store.create(
        session, Snapshot("rescue", phase="waiting", address=inbox.address), inbox=inbox.id
    )
    return {"id": session, "address": inbox.address}


def collect(active: Runtime, session: str, snapshot: Snapshot, inbox: str) -> None:
    async def intake() -> Received:
        if active.agent is None:
            return Received((), omitted=True)
        return await active.agent.collect(inbox)

    clean = Snapshot("rescue", address=snapshot.address)
    try:
        if active.queue.enqueue(session, clean, intake):
            active.store.defer_inbound(session)
            active.store.save(session, clean)
    except asyncio.QueueFull:
        raise HTTPException(503, "The reader is busy. Try again shortly.") from None


@app.post("/api/rescue/{session}/refresh", status_code=202)
async def refresh(request: Request, session: str) -> dict[str, str]:
    gate(request, "refresh", 15, 60)
    active = runtime(request)
    _, snapshot = state(request, session)
    inbox = active.store.inbox(session)
    if snapshot.source != "rescue" or inbox is None:
        raise HTTPException(400, "This session does not have a rescue address.")
    collect(active, session, snapshot, inbox)
    return {"id": session}


@app.post("/api/hooks/agentboxd", status_code=204)
async def hook(request: Request) -> Response:
    active = runtime(request)
    if not active.secret or not active.agent:
        raise HTTPException(404)
    body = await body_bytes(request, 160_000)
    signature, timestamp = (
        request.headers.get("X-Mailroom-Signature", ""),
        request.headers.get("X-Mailroom-Timestamp", ""),
    )
    try:
        valid = verify_signature(signature, timestamp, body, active.secret)
    except ImportError:
        raise HTTPException(503, "Webhook verifier unavailable.") from None
    if not valid:
        raise HTTPException(401)
    try:
        data = json.loads(body)
    except (json.JSONDecodeError, UnicodeError):
        raise HTTPException(400) from None
    target = webhook_target(data) if isinstance(data, dict) else None
    if target:
        inbox, message = target
        session = active.store.by_inbox(inbox)
        if session and not active.store.notice(f"received:{session}:{message}"):
            active.store.register_inbound(session, message)
            _, snapshot = state(request, session)
            with suppress(HTTPException):
                collect(active, session, snapshot, inbox)
    return Response(status_code=204)


class Recipient(BaseModel):
    address: str = Field(min_length=5, max_length=254)


def notification_context(request: Request, session: str) -> tuple[Runtime, Agentboxd]:
    active = runtime(request)
    _, snapshot = state(request, session)
    if (
        snapshot.source != "rescue"
        or snapshot.phase != "done"
        or not active.agent
        or not active.notify_inbox
        or not active.agent.send_key
    ):
        raise HTTPException(403, "Trusted-contact notices are unavailable.")
    return active, active.agent


@app.post("/api/rescue/{session}/draft")
async def prepare_notice(request: Request, session: str) -> dict[str, str]:
    gate(request, "notice", 3, 3600)
    active, provider = notification_context(request, session)
    try:
        recipient = Recipient.model_validate_json(
            await body_bytes(request, 1024)
        ).address.casefold()
    except ValidationError:
        raise HTTPException(422, "Enter a trusted address.") from None
    if recipient not in active.notify_to:
        raise HTTPException(403, "This address isn't enabled for notices on this instance.")
    key = hashlib.sha256(f"draft:{session}:{recipient}".encode()).hexdigest()
    try:
        draft, checksum = await provider.draft(
            active.notify_inbox,
            recipient,
            key,
            NOTICE_SUBJECT,
            NOTICE_BODY,
        )
    except (httpx.HTTPError, ValueError, KeyError):
        raise HTTPException(503, "The notice couldn't be drafted.") from None
    active.store.save_notice(f"draft:{session}", {"draft": draft, "checksum": checksum, "key": key})
    return {"recipient": recipient, "subject": NOTICE_SUBJECT, "text": NOTICE_BODY, "approval": key}


@app.post("/api/rescue/{session}/send")
async def send_notice(request: Request, session: str) -> dict[str, str]:
    gate(request, "send", 3, 3600)
    active, provider = notification_context(request, session)
    draft = active.store.notice(f"draft:{session}")
    try:
        approval = json.loads(await body_bytes(request, 1024))["approval"]
    except (ValueError, KeyError, TypeError):
        raise HTTPException(400, "Review the prepared notice before sending it.") from None
    if not draft or approval != draft.get("key"):
        raise HTTPException(409, "Review the prepared notice before sending it.")
    if draft.get("sent") != "yes":
        try:
            await provider.send(active.notify_inbox, draft, f"send-{approval}")
        except httpx.HTTPError:
            raise HTTPException(503, "The notice couldn't be sent.") from None
        active.store.save_notice(f"draft:{session}", {**draft, "sent": "yes"})
    return {"status": "queued"}


@app.get("/api/rescue/{session}")
async def snapshot(request: Request, session: str) -> dict:
    _, value = state(request, session)
    return asdict(value)


@app.get("/api/rescue/{session}/messages")
async def messages(
    request: Request,
    session: str,
    q: Annotated[str, Query(max_length=120)] = "",
    offset: Annotated[int, Query(ge=0, le=5000)] = 0,
    status: Literal["all", "aside", "review"] = "all",
) -> dict:
    state(request, session)
    stored = runtime(request).store.results(session)
    term = q.casefold().strip()
    matches = []
    for item in stored or []:
        if status == "aside" and item["status"] != "aside":
            continue
        if status == "review" and item["status"] == "aside":
            continue
        if term and not any(
            term in str(item.get(field) or "").casefold()
            for field in ("subject", "domain", "quote", "reason", "group")
        ):
            continue
        matches.append(item)
    return {"items": matches[offset : offset + 60], "total": len(matches), "offset": offset}


@app.get("/api/rescue/{session}/events")
async def events(request: Request, session: str) -> StreamingResponse:
    state(request, session)
    active = runtime(request)

    async def stream() -> AsyncIterator[str]:
        version, heartbeat = 0, time.monotonic()
        deadline = heartbeat + 75
        while time.monotonic() < deadline:
            if await request.is_disconnected():
                break
            current = active.store.get(session)
            if current is None:
                break
            if current[0] != version:
                version, value = current
                yield f"event: rescue\ndata: {json.dumps(asdict(value), ensure_ascii=False)}\n\n"
                if value.phase in {"done", "error"}:
                    break
            if time.monotonic() - heartbeat >= 10:
                yield ": keep-alive\n\n"
                heartbeat = time.monotonic()
            await asyncio.sleep(0.12)

    return StreamingResponse(
        stream(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-store, no-transform", "X-Accel-Buffering": "no"},
    )


@app.get("/api/evaluation")
def evaluation() -> FileResponse:
    return FileResponse(ROOT / "eval" / "results.json", media_type="application/json")


@app.get("/api/evaluation/misses")
def evaluation_misses() -> FileResponse:
    return FileResponse(ROOT / "eval" / "MISSES.md", media_type="text/plain")


if (WEB_DIST / "assets").exists():
    app.mount("/assets", StaticFiles(directory=WEB_DIST / "assets"), name="assets")


@app.get("/", include_in_schema=False)
def index() -> Response:
    html = WEB_DIST / "index.html"
    if html.exists():
        return FileResponse(html, headers={"Cache-Control": "no-cache"})
    return JSONResponse({"app": "SignalKept", "frontend": "Build the frontend to open the app."})
