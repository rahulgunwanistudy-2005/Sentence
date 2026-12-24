from signalkept.engine.baseline import swiss_keywords
from signalkept.engine.fixtures import SPLITS, make_flood


def test_swiss_baseline_checks_subject_and_body() -> None:
    assert swiss_keywords("", "Your PASSWORD was changed")
    assert swiss_keywords("Order placed", "")
    assert not swiss_keywords("Backorder inventory report", "Reunión de mañana")


def test_generator_has_separate_sender_and_text_families() -> None:
    domain_sets = []
    family_sets = []
    texts = []
    for split in SPLITS:
        flood = make_flood(730, split, count=200, adversarial=False)
        domain_sets.append({message.domain for message in flood})
        family_sets.append({message.family for message in flood})
        texts.append({message.body for message in flood})
    for index, domains in enumerate(domain_sets):
        for other in range(index):
            assert domains.isdisjoint(domain_sets[other])
            assert family_sets[index].isdisjoint(family_sets[other])
            assert texts[index].isdisjoint(texts[other])
