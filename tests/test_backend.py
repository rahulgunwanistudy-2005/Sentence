import asyncio
import hashlib
import hmac
import time
from email import policy
from email.message import EmailMessage

import httpx
import pytest
from fastapi.testclient import TestClient

from signalkept.adapters.agentboxd import Agentboxd, verify_signature, webhook_target
from signalkept.adapters.local import load_classifier
from signalkept.adapters.replay import replay
from signalkept.adapters.store import SQLiteRescues
from signalkept.application.decisions import DecisionInput
from signalkept.application.rescue import Received, RescueQueue, Snapshot
from signalkept.engine.rank import Judgment
from signalkept.web.app import app

RAW = (
    b"From: post@fiction.example\r\nSubject: Security notice\r\n"
    b"\r\nA new device signed in to your account."
)


@pytest.fixture
def client(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setenv("SIGNALKEPT_DB", ":memory:")
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("AGENTBOXD_READ_KEY", raising=False)
    with TestClient(app) as connected:
        yield connected


def test_replay_stream_and_every_item_are_real(client: TestClient) -> None:
    session = client.post("/demo/reset", json={"scenario": "one"}).json()["id"]
    response = client.get(f"/api/rescue/{session}/events")
    assert response.status_code == 200
    assert "Your bank transfer was approved." in response.text
    result = client.get(f"/api/rescue/{session}").json()
    assert result["phase"] == "done"
    assert result["read"] == 600
    assert result["aside"] + result["matched"] == 600
    assert result["mode"] == "local"
    assert result["outcome"] == "found"
    assert client.get(f"/api/rescue/{session}/messages?status=aside").json()["total"] == 599
    assert "frame-ancestors 'none'" in response.headers["content-security-policy"]


def test_upload_receives_once_and_rejects_archives(client: TestClient) -> None:
    def send(data: bytes, key: str) -> httpx.Response:
        return client.post(
            "/api/upload",
            files=[("files", ("test.eml", data, "message/rfc822"))],
            headers={"Idempotency-Key": key},
        )

    first = send(RAW, "u" * 36)
    assert first.status_code == 202
    second = send(RAW, "u" * 36)
    assert second.json() == first.json()
    assert send(RAW + b" Changed", "u" * 36).status_code == 409
    assert send(b"PK\x03\x04fake", "a" * 36).status_code == 400
    session = first.json()["id"]
    assert "unknown" in client.get(f"/api/rescue/{session}/events").text


def test_custom_flood_reports_ground_truth_after_reading(client: TestClient) -> None:
    response = client.post(
        "/api/challenge",
        json={
            "subject": "A message for tomorrow",
            "body": "Bring a second notebook.",
            "consent": True,
        },
    )
    assert response.status_code == 202
    session = response.json()["id"]
    client.get(f"/api/rescue/{session}/events")
    result = client.get(f"/api/rescue/{session}").json()
    assert isinstance(result["challenge_found"], bool)
    assert result["challenge_model_checked"] is False


class BrokenDecisions:
    mode = "gemini"

    async def judge(self, request: DecisionInput) -> Judgment | None:
        raise ConnectionError


def test_model_disconnect_preserves_local_results() -> None:
    async def run() -> None:
        repository = SQLiteRescues(":memory:")
        queue = RescueQueue(repository, load_classifier(), BrokenDecisions())
        initial = Snapshot("replay")
        repository.create("session", initial)
        queue.start()

        async def load() -> Received:
            return replay("one")[0]

        queue.enqueue("session", initial, load, second_pass=True)
        await asyncio.wait_for(queue.queue.join(), 8)
        await queue.close()
        saved = repository.get("session")
        assert saved is not None
        assert saved[1].mode == "fallback"
        assert saved[1].outcome == "found"
        assert saved[1].model_calls == 0
        repository.db.close()

    asyncio.run(run())


def test_agentboxd_read_contract_with_synthetic_forward() -> None:
    original = EmailMessage(policy=policy.SMTP)
    original["Subject"] = "Synthetic original"
    original["From"] = "post@fiction.example"
    original.set_content("The transfer cleared.")
    outer = EmailMessage(policy=policy.SMTP)
    outer.set_content("Forwarded as an attachment.")
    outer.add_attachment(original)

    def transport(request: httpx.Request) -> httpx.Response:
        assert request.headers["authorization"] == "Bearer read"
        if request.url.path == "/v1/inboxes/test/messages":
            return httpx.Response(
                200,
                json={
                    "data": [
                        {"id": "held", "withheld": {"reason": "partially_screened"}},
                        {"id": "new"},
                    ],
                    "next_cursor": None,
                },
            )
        assert request.url.path == "/v1/messages/new/raw"
        return httpx.Response(200, content=outer.as_bytes())

    async def run() -> None:
        provider = Agentboxd("read", transport=httpx.MockTransport(transport))
        result = await provider.collect("test")
        await provider.close()
        assert result.held == 1
        assert len(result.messages) == 1
        assert b"Subject: Synthetic original" in result.messages[0].blob
        assert result.messages[0].receiver is None
        assert result.accepted == ("new",)

    asyncio.run(run())


def test_agentboxd_raw_signature_checks_and_event_shapes() -> None:
    body = b'{"type":"message.received"}'
    now = str(int(time.time()))
    signature = hmac.new(b"secret", now.encode() + b"." + body, hashlib.sha256).hexdigest()
    assert verify_signature(signature, now, body, "secret")
    assert not verify_signature(signature, now, body + b" ", "secret")
    assert webhook_target(
        {
            "type": "message.released",
            "data": {"inbox": {"id": "a"}, "message": {"id": "b"}},
        }
    ) == ("a", "b")
    assert webhook_target(
        {
            "type": "message.enriched",
            "data": {"inbox_id": "a", "message_id": "b"},
        }
    ) == ("a", "b")


def test_inbound_receipts_survive_restart_and_finish_with_result(tmp_path) -> None:
    path = str(tmp_path / "rescue.sqlite")
    store = SQLiteRescues(path)
    initial = Snapshot("rescue", phase="waiting")
    store.create("session", initial, inbox="inbox")
    store.register_inbound("session", "message")
    store.db.close()
    reopened = SQLiteRescues(path)
    assert reopened.due_inboxes() == [("session", "inbox", initial)]
    reopened.save("session", Snapshot("rescue", phase="done"), (), ("message",))
    reopened.register_inbound("session", "message")
    assert not reopened.due_inboxes()
    assert reopened.notice("received:session:message") == {"read": "true"}
    reopened.db.close()
