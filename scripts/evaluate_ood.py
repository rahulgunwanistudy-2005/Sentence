"""Read the public hard-ham corpus offline and retain aggregate counts only."""

import argparse
import hashlib
import json
import re
import tarfile
from pathlib import Path

from scripts.evaluate import wilson
from signalkept.adapters.local import load_classifier
from signalkept.engine.baseline import swiss_keywords
from signalkept.engine.mail import MAX_MESSAGE_BYTES, parse_message
from signalkept.engine.rank import local_read

SOURCE = "https://spamassassin.apache.org/old/publiccorpus/20030228_hard_ham.tar.bz2"
TERMS = "https://spamassassin.apache.org/old/publiccorpus/readme.html"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    args = parser.parse_args()
    if args.archive.stat().st_size > 2_000_000:
        raise SystemExit("Unexpected public corpus archive size.")
    messages = []
    omitted = 0
    with tarfile.open(args.archive, mode="r|bz2") as archive:
        for item in archive:
            if not item.isfile() or not re.fullmatch(r"\d{5}\.[a-f0-9]+", Path(item.name).name):
                continue
            if item.size > MAX_MESSAGE_BYTES or len(messages) >= 250:
                omitted += 1
                continue
            stream = archive.extractfile(item)
            if stream:
                messages.append(parse_message(stream.read()))
    classifier = load_classifier()
    local = local_read(messages, classifier)
    report = {
        "source": SOURCE,
        "terms": TERMS,
        "sha256": hashlib.sha256(args.archive.read_bytes()).hexdigest(),
        "corpus": "20030228_hard_ham",
        "metric": "Reviewed proportion of public ham; the corpus has no alert annotations.",
        "mails_read": len(messages),
        "mails_omitted": omitted,
        "swiss_kept": wilson(
            sum(swiss_keywords(mail.subject, mail.body) for mail in messages), len(messages)
        ),
        "local_kept": wilson(sum(item.status != "aside" for item in local.items), len(messages)),
    }
    Path("eval/ood.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
