import json
from pathlib import Path

from signalkept.application.decisions import DecisionInput
from signalkept.engine.classifier import Classifier
from signalkept.engine.rank import Judgment

ARTIFACT = Path(__file__).parents[1] / "engine" / "local-model.json"


def load_classifier() -> Classifier:
    return Classifier(**json.loads(ARTIFACT.read_text()))


class LocalOnly:
    mode = "local"

    async def judge(self, request: DecisionInput) -> Judgment | None:
        return None
