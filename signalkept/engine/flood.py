from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime, timedelta
from math import sqrt

from .mail import Mail
from .signals import reset_request, signup

WINDOW_SECONDS = 300
LOOKBACK = timedelta(minutes=10)


@dataclass(frozen=True, slots=True)
class Baseline:
    mean_hourly: float
    known_domains: frozenset[str]


@dataclass(frozen=True, slots=True)
class Flood:
    start: datetime | None
    end: datetime | None
    confidence: str
    source: str
    peak_hourly: float
    signup_share: float
    novel_domain_share: float | None

    def contains(self, message: Mail) -> bool:
        if self.start is None or self.end is None or message.arrival is None:
            return True
        return self.start - LOOKBACK <= message.arrival <= self.end


def detect(messages: Sequence[Mail], history: Baseline | None = None) -> Flood:
    dated = sorted(
        ((mail.arrival, mail) for mail in messages if mail.arrival is not None),
        key=lambda item: item[0],
    )
    source = "inbox baseline" if history else "batch arrival rate"
    if len(dated) < 6:
        return Flood(None, None, "insufficient", source, 0.0, 0.0, None)
    noise = [
        int(mail.list_mail or signup(mail.subject) or reset_request(mail.subject))
        for _, mail in dated
    ]
    prefix = [0]
    for value in noise:
        prefix.append(prefix[-1] + value)
    stamps = [date.timestamp() for date, _ in dated]
    hourly_threshold = 72.0
    if history is not None:
        window_mean = max(0, history.mean_hourly) / 12.0
        hourly_threshold = max(48, 12 * (window_mean + 4 * sqrt(window_mean + 1)))
    start_index = end_index = None
    left = 0
    peak = 0.0
    for right, stamp in enumerate(stamps):
        while stamp - stamps[left] > WINDOW_SECONDS:
            left += 1
        size = right - left + 1
        rate = size * 12.0
        peak = max(peak, rate)
        noise_share = (prefix[right + 1] - prefix[left]) / size
        if rate >= hourly_threshold and size >= 6 and (noise_share >= 0.33 or rate >= 180):
            start_index = left if start_index is None else start_index
            end_index = right
    if start_index is None or end_index is None:
        return Flood(None, None, "low", source, peak, 0.0, None)
    size = end_index - start_index + 1
    noise_share = (prefix[end_index + 1] - prefix[start_index]) / size
    domains = {mail.domain for _, mail in dated[start_index : end_index + 1] if mail.domain}
    novelty = None
    if history is not None and domains:
        novelty = len(domains - history.known_domains) / len(domains)
    strong = peak >= hourly_threshold * 1.6 and (noise_share >= 0.5 or (novelty or 0) >= 0.5)
    return Flood(
        dated[start_index][0],
        dated[end_index][0],
        "high" if strong else "moderate",
        source,
        peak,
        noise_share,
        novelty,
    )
