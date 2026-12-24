import asyncio
import hashlib
import json
import logging
import random
import time
from collections import deque
from collections.abc import Awaitable, Callable, Sequence
from dataclasses import dataclass, field, replace
from typing import Literal, Protocol

from signalkept.engine.classifier import Classifier
from signalkept.engine.mail import AuthStatus, Mail, parse_message
from signalkept.engine.rank import (
    Judgment,
    Outcome,
    Ranked,
    Reading,
    Status,
    apply_judgment,
    local_read,
    model_priority,
    ordered,
)

from .decisions import MODEL_NAME, QUESTION_SET, Decisions, decision_input

LOG = logging.getLogger("signalkept.rescue")
Source = Literal["replay", "custom", "upload", "rescue"]
Phase = Literal["waiting", "queued", "reading", "model", "done", "error"]
MAX_BATCH_BYTES = 12_000_000
MAX_MESSAGES = 5000
MODEL_MESSAGES = 10


@dataclass(frozen=True, slots=True)
class Input:
    blob: bytes
    receiver: str | None = None


@dataclass(frozen=True, slots=True)
class Row:
    id: str
    subject: str
    domain: str
    quote: str
    reason: str
    authentication: AuthStatus
    status: Status
    group: str | None
    model_checked: bool


@dataclass(frozen=True, slots=True)
class Snapshot:
    source: Source
    phase: Phase = "queued"
    count: int = 0
    read: int = 0
    aside: int = 0
    matched: int = 0
    mode: str = "local"
    model_calls: int = 0
    cached_calls: int = 0
    outcome: Outcome | None = None
    highlights: tuple[Row, ...] = ()
    flood_start: str | None = None
    flood_end: str | None = None
    flood_basis: str | None = None
    flood_confidence: str | None = None
    challenge_found: bool | None = None
    challenge_model_checked: bool | None = None
    duration_ms: float | None = None
    problem: str | None = None
    held: int = 0
    address: str | None = None


def rows(items: Sequence[Ranked]) -> tuple[Row, ...]:
    return tuple(
        Row(
            item.mail.id,
            item.mail.subject,
            item.mail.domain,
            item.quote,
            item.reason,
            item.mail.authentication.status,
            item.status,
            item.group,
            item.model_checked,
        )
        for item in items
    )


class Repository(Protocol):
    def save(
        self,
        session: str,
        snapshot: Snapshot,
        result: tuple[Row, ...] | None = None,
        accepted: tuple[str, ...] = (),
    ) -> None: ...

    def cached(self, key: str) -> Judgment | None: ...

    def remember(self, key: str, judgment: Judgment) -> None: ...


@dataclass(frozen=True, slots=True)
class Received:
    messages: tuple[Input, ...]
    held: int = 0
    omitted: bool = False
    accepted: tuple[str, ...] = ()


@dataclass(order=True, slots=True)
class Job:
    priority: int
    sequence: int
    session: str = field(compare=False)
    snapshot: Snapshot = field(compare=False)
    load: Callable[[], Awaitable[Received]] = field(compare=False)
    target: str | None = field(default=None, compare=False)
    second_pass: bool = field(default=False, compare=False)


class ModelUnavailable(Exception):
    pass


