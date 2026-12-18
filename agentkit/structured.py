"""Turn a model reply into validated JSON that matches the agent's schema template."""

from __future__ import annotations

import json
import re


class StructuredOutputError(ValueError):
    pass


def extract_json(text: str) -> dict:
    """Parse a JSON object from a reply, tolerating code fences or text around the object."""
    text = text.strip()
    fenced = re.search(r"```(?:json)?\s*(.*?)```", text, re.S)
    if fenced:
        text = fenced.group(1).strip()
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        start, end = text.find("{"), text.rfind("}")
        if start == -1 or end <= start:
            raise StructuredOutputError("reply contains no JSON object") from None
        try:
            data = json.loads(text[start : end + 1])
        except json.JSONDecodeError as exc:
            raise StructuredOutputError(f"invalid JSON: {exc}") from None
    if not isinstance(data, dict):
        raise StructuredOutputError("top-level JSON value must be an object")
    return data


def validate(data, template, path: str = "$") -> list[str]:
    """Check ``data`` against an example-style template; return a list of problems (empty = valid).

    Template rules: ``{}`` → object with exactly-these required keys (extra keys allowed);
    ``[]`` → list (``[x]`` → every item must match ``x``); ``""`` → string;
    number → number; ``true/false`` → boolean.
    """
    problems: list[str] = []
    if isinstance(template, dict):
        if not isinstance(data, dict):
            return [f"{path}: expected object, got {type(data).__name__}"]
        for key, sub in template.items():
            if key not in data:
                problems.append(f"{path}.{key}: missing")
            else:
                problems += validate(data[key], sub, f"{path}.{key}")
    elif isinstance(template, list):
        if not isinstance(data, list):
            return [f"{path}: expected list, got {type(data).__name__}"]
        if template:
            for i, item in enumerate(data):
                problems += validate(item, template[0], f"{path}[{i}]")
    elif isinstance(template, bool):
        if not isinstance(data, bool):
            problems.append(f"{path}: expected boolean")
    elif isinstance(template, int | float):
        if isinstance(data, bool) or not isinstance(data, int | float | str):
            problems.append(f"{path}: expected number")
    elif isinstance(template, str) and data is not None and not isinstance(data, str | int | float):
        problems.append(f"{path}: expected text, got {type(data).__name__}")
    return problems


def schema_instructions(template: dict) -> str:
    return (
        "\n\n## Output format\nReturn ONLY a JSON object with exactly this structure "
        '(fill in the values; keep every key; use [] or "" when information is missing — never invent it):\n'
        f"<schema>\n{json.dumps(template, indent=2, ensure_ascii=False)}\n</schema>"
    )
