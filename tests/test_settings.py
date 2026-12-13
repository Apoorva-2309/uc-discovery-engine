import ai.settings as settings


def test_env_flag_and_key_turn_ai_on(monkeypatch):
    monkeypatch.setenv("LLM_ENABLED", "true")
    monkeypatch.setenv("GROQ_API_KEY", "test-key")
    assert settings.llm_enabled() is True
    assert settings.ai_status_label() == "AI: on"


def test_disabled_flag_is_rule_based(monkeypatch):
    monkeypatch.setenv("LLM_ENABLED", "false")
    monkeypatch.setenv("GROQ_API_KEY", "test-key")
    assert settings.ai_status_label() == "AI: off (rule-based labels)"


def test_missing_key_is_rule_based(monkeypatch):
    monkeypatch.setenv("LLM_ENABLED", "true")
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    monkeypatch.setattr(settings, "_from_secrets", lambda name: "")
    assert settings.ai_status_label() == "AI: off (rule-based labels)"


def test_secrets_fill_a_missing_env_value(monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    monkeypatch.setenv("LLM_ENABLED", "true")

    def secrets(name):
        if name == "GROQ_API_KEY":
            return "from-secrets"
        return ""

    monkeypatch.setattr(settings, "_from_secrets", secrets)
    assert settings.setting("GROQ_API_KEY") == "from-secrets"
    assert settings.ai_status_label() == "AI: on"


def test_missing_secrets_file_does_not_crash(monkeypatch):
    import streamlit as st

    class Missing:
        def load_if_toml_exists(self):
            raise FileNotFoundError("no secrets.toml")

    monkeypatch.setattr(st, "secrets", Missing())
    assert settings._from_secrets("GROQ_API_KEY") == ""
