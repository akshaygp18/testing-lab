from src.testing.text_utils import clean_text, save_results, search
from src.testing.parser import parse_llm_json, ParseError
import pytest



def test_lowercases_and_strips():
    assert clean_text("  Hello World  ") == "hello world"

def test_empty_strings_stay_empty():
    assert clean_text("") == ""

def test_whitespace_only_becomes_empty():
    assert clean_text("   ") == ""

def test_none_raises_value_error():
    with pytest.raises(ValueError):
        clean_text(None)

def test_collapses_internal_whitespace():
    assert clean_text("a\t\tb\n\nc") == "a b c"

def test_preserves_emoji():
    assert clean_text("Good  😀") == "good 😀"

def test_output_never_longer_than_input():
    for s in ["", "abc", " a b ", "HELLO WORLD"]:
        assert len(clean_text(s)) <= len(s)

@pytest.mark.parametrize("raw, expected", [
    ("  HELLO  ", "hello"),      # normal
    ("", ""),                    # boundary
    ("   ", ""),                 # boundary
    ("a\t\tb", "a b"),           # domain
    ("Good 😀", "good 😀"),      # domain
])
def test_clean_text(raw, expected):
    assert clean_text(raw) == expected

def test_search_finds_refund_doc(sample_documents):
    hits = search(sample_documents, "refund")
    assert len(hits) == 1
    assert hits[0]["id"] == "1"

def test_saves_output(tmp_path):
    out = tmp_path / "result.json"
    save_results({"score": 1}, out)
    assert out.exists()


def test_parses_plain_json():
    assert parse_llm_json('{"name": "Ada"}') == {"name": "Ada"}


# Q4 — real model misbehaviours
def test_strips_markdown_fences():
    assert parse_llm_json('```json\n{"name": "Ada"}\n```') == {"name": "Ada"}

def test_ignores_chatty_preamble():
    raw = 'Sure! Here is the JSON you asked for:\n{"name": "Ada"}'
    assert parse_llm_json(raw) == {"name": "Ada"}

def test_handles_trailing_commentary():
    raw = '{"name": "Ada"}\n\nLet me know if you need anything else!'
    assert parse_llm_json(raw) == {"name": "Ada"}

def test_handles_nested_objects():
    raw = '{"user": {"name": "Ada", "tags": ["x", "y"]}}'
    assert parse_llm_json(raw)["user"]["tags"] == ["x", "y"]


# Q2/Q3 boundaries and invalid
@pytest.mark.parametrize("bad", [
    "",
    "   ",
    "I cannot help with that request.",
    "{unclosed",
    "[1, 2, 3]",          # array, not object
])
def test_rejects_bad_input(bad):
    with pytest.raises(ParseError):
        parse_llm_json(bad)