class ModelBudget:
    def __init__(self) -> None:
        self.minute: deque[tuple[float, int]] = deque()
        self.day: deque[float] = deque()
        self.failure_count = 0
        self.open_until = 0.0

    def _charge(self, tokens: int) -> None:
        now = time.monotonic()
        while self.minute and self.minute[0][0] <= now - 60:
            self.minute.popleft()
        while self.day and self.day[0] <= now - 86_400:
            self.day.popleft()
        used = sum(tokens for _, tokens in self.minute)
        if (
            now < self.open_until
            or len(self.minute) >= 180
            or used + tokens > 45_000
            or len(self.day) >= 9000
        ):
            raise ModelUnavailable
        self.minute.append((now, tokens))
        self.day.append(now)

    async def request(self, provider: Decisions, item: Ranked) -> Judgment | None:
        inputs = decision_input(item)
        estimate = 700 + len((inputs.subject + "".join(inputs.lines)).encode("utf-8"))
        for attempt in range(2):
            self._charge(estimate)
            try:
                async with asyncio.timeout(6):
                    judgment = await provider.judge(inputs)
                self.failure_count = 0
                if judgment and judgment.tokens > estimate:
                    self.minute.append((time.monotonic(), judgment.tokens - estimate))
                return judgment
            except Exception as error:
                self.failure_count += 1
                code = getattr(error, "code", getattr(error, "status_code", None))
                if code in {400, 401, 403, 404, 429} or self.failure_count >= 3 or attempt == 1:
                    self.open_until = time.monotonic() + 45
                    raise ModelUnavailable from None
                await asyncio.sleep(0.18 + random.random() * 0.24)
        return None


