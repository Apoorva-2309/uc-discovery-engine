"""Allowed codebook values and the full codebook text used in the LLM prompt."""

from pathlib import Path

_CODEBOOK_PATH = Path(__file__).resolve().parents[2] / "data" / "codebook.md"

STAGE = {
    "PRE": "Before booking",
    "DUR": "The visit itself",
    "AFT": "After the job",
    "NXT": "The next time a need came up",
    "GEN": "The platform in general",
    "UNK": "Unclear",
}

STEP = {
    "NEED": "Home needs another service",
    "RECALL": "Thinks of Urban Company",
    "CHOOSE": "Picks Urban Company or someone else",
    "BOOK": "Can book",
    "DELIVER": "Visit is done well",
    "AFTER": "What happens after completion",
    "NONE": "No link to booking again",
}

TRIGGER = {
    "BRK": "Breakdown",
    "GRAD": "Getting worse",
    "ROUT": "Routine upkeep",
    "EVENT": "Life event",
    "-": "Not stated",
}

TURNED_TO = {
    "UC": "Urban Company",
    "PREV": "A professional they used before",
    "LOCAL": "Local technician or shop",
    "SOC": "Society or building staff",
    "FAM": "Family, friends or neighbours",
    "BRAND": "Brand service centre",
    "COMP": "Another app",
    "DIY": "Did it themselves",
}

REPEAT = {
    "RET": "Has used it repeatedly",
    "WILL": "Says they will use it again",
    "LEFT": "Stopped or will not return",
    "NONE": "Nothing stated",
}

THEMES = {
    "quality": "Service quality",
    "conduct": "Professional conduct",
    "booking": "Booking reliability",
    "support": "Customer support",
    "pricing": "Pricing",
    "refund": "Payment or refund",
    "app": "App or technical issue",
    "scope": "What's included",
    "warranty": "Warranty",
    "damage": "Safety or property damage",
    "native": "Native product",
    "value": "Value or convenience",
    "unclear": "Unclear",
}

FIX = {
    "Y": "Yes, a customer-side change could address it",
    "P": "Partly",
    "N": "No, it needs an operational change",
    "-": "No issue stated",
}

DEFAULTS = {
    "stage": "UNK",
    "step": "NONE",
    "trigger": "-",
    "turned_to": [],
    "repeat": "NONE",
    "themes": ["unclear"],
    "fix": "-",
    "reason": "",
}

CODEBOOK_TEXT = _CODEBOOK_PATH.read_text(encoding="utf-8")


def validate(labels):
    """Check labels against this codebook. Imported lazily to avoid a cycle."""
    from engine.validator import validate as _validate

    return _validate(labels)
