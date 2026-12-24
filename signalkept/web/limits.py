import time
from collections import defaultdict, deque
from collections.abc import AsyncIterator

from fastapi import HTTPException, Request
from starlette.datastructures import UploadFile
from starlette.formparsers import MultiPartException, MultiPartParser

from signalkept.application.rescue import MAX_BATCH_BYTES, MAX_MESSAGES


class Visits:
    def __init__(self) -> None:
        self.windows: dict[tuple[str, str], deque[float]] = defaultdict(deque)
        self.prune_at = 0.0

    def check(self, client: str, action: str, limit: int, span: int) -> None:
        now = time.monotonic()
        if now >= self.prune_at:
            self.windows = defaultdict(
                deque, {key: times for key, times in self.windows.items() if times[-1] > now - 3600}
            )
            self.prune_at = now + 60
        if len(self.windows) >= 4096 and (client, action) not in self.windows:
            raise HTTPException(429, "The service is busy. Try again shortly.")
        window = self.windows[client, action]
        while window and window[0] <= now - span:
            window.popleft()
        if len(window) >= limit:
            raise HTTPException(429, "Too many attempts. Try again shortly.")
        window.append(now)


async def capped_stream(request: Request, limit: int) -> AsyncIterator[bytes]:
    used = 0
    async for chunk in request.stream():
        used += len(chunk)
        if used > limit:
            raise MultiPartException("This request exceeds the size limit.")
        yield chunk


async def body_bytes(request: Request, limit: int) -> bytes:
    try:
        return b"".join([chunk async for chunk in capped_stream(request, limit)])
    except MultiPartException as error:
        raise HTTPException(413, error.message) from None


async def upload_files(request: Request) -> list[tuple[str, bytes]]:
    if not request.headers.get("content-type", "").startswith("multipart/form-data"):
        raise HTTPException(415, "Choose original .eml or .mbox files.")
    try:
        parser = MultiPartParser(
            request.headers,
            capped_stream(request, MAX_BATCH_BYTES),
            max_files=MAX_MESSAGES,
            max_fields=0,
            max_part_size=MAX_BATCH_BYTES,
        )
        form = await parser.parse()
        try:
            files = [
                (value.filename or "", await value.read())
                for key, value in form.multi_items()
                if key == "files" and isinstance(value, UploadFile)
            ]
        finally:
            await form.close()
    except MultiPartException as error:
        raise HTTPException(413, error.message) from None
    if not files:
        raise HTTPException(400, "Choose at least one email file.")
    return files
