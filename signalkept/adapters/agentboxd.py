import asyncio
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any
from urllib.parse import quote

import httpx

from signalkept.application.rescue import MAX_BATCH_BYTES, MAX_MESSAGES, Input, Received

from .files import unpack_eml

BASE_URL = "https://api.agentboxd.com/v1/"
EVENTS = {"message.received", "message.enriched", "message.released"}
SERVICE_BATCHES = 30


def verify_signature(signature: str, timestamp: str, body: bytes, secret: str) -> bool:
    from agentboxd import verify_webhook

    return bool(verify_webhook(signature, timestamp, body, secret))


def webhook_target(event: dict[str, Any]) -> tuple[str, str] | None:
    if event.get("type") not in EVENTS or not isinstance(event.get("data"), dict):
        return None
    data = event["data"]
    message = data.get("message") or {}
    inbox = data.get("inbox") or {}
    if not isinstance(message, dict) or not isinstance(inbox, dict):
        return None
    inbox_id = data.get("inbox_id") or inbox.get("id") or message.get("inbox_id")
    message_id = data.get("message_id") or message.get("id")
    if not isinstance(inbox_id, str) or not isinstance(message_id, str):
        return None
    return inbox_id, message_id


@dataclass(frozen=True, slots=True)
class Inbox:
    id: str
    address: str


class Agentboxd:
    def __init__(
        self,
        read_key: str,
        create_key: str = "",
        send_key: str = "",
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        self.read_key = read_key
        self.create_key = create_key
        self.send_key = send_key
        self.http = httpx.AsyncClient(
            base_url=BASE_URL,
            timeout=8,
            transport=transport,
            follow_redirects=False,
        )

    @staticmethod
    def _headers(key: str, request_key: str = "") -> dict[str, str]:
        headers = {"Authorization": f"Bearer {key}"}
        if request_key:
            headers["Idempotency-Key"] = request_key
        return headers

    async def create_inbox(self) -> Inbox:
        response = await self.http.post(
            "inboxes",
            headers=self._headers(self.create_key),
            json={"ttl_seconds": 86_400},
        )
        response.raise_for_status()
        data = response.json()
        data = data.get("data", data)
        return Inbox(str(data["id"]), str(data.get("address") or data["email"]))

    async def _raw(self, message_id: str) -> bytes | None:
        path = f"messages/{quote(message_id, safe='')}/raw"
        async with self.http.stream("GET", path, headers=self._headers(self.read_key)) as response:
            if response.status_code == 409:
                return None
            response.raise_for_status()
            raw = bytearray()
            async for chunk in response.aiter_bytes():
                raw.extend(chunk)
                if len(raw) > MAX_BATCH_BYTES:
                    raise ValueError("Agentboxd original exceeds batch limit.")
            return bytes(raw)

    async def _inbound(self, inbox: str) -> tuple[list[dict[str, Any]], bool]:
        cursor: str | None = None
        records: dict[str, dict[str, Any]] = {}
        for _ in range(SERVICE_BATCHES):
            params: dict[str, str | int] = {"direction": "inbound", "limit": SERVICE_BATCHES}
            if cursor:
                params["cursor"] = cursor
            response = await self.http.get(
                f"inboxes/{quote(inbox, safe='')}/messages",
                params=params,
                headers=self._headers(self.read_key),
            )
            response.raise_for_status()
            body = response.json()
            for record in body.get("data", []):
                records.setdefault(str(record["id"]), record)
            next_cursor = body.get("next_cursor")
            if not next_cursor:
                return list(records.values())[:SERVICE_BATCHES], len(records) > SERVICE_BATCHES
            if next_cursor == cursor or len(records) >= SERVICE_BATCHES:
                break
            cursor = next_cursor
        return list(records.values())[:SERVICE_BATCHES], True

    async def collect(self, inbox_id: str) -> Received:
        records, omitted = await self._inbound(inbox_id)
        originals: dict[bytes, Input] = {}
        processed: list[str] = []
        held = size = 0
        for record in records:
            if record.get("withheld"):
                held += 1
                continue
            message_id = str(record["id"])
            try:
                raw = await self._raw(message_id)
                if raw is None:
                    held += 1
                    continue
                extracted = await asyncio.to_thread(unpack_eml, raw)
            except (ValueError, RecursionError):
                omitted = True
                continue
            if not extracted:
                omitted = True
                continue
            fully_read = True
            for original in extracted:
                if original in originals:
                    continue
                if (
                    not original
                    or len(original) > 512_000
                    or size + len(original) > MAX_BATCH_BYTES
                    or len(originals) >= MAX_MESSAGES
                ):
                    omitted = True
                    fully_read = False
                    continue
                originals[original] = Input(original)
                size += len(original)
            if fully_read:
                processed.append(message_id)
        return Received(tuple(originals.values()), held, omitted, tuple(processed))

    async def draft(
        self,
        inbox: str,
        recipient: str,
        key: str,
        subject: str,
        text: str,
    ) -> tuple[str, str]:
        path = f"inboxes/{quote(inbox, safe='')}/drafts"
        response = await self.http.post(
            path,
            headers=self._headers(self.send_key, key),
            json={"to": [recipient], "subject": subject, "text": text},
        )
        response.raise_for_status()
        draft = response.json()
        draft = draft.get("data", draft)
        return str(draft["id"]), str(draft["content_sha256"])

    async def send(self, inbox: str, draft: Mapping[str, str], key: str) -> None:
        path = f"inboxes/{quote(inbox, safe='')}/drafts/{quote(draft['draft'], safe='')}/send"
        response = await self.http.post(
            path,
            headers=self._headers(self.send_key, key),
            json={"expected_content_sha256": draft["checksum"]},
        )
        response.raise_for_status()

    async def close(self) -> None:
        await self.http.aclose()
