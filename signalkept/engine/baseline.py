"""The English keyword search proposed by the Swiss NCSC."""

import re

SWISS_WORDS = ("password", "payment", "order", "security")
_SEARCH = re.compile(r"\b(?:password|payment|order|security)\b", flags=re.IGNORECASE)


def swiss_keywords(subject: str, body: str) -> bool:
    return bool(_SEARCH.search(subject) or _SEARCH.search(body))
