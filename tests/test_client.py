import logging

from ai.client import ask_json


def test_no_key_does_not_call_groq(monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    monkeypatch.setenv("LLM_ENABLED", "true")
    monkeypatch.setattr("ai.settings._from_secrets", lambda name: "")

    def boom(*args, **kwargs):
        raise AssertionError("Groq was called")

    monkeypatch.setattr("groq.Groq", boom)
    assert ask_json("system", "secret comment") is None


def test_json_call_uses_temperature_and_json_object(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "test-key")
    monkeypatch.setenv("GROQ_MODEL", "test-model")
    monkeypatch.setenv("LLM_ENABLED", "true")
    seen = {}

    class Completions:
        def create(self, **kwargs):
            seen.update(kwargs)

            class Message:
                content = '{"step": "BOOK"}'

            class Choice:
                message = Message()

            class Response:
                choices = [Choice()]

            return Response()

    class Chat:
        completions = Completions()

    class FakeGroq:
        def __init__(self, api_key, timeout):
            self.chat = Chat()

    monkeypatch.setattr("groq.Groq", FakeGroq)
    assert ask_json("system", "comment") == {"step": "BOOK"}
    assert seen["temperature"] == 0.2
    assert seen["response_format"] == {"type": "json_object"}
    assert seen["model"] == "test-model"


def test_api_error_returns_none_and_does_not_log_the_comment(monkeypatch, caplog):
    monkeypatch.setenv("GROQ_API_KEY", "test-key")
    monkeypatch.setenv("GROQ_MODEL", "test-model")
    monkeypatch.setenv("LLM_ENABLED", "true")

    class Completions:
        def create(self, **kwargs):
            raise RuntimeError("upstream down")

    class Chat:
        completions = Completions()

    class FakeGroq:
        def __init__(self, api_key, timeout):
            self.chat = Chat()

    monkeypatch.setattr("groq.Groq", FakeGroq)
    with caplog.at_level(logging.WARNING):
        assert ask_json("system", "secret comment about a plumber") is None
    assert "RuntimeError" in caplog.text
    assert "secret comment" not in caplog.text
    assert "plumber" not in caplog.text
