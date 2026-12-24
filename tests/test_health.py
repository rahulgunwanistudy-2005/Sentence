from fastapi.testclient import TestClient

from signalkept.web.app import app


def test_health_and_readiness() -> None:
    with TestClient(app) as client:
        assert client.get("/healthz").json() == {"status": "ok"}
        assert client.get("/readyz").json()["status"] == "ready"


def test_probe_stream_response() -> None:
    with TestClient(app) as client:
        response = client.get("/api/probe/events")
        assert response.headers["content-type"].startswith("text/event-stream")
        assert response.text == "event: probe\ndata: 1\n\nevent: probe\ndata: 2\n\n"
