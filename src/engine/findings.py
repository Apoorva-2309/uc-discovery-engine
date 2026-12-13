"""Read study results once. The app does not recompute them."""

import json
from functools import lru_cache
from pathlib import Path

_DATA_DIR = Path(__file__).resolve().parents[2] / "data"


@lru_cache(maxsize=4)
def _read(name, mtime):
    return (_DATA_DIR / name).read_text(encoding="utf-8")


def _load(name):
    path = _DATA_DIR / name
    return json.loads(_read(name, path.stat().st_mtime))


def load_findings():
    """Return the parsed contents of data/findings.json."""
    return _load("findings.json")


def load_examples():
    """Return the six saved comments in data/examples.json."""
    return _load("examples.json")
