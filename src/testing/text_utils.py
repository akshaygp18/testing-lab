import json
import re
from pathlib import Path

def clean_text(text: str) -> str:
    if text is None:
        raise ValueError("text cannot be None")
    text = text.lower().strip()
    text = re.sub(r"\s+", " ", text)
    return text

def search(documents: list[dict], query: str) -> list[dict]:
    """Return documents whose text contains the query (case-insensitive)."""
    q = query.lower()
    return [doc for doc in documents if q in doc["text"].lower()]

def save_results(results: dict, path: Path) -> None:
    """Write results to path as JSON, creating parent directories if needed."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(results, indent=2), encoding="utf-8")