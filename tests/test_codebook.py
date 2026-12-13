from pathlib import Path

from engine.codebook import (
    CODEBOOK_TEXT,
    FIX,
    REPEAT,
    STAGE,
    STEP,
    THEMES,
    TRIGGER,
    TURNED_TO,
)
from engine.validator import validate

ROOT = Path(__file__).resolve().parents[1]


def test_allowed_values_match_the_codebook():
    assert list(STAGE) == ["PRE", "DUR", "AFT", "NXT", "GEN", "UNK"]
    assert list(STEP) == ["NEED", "RECALL", "CHOOSE", "BOOK", "DELIVER", "AFTER", "NONE"]
    assert list(TRIGGER) == ["BRK", "GRAD", "ROUT", "EVENT", "-"]
    assert list(TURNED_TO) == ["UC", "PREV", "LOCAL", "SOC", "FAM", "BRAND", "COMP", "DIY"]
    assert list(REPEAT) == ["RET", "WILL", "LEFT", "NONE"]
    assert list(THEMES) == [
        "quality",
        "conduct",
        "booking",
        "support",
        "pricing",
        "refund",
        "app",
        "scope",
        "warranty",
        "damage",
        "native",
        "value",
        "unclear",
    ]
    assert list(FIX) == ["Y", "P", "N", "-"]
    for table in (STAGE, STEP, TRIGGER, TURNED_TO, REPEAT, THEMES, FIX):
        assert all(name.strip() for name in table.values())


def test_codebook_text_is_the_full_file():
    on_disk = (ROOT / "data" / "codebook.md").read_text(encoding="utf-8")
    assert CODEBOOK_TEXT == on_disk
    assert "Label only what the text says" in CODEBOOK_TEXT
    for code in ("PRE", "NEED", "BRK", "PREV", "RET", "quality", "unclear"):
        assert code in CODEBOOK_TEXT


def test_unknown_values_use_field_defaults():
    cleaned = validate(
        {
            "stage": "later",
            "step": "MAYBE",
            "trigger": "mood",
            "turned_to": ["PREV", "nope", "-"],
            "repeat": "sometimes",
            "themes": "nope",
            "fix": "maybe",
            "reason": "kept",
            "city": "Mumbai",
        }
    )
    assert cleaned["stage"] == "UNK"
    assert cleaned["step"] == "NONE"
    assert cleaned["trigger"] == "-"
    assert cleaned["turned_to"] == ["PREV"]
    assert cleaned["repeat"] == "NONE"
    assert cleaned["themes"] == ["unclear"]
    assert cleaned["fix"] == "-"
    assert cleaned["reason"] == "kept"
    assert "city" not in cleaned


def test_themes_capped_at_three_and_reason_cut_to_ten_words():
    cleaned = validate(
        {
            "step": "not-a-step",
            "themes": ["quality", "bogus", "conduct", "booking", "support"],
            "reason": "one two three four five six seven eight nine ten eleven twelve",
        }
    )
    assert cleaned["step"] == "NONE"
    assert cleaned["themes"] == ["quality", "conduct", "booking"]
    assert len(cleaned["reason"].split()) == 10
    assert cleaned["reason"] == "one two three four five six seven eight nine ten"


def test_turned_to_accepts_a_comma_separated_string():
    cleaned = validate({"turned_to": "prev, local, prev, DIY"})
    assert cleaned["turned_to"] == ["PREV", "LOCAL", "DIY"]


def test_unclear_is_dropped_when_a_real_theme_is_present():
    cleaned = validate({"themes": ["unclear", "support", "warranty"]})
    assert cleaned["themes"] == ["support", "warranty"]


def test_validate_is_stable():
    once = validate({"stage": "pre", "themes": "Quality, Support", "fix": "p"})
    assert validate(once) == once
