"""Keep only codebook values. Unknown values become the field default."""

from engine.codebook import DEFAULTS, FIX, REPEAT, STAGE, STEP, THEMES, TRIGGER, TURNED_TO


def _items(value):
    if value is None:
        return []
    if isinstance(value, str):
        text = value.strip()
        if text in {"", "-"}:
            return []
        return [part.strip() for part in text.split(",") if part.strip()]
    if isinstance(value, (list, tuple)):
        return list(value)
    return []


def _code(value, allowed, default, *, upper):
    if value is None:
        return default
    text = str(value).strip()
    if not text:
        return default
    text = text.upper() if upper else text.lower()
    if text in allowed:
        return text
    return default


def _turned_to(value):
    kept = []
    for item in _items(value):
        code = str(item).strip().upper()
        if code in TURNED_TO and code not in kept:
            kept.append(code)
    return kept


def _themes(value):
    kept = []
    for item in _items(value):
        code = str(item).strip().lower()
        if code in THEMES and code not in kept:
            kept.append(code)
    real = [code for code in kept if code != "unclear"]
    if real:
        return real[:3]
    return ["unclear"]


def _reason(value):
    if value is None:
        return ""
    return " ".join(str(value).split()[:10])


def validate(labels):
    """Return codebook fields only. Invalid values use the field default."""
    if not isinstance(labels, dict):
        labels = {}
    return {
        "stage": _code(labels.get("stage"), STAGE, DEFAULTS["stage"], upper=True),
        "step": _code(labels.get("step"), STEP, DEFAULTS["step"], upper=True),
        "trigger": _code(labels.get("trigger"), TRIGGER, DEFAULTS["trigger"], upper=True),
        "turned_to": _turned_to(labels.get("turned_to")),
        "repeat": _code(labels.get("repeat"), REPEAT, DEFAULTS["repeat"], upper=True),
        "themes": _themes(labels.get("themes")),
        "fix": _code(labels.get("fix"), FIX, DEFAULTS["fix"], upper=True),
        "reason": _reason(labels.get("reason")),
    }
