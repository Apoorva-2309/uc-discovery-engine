"""Groq settings from .env, then Streamlit secrets if the value is missing."""

import os
from pathlib import Path

from dotenv import load_dotenv

_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(_ROOT / ".env")

_ON = {"1", "true", "yes", "on"}


def _from_secrets(name):
    """Read one secret. A missing secrets file returns an empty string."""
    try:
        import streamlit as st

        if not st.secrets.load_if_toml_exists():
            return ""
        if name not in st.secrets:
            return ""
        value = st.secrets[name]
    except Exception:
        return ""
    if value is None:
        return ""
    return str(value).strip()


def setting(name, default=""):
    value = os.getenv(name)
    if value is not None and str(value).strip():
        return str(value).strip()
    secret = _from_secrets(name)
    if secret:
        return secret
    return default


def llm_enabled():
    flag = setting("LLM_ENABLED", "true").lower()
    return flag in _ON and bool(setting("GROQ_API_KEY"))


def ai_status_label():
    if llm_enabled():
        return "AI: on"
    return "AI: off (rule-based labels)"
