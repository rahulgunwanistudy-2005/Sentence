from collections import defaultdict
from collections.abc import Sequence
from dataclasses import dataclass, replace
from typing import Literal

from .classifier import Classifier, normalize
from .flood import Baseline, Flood, detect
from .mail import Mail
from .signals import event_strength, quote_clues, reset_request, signup, suspicious_instruction

Status = Literal["found", "check", "aside"]
Outcome = Literal["found", "check these", "nothing found"]


@dataclass(frozen=True, slots=True)
class Ranked:
    mail: Mail
    score: float
    status: Status
    reason: str
    quote: str
    group: str | None = None
    model_checked: bool = False


@dataclass(frozen=True, slots=True)
class Judgment:
    completed: float
    significant: float
    invitation: float
    suspicious: float
    phone_or_link: float
    line_index: int | None
    tokens: int = 0


@dataclass(frozen=True, slots=True)
class Reading:
    flood: Flood
    items: tuple[Ranked, ...]

    @property
    def outcome(self) -> Outcome:
        if any(item.status == "found" for item in self.items):
            return (
                "found"
                if sum(item.status != "aside" for item in self.items) == 1
                else "check these"
            )
        if any(item.status == "check" for item in self.items):
            return "check these"
        return "nothing found"


def candidate_lines(mail: Mail) -> tuple[str, ...]:
    lines = [line.strip() for line in mail.body.splitlines() if line.strip()]
    lines.append(mail.subject)
    distinct = list(dict.fromkeys(line for line in lines if len(line) <= 440))
    if not distinct and mail.subject:
        distinct = [mail.subject]
    return tuple(
        sorted(
            distinct,
            key=lambda line: max(event_strength(line), float(quote_clues(line))),
            reverse=True,
        )[:8]
    )


def _initial(mail: Mail, score: float, classifier: Classifier, flood: Flood) -> Ranked:
    lines = candidate_lines(mail)
    quote = lines[0] if lines else ""
    message_start = f"{mail.subject}\n{mail.body[:2000]}"
    if suspicious_instruction(message_start):
        return Ranked(mail, score, "check", "Contains an instruction that deserves caution.", quote)
    if mail.limited:
        return Ranked(mail, score, "check", "Some of this email could not be read.", quote)
    if score >= classifier.found_threshold and mail.authentication.status == "aligned":
        return Ranked(mail, score, "found", "Reports activity from an authenticated sender.", quote)
    if score >= classifier.review_threshold:
        return Ranked(mail, score, "check", "May report an action or account change.", quote)
    if not flood.contains(mail):
        return Ranked(mail, score, "aside", "Outside the estimated flood window.", quote)
    if mail.list_mail or signup(message_start):
        return Ranked(mail, score, "aside", "Looks like a mailing list or sign-up.", quote)
    if reset_request(message_start):
        return Ranked(mail, score, "aside", "Looks like a request to reset a password.", quote)
    return Ranked(mail, score, "aside", "Little evidence of an account change.", quote)


def _group(items: list[Ranked]) -> None:
    groups: dict[tuple[str, str, str], list[int]] = defaultdict(list)
    for index, item in enumerate(items):
        if item.status != "aside":
            continue
        text = f"{item.mail.subject}\n{item.mail.body[:420]}"
        if reset_request(text):
            kind, scope = "Reset requests", item.mail.domain
        elif item.mail.list_mail or signup(text):
            kind, scope = "Sign-ups and newsletters", ""
        else:
            continue
        groups[kind, scope, normalize(item.mail.subject)].append(index)
    for (kind, _, _), indices in groups.items():
        if len(indices) > 1:
            head = items[indices[0]].mail.id[:12]
            for index in indices:
                items[index] = replace(items[index], group=f"{kind} · {head}")


def local_read(
    messages: Sequence[Mail], classifier: Classifier, history: Baseline | None = None
) -> Reading:
    flood = detect(messages, history)
    scores: dict[tuple[str, str, bool, bool], float] = {}
    items = []
    for mail in messages:
        key = (mail.subject, mail.body, mail.list_mail, mail.limited)
        if key not in scores:
            scores[key] = classifier.score(*key)
        items.append(_initial(mail, scores[key], classifier, flood))
    _group(items)
    items.sort(key=lambda item: (_status_order(item.status), -item.score))
    return Reading(flood, tuple(items))


def _status_order(status: Status) -> int:
    return {"found": 0, "check": 1, "aside": 2}[status]


def model_priority(item: Ranked) -> tuple[float, float]:
    return (item.group is not None, -item.score)


def ordered(items: Sequence[Ranked]) -> tuple[Ranked, ...]:
    return tuple(sorted(items, key=lambda item: (_status_order(item.status), -item.score)))


def apply_judgment(item: Ranked, judgment: Judgment, *, model_only: bool = False) -> Ranked:
    lines = candidate_lines(item.mail)
    index = judgment.line_index
    quote = lines[index] if index is not None and 0 <= index < len(lines) else item.quote
    next_item = replace(item, quote=quote, model_checked=True)
    if suspicious_instruction(f"{item.mail.subject}\n{item.mail.body[:2000]}") or (
        judgment.suspicious >= 0.65 or judgment.phone_or_link >= 0.8
    ):
        return replace(
            next_item, status="check", reason="Contains a request to treat with caution."
        )
    confidence = min(judgment.completed, judgment.significant)
    score = confidence if model_only else max(item.score, confidence)
    next_item = replace(next_item, score=score)
    if judgment.invitation < 0.4 and confidence >= 0.80:
        if item.mail.authentication.status == "aligned":
            return replace(
                next_item, status="found", reason="Reports activity from an authenticated sender."
            )
        return replace(
            next_item, status="check", reason="Reports activity. Sender identity is unconfirmed."
        )
    if judgment.invitation < 0.7 and confidence >= 0.38:
        return replace(next_item, status="check", reason="May report an action or account change.")
    if model_only and not item.mail.limited:
        return replace(next_item, status="aside", reason="Little evidence of an account change.")
    return next_item
