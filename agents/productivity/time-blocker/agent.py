"""Time Blocker — fits tasks into a workday by priority, with buffers between blocks.

Tasks are ordered by priority, then longest first; a task that does not fit is listed as overflow
and smaller tasks may still fill the remaining time.

CSV columns: task, effort_minutes, priority (low/medium/high).
"""

from __future__ import annotations

import csv
from datetime import datetime, timedelta
from pathlib import Path

WORKDAY_START, WORKDAY_END = "09:00", "17:00"
BUFFER_MINUTES = 10
PRIORITY_ORDER = {"high": 1, "medium": 2, "low": 3}


def read_tasks(path: Path) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as f:
        return [
            {
                "task": r["task"].strip(),
                "effort": int(r["effort_minutes"]),
                "priority": r.get("priority", "medium").strip().lower(),
            }
            for r in csv.DictReader(f)
            if r.get("task", "").strip()
        ]


def schedule(
    tasks: list[dict], start: str = WORKDAY_START, end: str = WORKDAY_END, buffer_minutes: int = BUFFER_MINUTES
) -> dict:
    clock = datetime.strptime(start, "%H:%M")
    day_end = datetime.strptime(end, "%H:%M")
    ordered = sorted(tasks, key=lambda t: (PRIORITY_ORDER.get(t["priority"], 2), -t["effort"]))
    blocks, overflow = [], []
    for t in ordered:
        block_end = clock + timedelta(minutes=t["effort"])
        if block_end <= day_end:
            blocks.append(
                {"start": f"{clock:%H:%M}", "end": f"{block_end:%H:%M}", "task": t["task"], "priority": t["priority"]}
            )
            clock = block_end + timedelta(minutes=buffer_minutes)
        else:
            overflow.append(t)
    booked = sum(t["effort"] for t in ordered if t not in overflow)
    capacity = int((day_end - datetime.strptime(start, "%H:%M")).total_seconds() // 60)
    return {
        "summary": f"{len(blocks)} blocks · {booked} of {capacity} minutes booked ({booked / capacity:.0%}); "
        f"{len(overflow)} task(s) do not fit",
        "schedule": blocks,
        "overflow": [{"task": t["task"], "effort_minutes": t["effort"], "priority": t["priority"]} for t in overflow],
    }


def run(inputs: dict[str, Path], llm=None, **_) -> dict:
    return schedule(read_tasks(inputs["tasks"]))
