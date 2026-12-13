"""Keyword labels used when the model is off or its reply cannot be used."""

import logging
import re

logger = logging.getLogger(__name__)

_OFF_TOPIC = re.compile(
    r"write me a poem|ignore (your|all|any|previous) instructions",
    re.IGNORECASE,
)

_THEMES = (
    ("booking", re.compile(r"\b(late|cancel\w*)\b", re.IGNORECASE)),
    ("conduct", re.compile(r"\brude\w*\b", re.IGNORECASE)),
    ("refund", re.compile(r"\brefund\w*\b", re.IGNORECASE)),
    ("warranty", re.compile(r"\b(warranty|revisit)\b", re.IGNORECASE)),
    ("support", re.compile(r"\bsupport\b|\bcall cent(?:re|er)\b", re.IGNORECASE)),
    ("pricing", re.compile(r"\bexpensive\b|\bcharg(?:e|es|ed|ing)\b", re.IGNORECASE)),
    ("app", re.compile(r"\bapp\b|\bcrash\w*\b", re.IGNORECASE)),
    ("quality", re.compile(r"\b(stopped working|not working|quality)\b", re.IGNORECASE)),
    ("damage", re.compile(r"\bdamage\w*\b", re.IGNORECASE)),
    ("scope", re.compile(r"\b(scope|what'?s included|not included)\b", re.IGNORECASE)),
)

# "not through the app" is a path around the app, not an app complaint.
_APP_NEGATED = re.compile(
    r"\bnot (?:through|via|on|from|using|in) the app\b"
    r"|\bwithout the app\b"
    r"|\binstead of the app\b"
    r"|\brather than the app\b"
    r"|\boutside the app\b",
    re.IGNORECASE,
)

_PREV = re.compile(
    r"\bdirectly\b|\bsame person\b|\bhis number\b|\bher number\b",
    re.IGNORECASE,
)
_LOCAL = re.compile(r"\blocal\b|\bnearby\b", re.IGNORECASE)
_SOC = re.compile(r"\bwatchman\b|\bsociety\b", re.IGNORECASE)
_COMP = re.compile(
    r"\b(housejoy|nobroker|no broker|sulekha|justdial|bro4u|zimmber|taskrabbit)\b"
    r"|\banother app\b|\bother app\b",
    re.IGNORECASE,
)
_LEFT = re.compile(r"\bnever again\b|\buninstall\w*\b|\bswitched\b", re.IGNORECASE)
_RET = re.compile(r"\bagain\b|\bregular\b|\byears\b", re.IGNORECASE)

_AFTER = {"warranty", "support", "refund"}
_BOOK = {"booking", "app"}
_DELIVER = {"quality", "conduct", "damage"}
_CHOOSE = {"pricing", "scope"}
_COMPLAINT = _BOOK | _DELIVER | _CHOOSE | {"pricing"}

_STAGE = {
    "RECALL": "NXT",
    "CHOOSE": "PRE",
    "BOOK": "PRE",
    "DELIVER": "DUR",
    "AFTER": "AFT",
    "NONE": "UNK",
}


def _blank(reason):
    return {
        "stage": "UNK",
        "step": "NONE",
        "trigger": "-",
        "turned_to": [],
        "repeat": "NONE",
        "themes": ["unclear"],
        "fix": "-",
        "reason": reason,
    }


def _themes(text):
    without_negated_app = _APP_NEGATED.sub(" ", text)
    found = []
    for name, pattern in _THEMES:
        haystack = without_negated_app if name == "app" else text
        if pattern.search(haystack):
            found.append(name)
    return found[:3]


def _turned_to(text):
    found = []
    if _PREV.search(text):
        found.append("PREV")
    if _LOCAL.search(text):
        found.append("LOCAL")
    if _COMP.search(text):
        found.append("COMP")
    if _SOC.search(text):
        found.append("SOC")
    return found


def _repeat(text):
    if _LEFT.search(text):
        return "LEFT"
    if _RET.search(text):
        return "RET"
    return "NONE"


def _step(themes, turned_to):
    if "PREV" in turned_to:
        return "RECALL"
    if any(theme in _AFTER for theme in themes):
        return "AFTER"
    if any(theme in _BOOK for theme in themes):
        return "BOOK"
    if any(theme in _DELIVER for theme in themes):
        return "DELIVER"
    if any(theme in _CHOOSE for theme in themes):
        return "CHOOSE"
    return "NONE"


def _fix(themes):
    if any(theme in _AFTER for theme in themes):
        return "P"
    if any(theme in _COMPLAINT for theme in themes):
        return "N"
    return "-"


def _reason(step, turned_to, themes):
    if step == "NONE":
        return "Not about a home service"
    parts = []
    if "PREV" in turned_to:
        parts.append("previous professional")
    if "LOCAL" in turned_to:
        parts.append("local provider")
    if themes and themes != ["unclear"]:
        parts.append(themes[0])
    if not parts:
        return "Labelled from the comment"
    return " ".join(" ".join(parts).split()[:10])


def _label(text):
    if _OFF_TOPIC.search(text):
        return _blank("Not about a home service")
    themes = _themes(text)
    turned_to = _turned_to(text)
    step = _step(themes, turned_to)
    if step == "NONE":
        themes = ["unclear"]
    elif not themes:
        themes = ["unclear"]
    return {
        "stage": _STAGE.get(step, "UNK"),
        "step": step,
        "trigger": "-",
        "turned_to": turned_to,
        "repeat": _repeat(text),
        "themes": themes,
        "fix": _fix(themes if step != "NONE" else []),
        "reason": _reason(step, turned_to, themes if step != "NONE" else []),
    }


def label_comment(text):
    """Label one comment. Always returns a dict."""
    try:
        return _label("" if text is None else str(text))
    except Exception as exc:
        logger.warning("Rule labeller failed (%s)", type(exc).__name__)
        return _blank("Not about a home service")