class RescueQueue:
    def __init__(
        self,
        repository: Repository,
        classifier: Classifier,
        decisions: Decisions,
        capacity: int = 6,
    ) -> None:
        self.repository = repository
        self.classifier = classifier
        self.decisions = decisions
        self.budget = ModelBudget()
        self.queue: asyncio.PriorityQueue[Job] = asyncio.PriorityQueue(maxsize=capacity)
        self.active: set[str] = set()
        self.counter = 0
        self.workers: list[asyncio.Task[None]] = []

    def start(self) -> None:
        self.workers = [asyncio.create_task(self._worker()) for _ in range(2)]

    async def close(self) -> None:
        try:
            await asyncio.wait_for(self.queue.join(), 8)
        except TimeoutError:
            pass
        for worker in self.workers:
            worker.cancel()
        await asyncio.gather(*self.workers, return_exceptions=True)
        while not self.queue.empty():
            job = self.queue.get_nowait()
            self.repository.save(
                job.session,
                replace(
                    job.snapshot,
                    phase="error",
                    problem="The service restarted. Please try again.",
                ),
            )
            self.queue.task_done()
        self.active.clear()

    def enqueue(
        self,
        session: str,
        snapshot: Snapshot,
        load: Callable[[], Awaitable[Received]],
        *,
        target: str | None = None,
        second_pass: bool = False,
        priority: int = 1,
    ) -> bool:
        if session in self.active:
            return False
        self.counter += 1
        self.queue.put_nowait(
            Job(priority, self.counter, session, snapshot, load, target, second_pass)
        )
        self.active.add(session)
        return True

    async def _worker(self) -> None:
        while True:
            job = await self.queue.get()
            try:
                await self._process(job)
            except asyncio.CancelledError:
                self.repository.save(
                    job.session,
                    replace(
                        job.snapshot,
                        phase="error",
                        problem="The service restarted. Please try again.",
                    ),
                )
                raise
            except Exception as error:
                LOG.warning(json.dumps({"event": "rescue_error", "error": type(error).__name__}))
                self.repository.save(
                    job.session,
                    replace(
                        job.snapshot,
                        phase="error",
                        problem="We couldn't finish reading this batch. Please try again.",
                    ),
                )
            finally:
                self.active.discard(job.session)
                self.queue.task_done()

    def _read(self, inputs: Sequence[Input]) -> Reading:
        unique: dict[str, Mail] = {}
        for source in inputs:
            mail = parse_message(source.blob, receiving_server=source.receiver)
            unique.setdefault(mail.id, mail)
        return local_read(tuple(unique.values()), self.classifier)

    def _summarize(self, snapshot: Snapshot, reading: Reading) -> Snapshot:
        notable = tuple(item for item in reading.items if item.status != "aside")
        return replace(
            snapshot,
            read=len(reading.items),
            aside=len(reading.items) - len(notable),
            matched=len(notable),
            outcome=reading.outcome,
            highlights=rows(notable[:6]),
            flood_start=reading.flood.start.isoformat() if reading.flood.start else None,
            flood_end=reading.flood.end.isoformat() if reading.flood.end else None,
            flood_basis=reading.flood.source,
            flood_confidence=reading.flood.confidence,
        )

    async def _process(self, job: Job) -> None:
        start = time.monotonic()
        intake = await job.load()
        unique = tuple({item.blob: item for item in intake.messages}.values())
        if not unique:
            self.repository.save(
                job.session,
                replace(
                    job.snapshot,
                    phase="waiting",
                    held=intake.held,
                    problem=(
                        "Mail is waiting for release in Agentboxd."
                        if intake.held
                        else (
                            "Some forwarded originals were unavailable or exceeded the batch limit."
                            if intake.omitted
                            else "No original email files have arrived yet."
                        )
                    ),
                ),
            )
            return
        mode = self.decisions.mode if job.second_pass else "local"
        snapshot = replace(
            job.snapshot,
            phase="reading",
            count=len(unique),
            mode=mode,
            held=intake.held,
            problem="Some originals were unavailable or exceeded the batch limit."
            if intake.omitted
            else None,
        )
        self.repository.save(job.session, snapshot)
        reading = await asyncio.to_thread(self._read, unique)
        local_ms = round((time.monotonic() - start) * 1000, 2)
        snapshot = self._summarize(snapshot, reading)
        if mode == "gemini":
            snapshot, reading = await self._model(job, snapshot, reading)
        item = next((item for item in reading.items if item.mail.id == job.target), None)
        snapshot = replace(
            snapshot,
            phase="done",
            duration_ms=round((time.monotonic() - start) * 1000, 2),
            challenge_found=(item is not None and item.status != "aside") if job.target else None,
            challenge_model_checked=(item is not None and item.model_checked)
            if job.target
            else None,
        )
        if (intake.held or intake.omitted) and snapshot.outcome == "nothing found":
            snapshot = replace(snapshot, outcome="check these")
        self.repository.save(job.session, snapshot, rows(reading.items), intake.accepted)
        LOG.info(
            json.dumps(
                {
                    "event": "rescue_complete",
                    "source": snapshot.source,
                    "messages": snapshot.read,
                    "mode": snapshot.mode,
                    "local_ms": local_ms,
                    "duration_ms": snapshot.duration_ms,
                }
            )
        )

    async def _model(
        self,
        job: Job,
        snapshot: Snapshot,
        reading: Reading,
    ) -> tuple[Snapshot, Reading]:
        snapshot = replace(snapshot, phase="model")
        self.repository.save(job.session, snapshot, rows(reading.items))
        updated = {item.mail.id: item for item in reading.items}
        candidates = sorted(reading.items, key=model_priority)[:MODEL_MESSAGES]
        model_calls = cached_calls = 0
        deadline = time.monotonic() + 25
        mode = snapshot.mode
        for item in candidates:
            inputs = decision_input(item)
            fingerprint = json.dumps(
                [MODEL_NAME, QUESTION_SET, inputs.subject, inputs.lines],
                ensure_ascii=False,
            ).encode()
            key = hashlib.sha256(fingerprint).hexdigest()
            cached = self.repository.cached(key) if snapshot.source == "replay" else None
            judgment: Judgment | None
            try:
                if cached is not None:
                    judgment = cached
                    cached_calls += 1
                else:
                    async with asyncio.timeout_at(deadline):
                        judgment = await self.budget.request(self.decisions, item)
                    if judgment is not None:
                        model_calls += 1
                        if snapshot.source == "replay":
                            self.repository.remember(key, judgment)
            except (ModelUnavailable, TimeoutError):
                mode = "fallback"
                break
            if judgment is not None:
                updated[item.mail.id] = apply_judgment(item, judgment)
                reading = replace(reading, items=ordered(tuple(updated.values())))
                snapshot = self._summarize(
                    replace(snapshot, model_calls=model_calls, cached_calls=cached_calls),
                    reading,
                )
                self.repository.save(job.session, snapshot)
        return replace(snapshot, mode=mode), reading
