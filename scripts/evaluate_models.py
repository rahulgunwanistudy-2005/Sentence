"""Run an opt-in, synthetic-only live Gemini comparison on a bounded cohort."""

import asyncio
import os
import time
from collections import defaultdict

from scripts.evaluate import RESULTS, bootstrap, dump, evaluate, wilson
from signalkept.adapters.gemini import GeminiDecisions, payload
from signalkept.adapters.local import load_classifier
from signalkept.application.decisions import MODEL_NAME, QUESTION_SET, decision_input
from signalkept.application.rescue import MODEL_MESSAGES
from signalkept.engine.fixtures import DEMO_RECEIVER, Fixture, make_flood
from signalkept.engine.mail import parse_message
from signalkept.engine.rank import (
    Judgment,
    Ranked,
    apply_judgment,
    candidate_lines,
    local_read,
    model_priority,
)

MINUTE_TOKENS = 40_000


class LiveReader:
    def __init__(self, provider: GeminiDecisions) -> None:
        self.provider = provider
        self.next_request = time.monotonic()
        self.calls = 0
        self.tokens = 0

    async def judge(self, item: Ranked) -> Judgment:
        request = decision_input(item)
        estimate = 800 + len(payload(request).encode())
        wait = self.next_request - time.monotonic()
        if wait > 0:
            await asyncio.sleep(wait)
        start = time.monotonic()
        async with asyncio.timeout(12):
            result = await self.provider.judge(request)
        if result is None:
            raise RuntimeError("No live answer was received.")
        self.calls += 1
        self.tokens += result.tokens
        self.next_request = start + max(0.34, max(estimate, result.tokens) * 60 / MINUTE_TOKENS)
        return result


async def measure(
    floods: list[list[Fixture]],
    reader: LiveReader,
    mode: str,
) -> dict[str, object]:
    by_type: dict[str, list[bool]] = defaultdict(list)
    by_lang: dict[str, list[bool]] = defaultdict(list)
    cases: dict[str, list[bool]] = defaultdict(list)
    latencies = []
    empty = []
    kept_harmless: list[float] = []
    misses = []
    checkpoint = reader.calls
    classifier = load_classifier()
    for flood in floods:
        start = time.monotonic()
        mails = [parse_message(item.raw(), receiving_server=DEMO_RECEIVER) for item in flood]
        metadata = dict(zip((mail.id for mail in mails), flood, strict=True))
        if mode == "model_only":
            pending = []
            for mail in mails:
                line = next(iter(candidate_lines(mail)), mail.subject)
                pending.append(Ranked(mail, 0, "aside", "Waiting for Gemini.", line))
            result = {item.mail.id: item for item in pending}
            ready_time = None
        else:
            local = local_read(mails, classifier)
            pending = sorted(local.items, key=model_priority)[:MODEL_MESSAGES]
            result = {item.mail.id: item for item in local.items}
            ready_time = (
                time.monotonic()
                if any(
                    item.status != "aside" and metadata[item.mail.id].is_alert
                    for item in local.items
                )
                else None
            )
        for item in pending:
            decision = await reader.judge(item)
            updated = apply_judgment(item, decision, model_only=mode == "model_only")
            result[item.mail.id] = updated
            if ready_time is None and updated.status != "aside" and metadata[item.mail.id].is_alert:
                ready_time = time.monotonic()
        if ready_time is not None:
            latencies.append((ready_time - start) * 1000)
        if not any(item.is_alert for item in flood):
            empty.append(not any(item.status != "aside" for item in result.values()))
        harmless = 0
        for item in result.values():
            fixture = metadata[item.mail.id]
            kept = item.status != "aside"
            if fixture.is_alert:
                by_type[fixture.kind].append(kept)
                by_lang[fixture.language].append(kept)
                if not kept:
                    misses.append(
                        {
                            "fixture": fixture.identifier,
                            "language": fixture.language,
                            "type": fixture.kind,
                            "reason": item.reason,
                        }
                    )
            elif fixture.kind in {"injection", "spoof"}:
                cases[fixture.kind].append(kept)
            else:
                harmless += int(kept)
        kept_harmless.append(harmless)
    alerts = [case for group in by_type.values() for case in group]
    return {
        "alerts": wilson(sum(alerts), len(alerts)),
        "nothing_hidden": wilson(sum(empty), len(empty)),
        "harmless_kept_per_flood": bootstrap(kept_harmless, "mean"),
        "first_match_compute_ms": bootstrap(latencies, "median"),
        "worst_first_match_compute_ms": round(max(latencies), 4) if latencies else None,
        "by_type": {key: wilson(sum(values), len(values)) for key, values in by_type.items()},
        "by_language": {key: wilson(sum(values), len(values)) for key, values in by_lang.items()},
        "hostile_kept": {key: wilson(sum(values), len(values)) for key, values in cases.items()},
        "model_calls": reader.calls - checkpoint,
        "misses": misses,
    }


async def main() -> None:
    key = os.getenv("GEMINI_API_KEY")
    if not key:
        raise SystemExit("Live evaluation needs a Gemini key in .env.")
    # The cohort is fixed and kept separate from the frozen test report.
    floods = [
        make_flood(960, "dev", count=81, rate=81),
        make_flood(963, "dev", count=81, rate=81, scenario="none"),
        make_flood(969, "dev", count=81, rate=81, scenario="several"),
        make_flood(974, "dev", count=81, rate=81),
        make_flood(980, "dev", count=81, rate=81),
    ]
    provider = GeminiDecisions(key)
    reader = LiveReader(provider)
    try:
        baseline, _ = evaluate(floods, "swiss_keywords")
        local, _ = evaluate(floods, "local")
        model = await measure(floods, reader, "model_only")
        full = await measure(floods, reader, "full")
    except (RuntimeError, TimeoutError, ValueError, KeyError) as error:
        raise SystemExit(f"Live evaluation stopped ({type(error).__name__}).") from None
    finally:
        await provider.close()
    dump(
        RESULTS / "model-results.json",
        {
            "source": "live synthetic development comparison",
            "model": MODEL_NAME,
            "question_set": QUESTION_SET,
            "floods": len(floods),
            "messages": sum(map(len, floods)),
            "input_tokens": reader.tokens,
            "modes": {
                "swiss_keywords": baseline,
                "local": local,
                "model_only": model,
                "full": full,
            },
        },
    )


if __name__ == "__main__":
    asyncio.run(main())
