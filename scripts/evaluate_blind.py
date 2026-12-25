"""Score independently authored email files in fictional floods and retain counts only."""

import argparse
import json
import random
from pathlib import Path

from scripts.evaluate import bootstrap, wilson
from signalkept.adapters.local import load_classifier
from signalkept.engine.fixtures import DEMO_RECEIVER, make_flood
from signalkept.engine.mail import MAX_MESSAGE_BYTES, parse_message
from signalkept.engine.rank import local_read


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path, help="Private JSON array of relative .eml paths.")
    parser.add_argument("--output", type=Path, default=Path(".cache/blind-report.json"))
    args = parser.parse_args()
    directory = args.manifest.resolve().parent
    paths = json.loads(args.manifest.read_text())
    if not isinstance(paths, list) or not 1 <= len(paths) <= 100:
        raise SystemExit("Provide 1 to 100 independently authored alert files.")
    classifier = load_classifier()
    totals = 0
    reviewed: list[float] = []
    for index, path in enumerate(paths):
        if not isinstance(path, str):
            raise SystemExit("Each manifest item must be a relative .eml path.")
        entry = (directory / path).resolve()
        if (
            not entry.is_relative_to(directory)
            or not entry.is_file()
            or entry.suffix.casefold() != ".eml"
            or entry.stat().st_size > MAX_MESSAGE_BYTES
        ):
            raise SystemExit("A manifest entry is not a supported .eml file in its directory.")
        seed = 74120 + index
        flood = make_flood(seed, "demo", scenario="none", adversarial=False)
        placement = random.Random(seed).randrange(len(flood))
        alert = parse_message(entry.read_bytes(), arrival=flood[placement].at)
        messages = [
            alert
            if cursor == placement
            else parse_message(item.raw(), receiving_server=DEMO_RECEIVER)
            for cursor, item in enumerate(flood)
        ]
        result = local_read(messages, classifier)
        kept = {item.mail.id for item in result.items if item.status != "aside"}
        totals += alert.id in kept
        reviewed.append(len(kept - {alert.id}))
    record = {
        "scope": "supplied blind alerts embedded in fictional floods, local mode",
        "alerts": wilson(totals, len(paths)),
        "harmless_kept_per_flood": bootstrap(reviewed, "mean"),
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(record, indent=2) + "\n")
    print(json.dumps(record))


if __name__ == "__main__":
    main()
