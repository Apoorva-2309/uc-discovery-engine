"""One Groq JSON call. Importing this module does not call the API."""

import json
import logging

from ai.settings import llm_enabled, setting

logger = logging.getLogger(__name__)


def _log(exc):
    logger.warning("Groq request failed (%s)", type(exc).__name__)


def _json_mode_rejected(exc):
    text = f"{type(exc).__name__} {exc}".lower()
    return "response_format" in text or "json_object" in text or "json mode" in text


def _parse(content):
    if isinstance(content, dict):
        return content
    if content is None:
        return None
    text = str(content).strip()
    if text.startswith("```"):
        lines = [line for line in text.splitlines() if not line.strip().startswith("```")]
        text = "\n".join(lines).strip()
        if text.lower().startswith("json"):
            text = text[4:].strip()
    try:
        data = json.loads(text)
    except (TypeError, json.JSONDecodeError):
        return None
    if isinstance(data, dict):
        return data
    return None


def _request(api_key, model, system_prompt, user_prompt, json_mode):
    from groq import Groq

    client = Groq(api_key=api_key, timeout=20.0)
    kwargs = {
        "model": model,
        "temperature": 0.2,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    }
    if json_mode:
        kwargs["response_format"] = {"type": "json_object"}
    completion = client.chat.completions.create(**kwargs)
    return completion.choices[0].message.content


def ask_json(system_prompt, user_prompt):
    """Return a JSON object from Groq, or None if the call cannot be used."""
    if not llm_enabled():
        return None
    model = setting("GROQ_MODEL")
    api_key = setting("GROQ_API_KEY")
    if not model or not api_key:
        return None
    try:
        return _parse(_request(api_key, model, system_prompt, user_prompt, True))
    except Exception as exc:
        if not _json_mode_rejected(exc):
            _log(exc)
            return None
    try:
        return _parse(_request(api_key, model, system_prompt, user_prompt, False))
    except Exception as exc:
        _log(exc)
        return None
