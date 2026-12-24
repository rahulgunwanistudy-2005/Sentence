"""Train a sparse logistic model and fit a held-family Platt calibration."""

import json
import math
import random
from collections import defaultdict
from dataclasses import asdict, replace
from pathlib import Path

from signalkept.engine.classifier import Classifier, features, sigmoid
from signalkept.engine.fixtures import GREETINGS, SUBJECTS, Split, benchmark_floods, make_flood

ARTIFACT = Path("signalkept/engine/local-model.json")


def samples(split: Split) -> list[tuple[dict[str, float], int, int]]:
    items: dict[tuple[str, str, bool, bool, int], int] = defaultdict(int)
    base = 300 if split == "train" else 600
    for seed in range(base, base + 90):
        for mail in make_flood(seed, split, count=144, adversarial=False):
            y = int(mail.is_alert)
            subject = SUBJECTS[mail.language][seed % 3]
            greeting = GREETINGS[mail.language]
            body = mail.body.removeprefix(greeting).strip()
            bulk = mail.kind in {"signup", "newsletter"}
            # Use shared greetings and generic subjects on both classes. Each
            # positive also has to be recognizable from the event line alone.
            rendered = f"{greeting}\n\n{body}" if seed % 2 else body
            items[(subject, rendered, bulk, False, y)] += 1
            if y:
                items[(subject, greeting, False, False, 0)] += 1
    return [
        (features(subject, body, list_mail, limited), y, count)
        for (subject, body, list_mail, limited, y), count in items.items()
    ]


def logit(row: dict[str, float], weights: dict[str, float], bias: float) -> float:
    return bias + sum(weights.get(key, 0.0) * value for key, value in row.items())


def tune_review_threshold(classifier: Classifier) -> Classifier:
    known: dict[tuple[str, str, bool, bool], float] = {}
    alerts: list[float] = []
    benign: list[float] = []
    for flood in benchmark_floods("dev"):
        for item in flood:
            if item.kind in {"injection", "spoof"}:
                continue
            key = (item.subject, item.body, item.kind in {"signup", "newsletter"}, False)
            if key not in known:
                known[key] = classifier.score(*key)
            (alerts if item.is_alert else benign).append(known[key])
    thresholds = sorted({classifier.review_threshold, 0.015, 0.025, 0.04, 0.08, 0.15, 0.25, 0.35})
    search = [
        (sum(x < value for x in alerts), sum(x >= value for x in benign), value)
        for value in thresholds
    ]
    feasible = [entry for entry in search if entry[0] <= len(alerts) * 0.05]
    if feasible:
        _, _, threshold = min(
            feasible, key=lambda candidate: (candidate[1], candidate[0], candidate[2])
        )
    else:
        _, _, threshold = min(search)
    return replace(classifier, review_threshold=threshold)


def train() -> Classifier:
    training = samples("train")
    weights: dict[str, float] = defaultdict(float)
    history: dict[str, float] = defaultdict(lambda: 0.05)
    bias = 0.0
    bias_history = 1.0
    rng = random.Random(714)
    for _ in range(65):
        rng.shuffle(training)
        for row, y, _ in training:
            error = sigmoid(logit(row, weights, bias)) - y
            for key, value in row.items():
                gradient = error * value + 0.005 * weights[key]
                history[key] += gradient**2
                weights[key] -= 0.24 * gradient / math.sqrt(history[key])
            bias_history += error**2
            bias -= 0.24 * error / math.sqrt(bias_history)
    calibration = [(logit(row, weights, bias), y, count) for row, y, count in samples("calibrate")]
    slope, offset = 1.0, 0.0
    total = sum(count for _, _, count in calibration)
    for _ in range(1000):
        d_slope = 0.002 * (slope - 1)
        d_offset = 0.0
        for x, y, count in calibration:
            error = (sigmoid(x * slope + offset) - y) * count / total
            d_slope += error * x
            d_offset += error
        slope = max(0.2, slope - 0.35 * d_slope)
        offset -= 0.35 * d_offset
    positive = sorted(sigmoid(x * slope + offset) for x, y, _ in calibration if y)
    # Aim to retain at least 95% of calibration alert variants. A single weak
    # variant should not force every low-score personal note into review.
    review = max(0.005, min(0.4, positive[int(len(positive) * 0.05)] * 0.9))
    result = Classifier(
        {key: round(value, 7) for key, value in sorted(weights.items()) if abs(value) >= 0.0005},
        round(bias, 7),
        round(slope, 7),
        round(offset, 7),
        round(review, 7),
        0.68,
    )
    print(f"Trained on {len(training)} text variants, calibrated on {len(calibration)} variants.")
    return tune_review_threshold(result)


if __name__ == "__main__":
    ARTIFACT.write_text(
        json.dumps(asdict(train()), ensure_ascii=False, separators=(",", ":")) + "\n"
    )
