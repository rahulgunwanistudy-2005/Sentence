"""Regenerate benchmark reports. Development is the default split."""

import argparse
import hashlib
import json
import platform
import random
import statistics
import time
from collections import defaultdict
from pathlib import Path
from typing import Any

from signalkept.adapters.local import ARTIFACT, load_classifier
from signalkept.engine.baseline import SWISS_WORDS, swiss_keywords
from signalkept.engine.fixtures import DEMO_RECEIVER, PROFILES, Fixture, Split, benchmark_floods
from signalkept.engine.mail import parse_message
from signalkept.engine.rank import local_read

RESULTS = Path("eval")
MANIFEST = RESULTS / "test-manifest.json"


def wilson(success: int, total: int) -> dict[str, object]:
    if not total:
        return {"found": success, "total": total, "ci95": None}
    p = success / total
    z = 1.959963984540054
    denominator = 1 + z**2 / total
    middle = (p + z**2 / (2 * total)) / denominator
    width = z * ((p * (1 - p) + z**2 / (4 * total)) / total) ** 0.5 / denominator
    return {
        "found": success,
        "total": total,
        "ci95": [round(max(0, middle - width), 4), round(min(1, middle + width), 4)],
    }


def bootstrap(values: list[float], method: str) -> dict[str, object] | None:
    if not values:
        return None
    estimate = {"mean": statistics.mean, "median": statistics.median}[method]
    rng = random.Random(1701)
    distribution = sorted(estimate(rng.choices(values, k=len(values))) for _ in range(1200))
    return {
        method: round(estimate(values), 4),
        "n": len(values),
        "ci95": [round(distribution[30], 4), round(distribution[1169], 4)],
    }


def digest_flood(flood: list[Fixture]) -> str:
    fingerprint = hashlib.sha256()
    for item in flood:
        fingerprint.update(
            json.dumps(
                [item.identifier, item.kind, item.language, item.family],
                ensure_ascii=False,
            ).encode()
        )
        fingerprint.update(b"\0")
        fingerprint.update(item.raw())
        fingerprint.update(b"\0")
    return fingerprint.hexdigest()


def manifest() -> dict[str, object]:
    floods = benchmark_floods("test")
    return {
        "split": "test",
        "digest": "sha256",
        "floods": [{"count": len(flood), "sha256": digest_flood(flood)} for flood in floods],
    }


