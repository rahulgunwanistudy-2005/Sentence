"""Small Phase 0 checks that never print credentials, raw mail, or API errors."""

import argparse
import json
import os
import sys
import time
from email import policy
from email.parser import BytesParser
from urllib.error import HTTPError
from urllib.parse import quote
from urllib.request import Request, urlopen

TEST_SUBJECT = "SignalKept test original"
TEST_LINE = "Your fictional transfer was approved."
# Cloudflare in front of the hosted demo rejects the default Python-urllib agent.
USER_AGENT = "signalkept-probe/1.0"


def agentboxd() -> dict[str, object]:
    key = os.environ.get("AGENTBOXD_READ_KEY")
    message_id = os.environ.get("AGENTBOXD_PROBE_MESSAGE_ID")
    if not key or not message_id:
        raise SystemExit("Set AGENTBOXD_READ_KEY and AGENTBOXD_PROBE_MESSAGE_ID in .env.")
    path = quote(message_id, safe="")
    request = Request(
        f"https://api.agentboxd.com/v1/messages/{path}/raw",
        headers={"Authorization": f"Bearer {key}"},
    )
    try:
        with urlopen(request, timeout=15) as response:
            raw = response.read(2_000_001)
    except HTTPError as error:
        if error.code == 409:
            raise SystemExit(
                "Original mail is withheld. Release the synthetic check in Agentboxd."
            ) from None
        raise SystemExit(f"Agentboxd read failed with HTTP {error.code}.") from None
    if len(raw) > 2_000_000:
        raise SystemExit("Synthetic probe exceeded its size limit.")
    message = BytesParser(policy=policy.default).parsebytes(raw)
    for part in list(message.walk())[1:]:
        if part.get("Subject") != TEST_SUBJECT:
            continue
        body = part.get_body(preferencelist=("plain",))
        if body is not None and TEST_LINE in body.get_content():
            return {"source": "agentboxd", "attached_original": True}
    raise SystemExit("Synthetic attached original was not present.")


def gemini() -> dict[str, object]:
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        raise SystemExit("Set GEMINI_API_KEY in .env.")
    from google import genai

    try:
        with genai.Client(
            api_key=key, http_options={"api_version": "v1beta", "timeout": 10000}
        ) as client:
            result = client.decisions.create(
                model="gemini-decision-2",
                input=TEST_LINE,
                questions={
                    "completed": {
                        "type": "noul",
                        "instructions": "Does the text report an approved money transfer?",
                    }
                },
            )
        score = result.answers["completed"].noul
        if not isinstance(score, (float, int)) or not 0 <= score <= 1:
            raise ValueError
    except Exception as error:
        raise SystemExit(f"Gemini probe failed ({type(error).__name__}).") from None
    return {"source": "gemini-decision-2", "received_probability": True}


def sse(url: str) -> dict[str, object]:
    times: list[float] = []
    request = Request(
        f"{url.rstrip('/')}/api/probe/events", headers={"User-Agent": USER_AGENT}
    )
    with urlopen(request, timeout=8) as response:
        if response.headers.get_content_type() != "text/event-stream":
            raise SystemExit("Expected text/event-stream.")
        for value in (b"data: 1", b"data: 2"):
            if response.readline().strip() != b"event: probe":
                raise SystemExit("Unexpected event type.")
            if response.readline().strip() != value or response.readline().strip():
                raise SystemExit("Unexpected event frame.")
            times.append(time.monotonic())
    gap = round(times[1] - times[0], 3)
    if gap < 0.4:
        raise SystemExit("Events arrived together. Check response buffering.")
    return {"source": "sse", "seconds_between_events": gap}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("check", choices=("agentboxd", "gemini", "sse"))
    parser.add_argument("url", nargs="?", default="http://127.0.0.1:8000")
    args = parser.parse_args()
    try:
        result = {"agentboxd": agentboxd, "gemini": gemini, "sse": lambda: sse(args.url)}[
            args.check
        ]()
    except OSError as error:
        print(f"Connection failed ({type(error).__name__}).", file=sys.stderr)
        raise SystemExit(1) from None
    print(json.dumps(result))


if __name__ == "__main__":
    main()
