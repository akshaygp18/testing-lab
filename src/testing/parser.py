import json, re


class ParseError(Exception):
    pass


def parse_llm_json(raw: str) -> dict:
    if not raw or not raw.strip():
        raise ParseError("empty response")

    # strip ```json fences if present
    fenced = re.search(r"```(?:json)?\s*(.*?)```", raw, re.DOTALL)
    if fenced:
        raw = fenced.group(1)

    # find the outermost {...}
    match = re.search(r"\{.*\}", raw, re.DOTALL)
    if not match:
        raise ParseError(f"no JSON object found in: {raw[:100]}")

    try:
        parsed = json.loads(match.group(0))
    except json.JSONDecodeError as e:
        raise ParseError(f"invalid JSON: {e}") from e

    if not isinstance(parsed, dict):
        raise ParseError("expected a JSON object")
    return parsed