import re
from email import policy
from email.parser import BytesParser

from signalkept.application.rescue import MAX_BATCH_BYTES, MAX_MESSAGES, Input
from signalkept.engine.mail import MAX_MESSAGE_BYTES

# The mbox From_ line has a date and is separate from the RFC 822 From header.
_MBOX = re.compile(
    rb"^From \S+ (?:Mon|Tue|Wed|Thu|Fri|Sat|Sun) [^\r\n]{8,110}\r?\n",
    re.MULTILINE,
)
_ARCHIVES = (b"PK\x03\x04", b"\x1f\x8b", b"BZh", b"7z\xbc\xaf\x27\x1c", b"Rar!")


def unpack_eml(raw: bytes) -> tuple[bytes, ...]:
    message = BytesParser(policy=policy.default).parsebytes(raw)
    if not message.is_multipart():
        return ()
    originals = []
    for part in message.iter_parts():
        if part.get_content_type() == "message/rfc822":
            payload = part.get_payload()
            if isinstance(payload, list):
                originals.extend(child.as_bytes(policy=policy.SMTP) for child in payload)
        elif (part.get_filename() or "").casefold().endswith(".eml"):
            decoded = part.get_payload(decode=True)
            if isinstance(decoded, bytes):
                originals.append(decoded)
        if len(originals) > MAX_MESSAGES:
            raise ValueError("Too many original email files.")
    return tuple(originals)


def read_file(filename: str, content: bytes) -> tuple[Input, ...]:
    if len(content) > MAX_BATCH_BYTES:
        raise ValueError("The upload is larger than 12 MB.")
    if content.startswith(_ARCHIVES):
        raise ValueError("Upload original .eml or .mbox files.")
    extension = filename.casefold().rsplit(".", 1)[-1]
    if extension == "eml":
        try:
            originals = unpack_eml(content) or (content,)
        except (RecursionError, ValueError, TypeError) as error:
            raise ValueError("This .eml file could not be read.") from error
    elif extension == "mbox":
        matches = list(_MBOX.finditer(content))
        if not matches or matches[0].start() != 0 or len(matches) > MAX_MESSAGES:
            raise ValueError("This .mbox file could not be read or has too many emails.")
        originals = tuple(
            re.sub(rb"^>(?=>*From )", b"", content[match.end() : end], flags=re.MULTILINE)
            for match, end in zip(
                matches,
                [*(m.start() for m in matches[1:]), len(content)],
                strict=True,
            )
        )
    else:
        raise ValueError("Choose .eml or .mbox files.")
    if not originals or any(
        not original or len(original) > MAX_MESSAGE_BYTES for original in originals
    ):
        raise ValueError("Each original must contain data and be no larger than 512 KB.")
    return tuple(Input(original) for original in originals)
