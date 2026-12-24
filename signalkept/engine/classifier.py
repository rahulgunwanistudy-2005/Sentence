"""Portable inference for a compact calibrated character n-gram model."""

import math
import re
from collections import Counter
from dataclasses import dataclass

from .mail import Mail
from .signals import event_strength, reset_request, signup, suspicious_instruction

_SPACE = re.compile(r"\s+")
_STABLE = re.compile(r"https?://\S+|\b\d[\d.,:-]*\b", re.I)


def normalize(text: str) -> str:
    return _SPACE.sub(" ", _STABLE.sub("#", text.casefold())).strip()


def features(subject: str, body: str, list_mail: bool, limited: bool) -> dict[str, float]:
    head = f" {normalize(subject)[:180]} "
    text = f" {normalize(body)[:520]} "
    ngrams: Counter[str] = Counter()
    for width in (3, 4):
        ngrams.update(head[index : index + width] for index in range(len(head) - width + 1))
        ngrams.update(text[index : index + width] for index in range(len(text) - width + 1))
    norm = math.sqrt(sum(value * value for value in ngrams.values())) or 1.0
    result = {key: value / norm for key, value in ngrams.items()}
    result.update(
        {
            "$list": float(list_mail),
            "$limited": float(limited),
            "$signup": float(signup(subject) or signup(body[:300])),
            "$reset": float(reset_request(subject) or reset_request(body[:500])),
            "$event": max(event_strength(line) for line in [subject, *body[:3500].splitlines()]),
            "$directive": float(suspicious_instruction(body[:2000])),
        }
    )
    return result


def sigmoid(logit: float) -> float:
    return 1 / (1 + math.exp(-max(-45, min(45, logit))))


@dataclass(frozen=True, slots=True)
class Classifier:
    weights: dict[str, float]
    bias: float
    slope: float
    offset: float
    review_threshold: float
    found_threshold: float

    def score(self, subject: str, body: str, list_mail: bool, limited: bool) -> float:
        sample = features(subject, body, list_mail, limited)
        logit = self.bias + sum(self.weights.get(key, 0.0) * value for key, value in sample.items())
        return sigmoid(self.slope * logit + self.offset)

    def probability(self, message: Mail) -> float:
        return self.score(message.subject, message.body, message.list_mail, message.limited)
