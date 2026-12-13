import json
from pathlib import Path

from engine.findings import load_examples, load_findings

ROOT = Path(__file__).resolve().parents[1]
RAW = json.loads((ROOT / "data" / "findings.json").read_text(encoding="utf-8"))


def test_loader_returns_the_totals_in_the_file():
    loaded = load_findings()
    assert loaded["totals"] == RAW["totals"]
    assert loaded["tiles"] == RAW["tiles"]
    assert RAW["totals"]["collected"] == 862
    assert RAW["totals"]["in_scope"] == 763
    assert RAW["totals"]["platforms"] == 12
    assert RAW["totals"]["linked_to_step"] == 472
    assert RAW["totals"]["no_link"] == 291
    assert [tile["value"] for tile in loaded["tiles"]] == [862, 763, 472, 291]


def test_loader_returns_the_rest_of_the_file():
    loaded = load_findings()
    assert loaded["steps"] == RAW["steps"]
    assert loaded["opportunities"] == RAW["opportunities"]
    assert loaded["top_complaints"] == RAW["top_complaints"]
    assert loaded["turned_to"] == RAW["turned_to"]
    assert loaded["categories"] == RAW["categories"]
    assert loaded["bias"] == RAW["bias"]
    assert loaded["survey"] == RAW["survey"]
    assert loaded["golden_set"] == RAW["golden_set"]
    assert [row["agreed"] for row in loaded["golden_set"]] == [17, 9, 9, 5, 3]
    assert [row["of"] for row in loaded["golden_set"]] == [20, 20, 20, 20, 20]
    assert len(loaded["corrections"]) == 3
    corrections = " ".join(item["wrong"] + " " + item["fix"] for item in loaded["corrections"])
    assert "412 mentions" in corrections
    assert "Product / after-sales" in corrections
    assert "alternatives" in corrections
    linked = sum(
        step["fixable"] + step["partly"] + step["not_fixable"] + step["no_problem"]
        for step in loaded["steps"]
    )
    assert linked == loaded["totals"]["linked_to_step"]
    assert [item["percent"] for item in loaded["bias"]["negative_share"]] == [39, 34, 31]
    survey = " ".join(loaded["survey"])
    for phrase in ("77%", "42%", "15%", "7 of 9", "6 of 51", "8 of 15", "3 of 22"):
        assert phrase in survey


def test_examples_loader_returns_six_saved_comments():
    examples = load_examples()
    on_disk = json.loads((ROOT / "data" / "examples.json").read_text(encoding="utf-8"))
    assert examples == on_disk
    assert len(examples) == 6
    assert all(row["text"] and row["labels"] for row in examples)
