"""Bounded extraction of readable mail. The caller supplies receiver provenance."""

import hashlib
import re
from dataclasses import dataclass
from datetime import UTC, datetime
from email import policy
from email.headerregistry import AddressHeader
from email.message import EmailMessage, MIMEPart
from email.parser import BytesParser
from email.utils import parsedate_to_datetime
from html.parser import HTMLParser
from typing import Any, Literal

MAX_MESSAGE_BYTES = 512_000
MAX_BODY_CHARS = 9000
MAX_PARTS = 64
MAX_DEPTH = 12
_MISSING_SUBJECT = "(No subject)"
_DOMAIN = re.compile(r"[a-z0-9](?:[a-z0-9.-]*[a-z0-9])?\Z", re.I)
_LANG = re.compile(r"^[a-z]{2}(?=[\s,;_-]|$)", re.I)
_COMMENT = re.compile(r"\([^()]*\)")
_CONTROL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f\u202a-\u202e\u2066-\u2069]")
AuthStatus = Literal["aligned", "failed", "unknown"]


@dataclass(frozen=True, slots=True)
class Authentication:
    status: AuthStatus = "unknown"
    spf: str | None = None
    dkim: str | None = None
    dmarc: str | None = None


@dataclass(frozen=True, slots=True)
class Mail:
    id: str
    subject: str
    body: str
    domain: str
    arrival: datetime | None
    language: str
    list_unsubscribe: bool
    list_id: str
    precedence: str
    authentication: Authentication
    limited: bool = False

    @property
    def list_mail(self) -> bool:
        return bool(self.list_unsubscribe or self.list_id or self.precedence in {"bulk", "list"})


def _clean(value: str) -> str:
    return _CONTROL.sub("", value).replace("\r\n", "\n").replace("\r", "\n")


class _VisibleText(HTMLParser):
    ignored = frozenset({"head", "script", "style", "template", "noscript", "title"})
    blocks = frozenset({"p", "div", "br", "li", "tr", "td", "h1", "h2", "h3", "blockquote"})

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.fragments: list[str] = []
        self.hidden: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if self.hidden and tag == self.hidden[-1]:
            self.hidden.append(tag)
        elif not self.hidden:
            attr = dict(attrs)
            style = (attr.get("style") or "").casefold().replace(" ", "")
            hidden = "hidden" in attr or "display:none" in style or "visibility:hidden" in style
            if tag in self.ignored or (
                hidden and tag not in {"img", "meta", "link", "br", "input"}
            ):
                self.hidden.append(tag)
            elif not hidden and tag in self.blocks:
                self.fragments.append("\n")

    def handle_endtag(self, tag: str) -> None:
        if self.hidden and tag == self.hidden[-1]:
            self.hidden.pop()
        elif not self.hidden and tag in self.blocks:
            self.fragments.append("\n")

    def handle_data(self, data: str) -> None:
        if not self.hidden:
            self.fragments.append(data)

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.handle_starttag(tag, attrs)
        self.handle_endtag(tag)


def _header(message: EmailMessage, name: str) -> str:
    try:
        return _clean(str(message.get(name, ""))).strip()[:1000]
    except (LookupError, UnicodeError, ValueError, IndexError):
        return ""


def _domain(message: EmailMessage) -> str:
    try:
        from_header = message["From"]
        if isinstance(from_header, AddressHeader) and len(from_header.addresses) == 1:
            host: str = str(from_header.addresses[0].domain).strip(".").casefold()
            if _DOMAIN.fullmatch(host) and ".." not in host:
                return host
    except (LookupError, UnicodeError, ValueError, IndexError):
        pass
    return ""


def _auth(message: EmailMessage, domain: str, receiving_server: str | None) -> Authentication:
    if not receiving_server or not domain:
        return Authentication()
    value = _header(message, "Authentication-Results")
    segments = _COMMENT.sub("", value).casefold().split(";")
    # Only the first header may come from the receiver. Never search subsequent headers
    # for a matching hostname, since a sender can add them.
    if not segments or segments[0].strip() != receiving_server.casefold():
        return Authentication()
    outcomes: dict[str, list[tuple[str, str]]] = {"spf": [], "dkim": [], "dmarc": []}
    fields = {"spf": "smtp.mailfrom", "dkim": "header.d", "dmarc": "header.from"}
    for segment in segments[1:]:
        method = re.match(r"\s*(spf|dkim|dmarc)\s*=\s*([a-z]+)\b", segment)
        if method is None:
            continue
        kind, outcome = method.groups()
        prop = re.search(r"\b" + re.escape(fields[kind]) + r"\s*=\s*\"?([^\s\"]+)", segment)
        identity = prop.group(1).strip("<>").rsplit("@", 1)[-1].strip(".") if prop else ""
        outcomes[kind].append((outcome, identity))
    spf = outcomes["spf"]
    dkim = outcomes["dkim"]
    dmarc = outcomes["dmarc"]
    aligned = ("pass", domain) in spf or ("pass", domain) in dkim
    status: AuthStatus = "unknown"
    if len(dmarc) == 1 and dmarc[0] == ("pass", domain) and aligned:
        status = "aligned"
    elif dmarc and any(result == "fail" for result, _ in dmarc):
        status = "failed"
    return Authentication(
        status,
        spf[0][0] if spf else None,
        dkim[0][0] if dkim else None,
        dmarc[0][0] if dmarc else None,
    )


