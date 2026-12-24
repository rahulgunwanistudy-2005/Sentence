from dataclasses import dataclass
from typing import Protocol

from signalkept.engine.rank import Judgment, Ranked, candidate_lines

QUESTION_SET = "account-activity-v1"
MODEL_NAME = "gemini-decision-2"


@dataclass(frozen=True, slots=True)
class DecisionInput:
    subject: str
    lines: tuple[str, ...]


class Decisions(Protocol):
    @property
    def mode(self) -> str: ...

    async def judge(self, request: DecisionInput) -> Judgment | None: ...


def decision_input(item: Ranked) -> DecisionInput:
    return DecisionInput(item.mail.subject[:180], candidate_lines(item.mail))
