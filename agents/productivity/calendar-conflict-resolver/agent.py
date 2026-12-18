"""Calendar Conflict Resolver — finds overlaps and missing buffers between events.

Every pair of events is checked (not only neighbours), so one long event that overlaps several
others is fully reported. Suggestions follow priority and flexibility.

CSV columns: title, start_time, end_time (YYYY-MM-DD HH:MM), priority (low/medium/high),
type, flexible (yes/no).
"""

from __future__ import annotations

import csv
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path

PRIORITY = {"low": 1, "medium": 2, "high": 3}
BUFFER_MINUTES = 10


@dataclass
class Event:
    title: str
    start: datetime
    end: datetime
    priority: int
    kind: str
    flexible: bool


def read_calendar(path: Path) -> list[Event]:
    events = []
    with open(path, newline="", encoding="utf-8") as f:
        for i, row in enumerate(csv.DictReader(f), start=2):
            start = datetime.strptime(row["start_time"].strip(), "%Y-%m-%d %H:%M")
            end = datetime.strptime(row["end_time"].strip(), "%Y-%m-%d %H:%M")
            if end <= start:
                raise ValueError(f"line {i}: '{row['title']}' ends before it starts")
            events.append(
                Event(
                    row["title"].strip(),
                    start,
                    end,
                    PRIORITY.get(row["priority"].strip().lower(), 2),
                    row.get("type", "").strip(),
                    row.get("flexible", "").strip().lower() == "yes",
                )
            )
    return sorted(events, key=lambda e: e.start)


def suggest(a: Event, b: Event) -> str:
    if a.priority > b.priority and b.flexible:
        return f"Move '{b.title}' (lower priority, flexible)"
    if b.priority > a.priority and a.flexible:
        return f"Move '{a.title}' (lower priority, flexible)"
    if a.flexible and b.flexible:
        return f"Shorten or move '{b.title if b.priority <= a.priority else a.title}'"
    if a.flexible or b.flexible:
        return f"Move '{a.title if a.flexible else b.title}' (the only flexible one)"
    return "Needs a human decision — both events are fixed"


def detect_conflicts(events: list[Event], buffer_minutes: int = BUFFER_MINUTES) -> list[dict]:
    buffer = timedelta(minutes=buffer_minutes)
    conflicts = []
    for i, a in enumerate(events):
        for b in events[i + 1 :]:
            if b.start >= a.end + buffer:
                break  # sorted by start: no later event can touch ``a``
            overlap = min(a.end, b.end) - b.start
            conflicts.append(
                {
                    "conflict": f"{a.title} ↔ {b.title}",
                    "event_a": a.title,
                    "event_b": b.title,
                    "when": f"{b.start:%Y-%m-%d %H:%M}",
                    "type": "overlap" if overlap > timedelta(0) else "no_buffer",
                    "overlap_minutes": max(0, int(overlap.total_seconds() // 60)),
                    "severity": "high" if 3 in (a.priority, b.priority) else "medium",
                    "suggestion": suggest(a, b),
                }
            )
    return conflicts


def run(inputs: dict[str, Path], llm=None, **_) -> dict:
    events = read_calendar(inputs["calendar"])
    conflicts = detect_conflicts(events)
    fixed = sum(1 for c in conflicts if c["suggestion"].startswith("Needs"))
    return {
        "summary": f"{len(events)} events · {len(conflicts)} conflicts · {fixed} need a human decision",
        "conflicts": conflicts,
    }
