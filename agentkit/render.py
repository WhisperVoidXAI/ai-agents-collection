"""Render any agent's JSON output as a readable Markdown report."""

from __future__ import annotations

from datetime import datetime


def _title(key: str) -> str:
    return key.replace("_", " ").strip().capitalize()


def _scalar(value) -> str:
    if value is None or value == "":
        return "—"
    if isinstance(value, bool):
        return "yes" if value else "no"
    return str(value)


def _render(value, level: int) -> list[str]:
    lines: list[str] = []
    if isinstance(value, dict):
        for key, sub in value.items():
            if isinstance(sub, dict | list):
                lines += [f"{'#' * min(level, 6)} {_title(key)}", ""] + _render(sub, level + 1) + [""]
            else:
                lines.append(f"**{_title(key)}:** {_scalar(sub)}  ")
        return lines
    if isinstance(value, list):
        if not value:
            return ["_None._"]
        if all(isinstance(v, dict) for v in value):
            for i, item in enumerate(value, 1):
                label_key = next((k for k, v in item.items() if isinstance(v, str) and v.strip()), None)
                label = f" {item[label_key][:90]}" if label_key else ""
                rest = {k: v for k, v in item.items() if k != label_key}
                lines += [f"{'#' * min(level, 6)} {i}.{label}", ""] + _render(rest, level + 1) + [""]
            return lines
        return [f"- {_scalar(v)}" for v in value]
    return [_scalar(value)]


def to_markdown(title: str, data: dict, model: str | None = None) -> str:
    stamp = datetime.now().strftime("%Y-%m-%d %H:%M")
    header = [f"# {title}", "", f"_Generated {stamp}" + (f" · model `{model}`_" if model else "_"), ""]
    body = _render(data, 2)
    while body and body[-1] == "":
        body.pop()
    return "\n".join(header + body) + "\n"