def _date(value: str) -> datetime | None:
    try:
        date = parsedate_to_datetime(value)
        return date.astimezone(UTC) if date.tzinfo else None
    except (ValueError, TypeError, OverflowError, IndexError):
        return None


def _language(declared: str, sample: str) -> str:
    match = _LANG.match(declared)
    if match and match.group(0).lower() != "un":
        return match.group(0).lower()
    if re.search(r"[\u3040-\u30ff]", sample):
        return "ja"
    words = set(re.findall(r"[^\W\d_]+", sample.casefold()))
    stop_words = {
        "en": {"your", "you", "the", "was", "from", "to", "new"},
        "es": {"tu", "una", "para", "cuenta", "desde", "los", "por"},
        "fr": {"votre", "vous", "une", "pour", "des", "depuis", "les"},
        "de": {"ihr", "ihre", "ihren", "wurde", "konto", "eine", "für"},
        "pt": {"você", "sua", "seu", "uma", "conta", "não", "para"},
    }
    scores = sorted(((len(words & terms), key) for key, terms in stop_words.items()), reverse=True)
    if scores[0][0] >= 2 and scores[0][0] > scores[1][0]:
        return scores[0][1]
    return "und"


def _text(message: EmailMessage) -> tuple[str, bool]:
    queue: list[tuple[MIMEPart[Any, Any], int]] = [(message, 0)]
    plain: list[str] = []
    html: list[str] = []
    parts = 0
    characters = 0
    limited = False
    while queue:
        part, depth = queue.pop()
        parts += 1
        if depth > MAX_DEPTH or parts > MAX_PARTS:
            return "\n".join(plain or html)[:MAX_BODY_CHARS], True
        kind = part.get_content_type()
        if part.get_content_disposition() == "attachment" or kind.startswith("message/"):
            continue
        if part.is_multipart():
            queue.extend((child, depth + 1) for child in reversed(list(part.iter_parts())))
            continue
        if kind not in {"text/plain", "text/html"}:
            continue
        payload = part.get_payload(decode=True)
        if not isinstance(payload, bytes):
            continue
        charset = part.get_content_charset() or "utf-8"
        try:
            text = payload[: MAX_BODY_CHARS * 4].decode(charset, errors="replace")
        except (LookupError, UnicodeError):
            text = payload[: MAX_BODY_CHARS * 4].decode("utf-8", errors="replace")
        if len(payload) > MAX_BODY_CHARS * 4:
            limited = True
        if kind == "text/html":
            parser = _VisibleText()
            try:
                parser.feed(text)
                parser.close()
            except (ValueError, AssertionError, RecursionError):
                limited = True
            text = "".join(parser.fragments)
        text = _clean(text).strip()
        if text:
            target = plain if kind == "text/plain" else html
            target.append(text[:MAX_BODY_CHARS])
            characters += len(text)
            if characters > MAX_BODY_CHARS:
                limited = True
                break
    return "\n".join(plain or html)[:MAX_BODY_CHARS], limited


def parse_message(
    raw: bytes, *, receiving_server: str | None = None, arrival: datetime | None = None
) -> Mail:
    """The receiving_server argument is for a caller-verified transport or fixture."""
    identifier = hashlib.sha256(raw).hexdigest()
    limited = len(raw) > MAX_MESSAGE_BYTES
    try:
        message = BytesParser(policy=policy.default).parsebytes(raw[:MAX_MESSAGE_BYTES])
        subject = _header(message, "Subject").replace("\n", " ").strip() or _MISSING_SUBJECT
        domain = _domain(message)
        body, body_limited = _text(message)
        return Mail(
            identifier,
            subject,
            body,
            domain,
            arrival or _date(_header(message, "Date")),
            _language(_header(message, "Content-Language"), f"{subject} {body[:1500]}"),
            bool(_header(message, "List-Unsubscribe")),
            _header(message, "List-Id"),
            _header(message, "Precedence").casefold(),
            _auth(message, domain, receiving_server),
            limited or body_limited or bool(message.defects),
        )
    except (RecursionError, ValueError, TypeError, UnicodeError, LookupError, IndexError):
        return Mail(
            identifier,
            _MISSING_SUBJECT,
            "",
            "",
            arrival,
            "und",
            False,
            "",
            "",
            Authentication(),
            True,
        )
