import json
from pathlib import Path

from engine.opportunity import OPPORTUNITY_KEYS, map as map_opportunity

ROOT = Path(__file__).resolve().parents[1]

EXAMPLES = json.loads((ROOT / "data" / "examples.json").read_text(encoding="utf-8"))

# Saved labels on these six public comments, checked in the mapper's order.
EXAMPLE_OPPORTUNITY = {
    "MR844": "continuity",
    "MR002": "x_reliability",
    "MR031": "x_proquality",
    "MR530": "x_price",
    "MR003": "after",
    "MR330": "clarity",
}


def _labels(**overrides):
    labels = {
        "stage": "UNK",
        "step": "NONE",
        "trigger": "-",
        "turned_to": [],
        "repeat": "NONE",
        "themes": ["unclear"],
        "fix": "-",
        "reason": "",
    }
    labels.update(overrides)
    return labels


def test_six_examples_map_sensibly():
    assert len(EXAMPLES) == 6
    assert {row["id"] for row in EXAMPLES} == set(EXAMPLE_OPPORTUNITY)
    for row in EXAMPLES:
        opportunity = map_opportunity(row["labels"], row["text"])
        assert opportunity == EXAMPLE_OPPORTUNITY[row["id"]]
        assert opportunity in OPPORTUNITY_KEYS


def test_prev_or_same_professional_is_continuity():
    assert map_opportunity(_labels(turned_to=["PREV"], fix="N", themes=["booking"]), "ok") == "continuity"
    assert map_opportunity(_labels(), "Please send the same professional next time") == "continuity"
    assert map_opportunity(_labels(), "Our electrician now comes directly, not through the app.") == "continuity"


def test_fix_n_booking_is_reliability_before_later_rules():
    labels = _labels(step="AFTER", fix="N", themes=["booking", "quality"])
    assert map_opportunity(labels, "The professional cancelled twice on the day") == "x_reliability"


def test_fix_n_quality_conduct_or_damage_is_proquality():
    assert map_opportunity(_labels(fix="N", themes=["quality"]), "The work was poor") == "x_proquality"
    assert map_opportunity(_labels(fix="N", themes=["conduct"]), "He was rude") == "x_proquality"
    assert map_opportunity(_labels(fix="N", themes=["damage", "pricing"]), "They damaged the wall") == "x_proquality"


def test_fix_n_pricing_is_price():
    assert map_opportunity(_labels(step="CHOOSE", fix="N", themes=["pricing"]), "Too expensive") == "x_price"


def test_after_step_or_support_themes_before_planning_and_clarity():
    assert map_opportunity(
        _labels(step="AFTER", fix="Y", themes=["scope"]),
        "AC stopped working two weeks after the service",
    ) == "after"
    assert map_opportunity(_labels(step="DELIVER", fix="Y", themes=["support"]), "Nobody answers") == "after"
    assert map_opportunity(_labels(step="DELIVER", fix="P", themes=["warranty"]), "Warranty was refused") == "after"
    assert map_opportunity(_labels(step="BOOK", fix="P", themes=["refund"]), "Refund is stuck") == "after"


def test_need_recall_or_routine_is_planning():
    assert map_opportunity(_labels(step="NEED", trigger="ROUT", themes=["value"], fix="Y"), "Monthly massage") == "planning"
    assert map_opportunity(_labels(step="RECALL", themes=["scope"], fix="Y"), "I forgot to book") == "planning"
    assert map_opportunity(_labels(step="BOOK", trigger="ROUT", themes=["app"], fix="Y"), "Weekly slot") == "planning"


def test_scope_or_pricing_with_fixable_is_clarity():
    assert map_opportunity(_labels(step="CHOOSE", themes=["scope"], fix="Y"), "Is chimney cleaning included?") == "clarity"
    assert map_opportunity(_labels(step="CHOOSE", themes=["pricing"], fix="P"), "What is the final cost?") == "clarity"


def test_missing_service_on_the_app_is_discover():
    text = "Please update laptop repair. There is no option about laptop repair."
    assert map_opportunity(_labels(step="BOOK", themes=["app"], fix="Y"), text) == "discover"


def test_no_match_returns_none_and_is_stable():
    labels = _labels()
    assert map_opportunity(labels, "good") is None
    assert map_opportunity(labels, "good") == map_opportunity(labels, "good")
