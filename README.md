# testing

A small Python package of text-processing helpers, built as a practice ground for
pytest. It contains two modules — text normalization/search utilities and a
tolerant JSON parser for LLM responses — along with a test suite demonstrating
plain assertions, parametrization, fixtures, and exception testing.

## Requirements

- Python 3.14+
- [uv](https://docs.astral.sh/uv/) for dependency and environment management

## Setup

```bash
uv sync
```

This creates `.venv/` and installs dependencies from `uv.lock`.

## Running the tests

```bash
uv run pytest -v
```

`uv run` is the important part — pytest is installed in the project's `.venv`,
not globally, so a bare `pytest` will fail with "command not recognized" unless
you activate the environment first (`.venv\Scripts\activate` on Windows,
`source .venv/bin/activate` elsewhere).

Useful variations:

```bash
uv run pytest -k search        # run tests matching a name
uv run pytest -x               # stop at the first failure
uv run pytest -q               # quieter output
```

## Project layout

```
src/testing/
  text_utils.py    clean_text, search, save_results
  parser.py        parse_llm_json, ParseError
tests/
  conftest.py      shared fixtures (auto-loaded by pytest)
  test_text_utils.py
pytest.ini         test discovery config
```

## API

### `text_utils`

**`clean_text(text: str) -> str`**

Normalizes a string: lowercases it, strips leading/trailing whitespace, and
collapses internal whitespace runs into single spaces. Raises `ValueError` if
`text` is `None`.

```python
clean_text("  Hello   WORLD\n\tagain ")   # "hello world again"
```

**`search(documents: list[dict], query: str) -> list[dict]`**

Returns the documents whose `"text"` field contains `query`, matched
case-insensitively. Each document is a dict with `"id"` and `"text"` keys.
Results preserve input order. The query is treated as one literal substring —
there is no multi-term or comma-separated splitting.

```python
docs = [{"id": "1", "text": "The refund window is 30 days."}]
search(docs, "refund")   # [{"id": "1", "text": "The refund window is 30 days."}]
```

**`save_results(results: dict, path: Path) -> None`**

Writes `results` to `path` as indented UTF-8 JSON, creating parent directories
as needed. Accepts a `Path` or a string.

### `parser`

**`parse_llm_json(raw: str) -> dict`**

Extracts a JSON object from a model response that may be wrapped in prose or
markdown code fences. It strips ` ```json ` fences, finds the outermost `{...}`,
and parses it. Raises `ParseError` — a subclass of `Exception` — when the input
is empty, contains no JSON object, is malformed, or parses to something other
than an object.

```python
parse_llm_json('Here you go:\n```json\n{"score": 1}\n```')   # {"score": 1}
```

## Notes on the test suite

Fixtures defined in `tests/conftest.py` are available to every test file in that
directory without being imported — pytest matches them by parameter name. The
suite uses `sample_documents` (defined locally) and `tmp_path` (built into
pytest, providing a fresh temp directory per test).

`pytest.ini` restricts discovery to `python_files = test_*.py`, so test
functions placed in other files — including `conftest.py` — are silently
skipped rather than reported as errors.

`parser.py` currently has no test coverage.
