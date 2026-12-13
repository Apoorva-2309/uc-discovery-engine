from engine.findings import load_examples
from engine.opportunity import opportunity_phrase
from ui.cards import saved_result, shorten
from ui.test_engine import comments_from_paste


def test_shorten_stops_at_200_characters():
    assert shorten("short") == "short"
    long = "x" * 250
    shown = shorten(long)
    assert len(shown) == 200
    assert shown.endswith("…")


def test_saved_example_uses_saved_labels_not_the_model(monkeypatch):
    def boom(*args, **kwargs):
        raise AssertionError("model was called")

    monkeypatch.setattr("ai.client.ask_json", boom)
    examples = load_examples()
    hindi = next(item for item in examples if item["id"] == "MR844")
    result = saved_result(hindi)
    assert result["source"] == "saved"
    assert result["step"] == "RECALL"
    assert result["turned_to"] == ["PREV"]
    assert result["reason"] == "Asks for the same pro next booking"
    assert result["opportunity"] == "continuity"
    assert opportunity_phrase("continuity") == (
        "Feeds opportunity: Getting back to a trusted professional"
    )
    assert opportunity_phrase("x_reliability").startswith("Outside the brief:")
    assert opportunity_phrase(None) == "No opportunity"
    assert all(item.get("name") for item in examples)


def test_paste_keeps_ten_and_drops_blank_lines():
    raw = "\n".join([f"line {index}" for index in range(11)] + ["", "  "])
    chosen, truncated = comments_from_paste(raw)
    assert truncated is True
    assert len(chosen) == 10
    assert chosen[0] == "line 0"

    two, more = comments_from_paste("first\n\nsecond\n")
    assert more is False
    assert two == ["first", "second"]
