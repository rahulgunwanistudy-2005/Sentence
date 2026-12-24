import hashlib
import secrets

from signalkept.application.rescue import Input, Received
from signalkept.engine.fixtures import DEMO_RECEIVER, Scenario, make_flood

DEMO_SEED = 612


def replay(
    scenario: Scenario,
    seed: int = DEMO_SEED,
    custom: tuple[str, str] | None = None,
) -> tuple[Received, str | None]:
    if custom is not None:
        seed = secrets.randbelow(1_000_000_000)
    fixtures = make_flood(
        seed, "demo", scenario=scenario, custom=custom, adversarial=scenario == "several"
    )
    inputs = []
    target = None
    for fixture in fixtures:
        raw = fixture.raw()
        inputs.append(Input(raw, DEMO_RECEIVER))
        if fixture.kind == "custom":
            target = hashlib.sha256(raw).hexdigest()
    return Received(tuple(inputs)), target