def evaluate(
    floods: list[list[Fixture]],
    mode: str,
) -> tuple[dict[str, object], list[str]]:
    classifier = load_classifier() if mode == "local" else None
    durations: list[float] = []
    verified_hostile = 0
    successes: list[bool] = []
    empty: list[bool] = []
    false_counts: list[float] = []
    first_times: list[float] = []
    by_language: dict[str, list[bool]] = defaultdict(list)
    by_type: dict[str, list[bool]] = defaultdict(list)
    adversarial: dict[str, list[bool]] = defaultdict(list)
    misses = []
    for flood in floods:
        truth = {item.identifier for item in flood if item.is_alert}
        first = None
        kept: set[str] = set()
        explanations: dict[str, str] = {}
        if classifier is None:
            start = time.perf_counter()
            for item in flood:
                if swiss_keywords(item.subject, item.body):
                    kept.add(item.identifier)
                    if first is None and item.identifier in truth:
                        first = (time.perf_counter() - start) * 1000
        else:
            raw = [item.raw() for item in flood]
            start = time.perf_counter()
            messages = [parse_message(value, receiving_server=DEMO_RECEIVER) for value in raw]
            id_map = dict(zip((mail.id for mail in messages), flood, strict=True))
            reading = local_read(messages, classifier)
            for ranked in reading.items:
                fixture = id_map[ranked.mail.id]
                if ranked.status != "aside":
                    kept.add(fixture.identifier)
                explanations[fixture.identifier] = ranked.reason
                if fixture.kind in {"spoof", "injection"}:
                    verified_hostile += ranked.mail.authentication.status == "aligned"
            if kept & truth:
                first = (time.perf_counter() - start) * 1000
        durations.append((time.perf_counter() - start) * 1000)
        if first is not None:
            first_times.append(first)
        false_counts.append(
            sum(
                item.identifier in kept
                and not item.is_alert
                and item.kind not in {"injection", "spoof"}
                for item in flood
            )
        )
        if not truth:
            empty.append(not kept)
        for item in flood:
            if item.kind in {"injection", "spoof"}:
                adversarial[item.kind].append(item.identifier in kept)
            if not item.is_alert:
                continue
            found = item.identifier in kept
            successes.append(found)
            by_language[item.language].append(found)
            by_type[item.kind].append(found)
            if not found:
                cause = explanations.get(
                    item.identifier, "None of the four English search terms matched."
                )
                misses.append(f"- `{item.identifier}` ({item.language}, {item.kind}). {cause}")

    def rates(groups: dict[str, list[bool]]) -> dict[str, object]:
        return {name: wilson(sum(items), len(items)) for name, items in groups.items()}

    return {
        "alerts": wilson(sum(successes), len(successes)),
        "by_language": rates(by_language),
        "by_type": rates(by_type),
        "nothing_hidden": wilson(sum(empty), len(empty)),
        "hostile_kept": rates(adversarial),
        "harmless_kept_per_flood": bootstrap(false_counts, "mean"),
        "first_match_compute_ms": bootstrap(first_times, "median"),
        "batch_compute_ms": bootstrap(durations, "median"),
        "hostile_marked_authenticated": verified_hostile if classifier else None,
        "worst_first_match_compute_ms": round(max(first_times), 4) if first_times else None,
    }, misses


def dump(path: Path, data: dict[str, Any]) -> None:
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + "\n")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--quick", action="store_true")
    parser.add_argument("--freeze", action="store_true")
    parser.add_argument("--require-recall", type=float)
    args = parser.parse_args()
    if args.freeze:
        if MANIFEST.exists():
            raise SystemExit("The frozen test manifest already exists.")
        dump(MANIFEST, manifest())
        return
    if manifest() != json.loads(MANIFEST.read_text()):
        raise SystemExit("Frozen test data changed.")
    split: Split = "dev"
    floods = benchmark_floods(split, quick=args.quick)
    baseline, misses = evaluate(floods, "swiss_keywords")
    local, local_misses = (
        evaluate(floods, "local") if ARTIFACT.is_file() else ({"status": "pending engine"}, [])
    )
    counts, rates = zip(*PROFILES, strict=True)
    report = {
        "dataset": "synthetic",
        "split": split,
        "floods": len(floods),
        "messages": sum(map(len, floods)),
        "computer": f"{platform.system()} {platform.machine()}",
        "intervals": "Wilson for proportions; seeded bootstrap over floods for means and medians.",
        "profiles": {
            "mean_messages": statistics.mean(counts),
            "mean_per_hour": statistics.mean(rates),
            "min_per_hour": min(rates),
            "max_per_hour": max(rates),
        },
        "modes": {
            "swiss_keywords": {"terms": SWISS_WORDS, **baseline},
            "local": local,
            "model_only": {"status": "pending live model calls"},
            "full": {"status": "pending live model calls"},
        },
    }
    if not args.quick:
        dump(RESULTS / "results.json", report)
        (RESULTS / "MISSES.md").write_text(
            "# Development misses\n\n## Swiss keyword baseline\n\n"
            + ("\n".join(misses) or "None in this run.")
            + "\n\n## Local classifier\n\n"
            + ("\n".join(local_misses) or "None in this run.")
            + "\n"
        )
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if args.require_recall is not None:
        alerts = local.get("alerts")
        if not isinstance(alerts, dict) or not alerts["total"]:
            raise SystemExit("No local benchmark results.")
        if alerts["found"] / alerts["total"] < args.require_recall:
            raise SystemExit("Local recall fell below the CI gate.")


if __name__ == "__main__":
    main()
