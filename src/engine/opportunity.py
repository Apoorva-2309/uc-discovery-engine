"""Map validated labels and the comment text to one opportunity key.

Keys match the opportunities in the study: continuity, planning, after,
clarity, discover, x_reliability, x_proquality, x_price. No match returns None.
"""

import re

OPPORTUNITY_KEYS = (
    "continuity",
    "planning",
    "after",
    "clarity",
    "discover",
    "x_reliability",
    "x_proquality",
    "x_price",
)

_SAME_PROFESSIONAL = re.compile(
    r"same (professional|pro|technician|person|partner)\b|"
    r"\b(asks?|asked|asking) for the same\b|"
    r"\b(send|book) the same\b|"
    r"\bcomes directly\b|\bcome directly\b",
    re.IGNORECASE,
)

_MISSING_SERVICE = re.compile(
    r"could not find|couldn'?t find|cannot find|can'?t find|"
    r"no option (about|for)|"
    r"not (available|listed|offered) on the app|"
    r"not on the app|isn'?t on the app",
    re.IGNORECASE,
)


def _items(value):
    if value is None:
        return []
    if isinstance(value, str):
        text = value.strip()
        if text in {"", "-"}:
            return []
        return [part.strip() for part in text.split(",") if part.strip()]
    if isinstance(value, (list, tuple)):
        return [str(item).strip() for item in value if str(item).strip()]
    return []


def _has_theme(labels, *names):
    themes = {item.lower() for item in _items(labels.get("themes"))}
    return any(name in themes for name in names)


def _fix(labels):
    value = labels.get("fix")
    if value is None:
        return ""
    return str(value).strip().upper()


def _step(labels):
    value = labels.get("step")
    if value is None:
        return ""
    return str(value).strip().upper()


def _trigger(labels):
    value = labels.get("trigger")
    if value is None:
        return ""
    return str(value).strip().upper()


OPPORTUNITY_NAMES = {
    "continuity": "Getting back to a trusted professional",
    "planning": "Remembering and planning the next need",
    "after": "Sorting out problems after the job",
    "clarity": "Knowing what's included and the final cost",
    "discover": "Discovering other services the home needs",
    "x_reliability": "Cancellations and no-shows",
    "x_proquality": "Professional skill and conduct",
    "x_price": "Price level",
}

IN_BRIEF = {"continuity", "planning", "after", "clarity", "discover"}


def opportunity_phrase(key):
    """Sentence shown on a result card."""
    if not key or key not in OPPORTUNITY_NAMES:
        return "No opportunity"
    name = OPPORTUNITY_NAMES[key]
    if key in IN_BRIEF:
        return f"Feeds opportunity: {name}"
    return f"Outside the brief: {name}"


def map(labels, text):
    """Return the first matching opportunity key, or None."""
    if not isinstance(labels, dict):
        labels = {}
    comment = "" if text is None else str(text)
    turned_to = {item.upper() for item in _items(labels.get("turned_to"))}
    fix = _fix(labels)
    step = _step(labels)
    trigger = _trigger(labels)

    if "PREV" in turned_to or _SAME_PROFESSIONAL.search(comment):
        return "continuity"
    if fix == "N" and _has_theme(labels, "booking"):
        return "x_reliability"
    if fix == "N" and _has_theme(labels, "quality", "conduct", "damage"):
        return "x_proquality"
    if fix == "N" and _has_theme(labels, "pricing"):
        return "x_price"
    if step == "AFTER" or _has_theme(labels, "warranty", "support", "refund"):
        return "after"
    if step in {"NEED", "RECALL"} or trigger == "ROUT":
        return "planning"
    if fix in {"Y", "P"} and _has_theme(labels, "scope", "pricing"):
        return "clarity"
    if _MISSING_SERVICE.search(comment):
        return "discover"
    return None
