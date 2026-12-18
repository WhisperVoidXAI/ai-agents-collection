"""Smart Reminders — schedules reminders before each deadline based on priority.

high → 7, 3, 1 and 0 days before; medium → 3 and 1 days before; low → 1 day before.
Reminders already in the past are skipped; tasks whose deadline has passed are listed as overdue
(the original silently produced an empty plan for them).

CSV columns: task, deadline (YYYY-MM-DD), priority (low/medium/high), context.
"""

from __future__ import annotations

import csv
from datetime import date, datetime, timedelta
from pathlib import Path

PRIORITY_RULES = {"high": [7, 3, 1, 0], "medium": [3, 1], "low": [1]}


def read_tasks(path: Path) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as f:
        return [
            {
                "task": r["task"].strip(),
                "deadline": datetime.strptime(r["deadline"].strip(), "%Y-%m-%d").date(),
                "priority": r.get("priority", "medium").strip().lower(),
                "context": r.get("context", "").strip(),
            }
            for r in csv.DictReader(f)
            if r.get("task", "").strip()
        ]


def build_reminders(tasks: list[dict], today: date) -> dict:
    reminders, overdue = [], []
    for t in tasks:
        if t["deadline"] < today:
            overdue.append(
                {
                    "task": t["task"],
                    "deadline": t["deadline"].isoformat(),
                    "days_overdue": (today - t["deadline"]).days,
                    "priority": t["priority"],
                }
            )
            continue
        for days in PRIORITY_RULES.get(t["priority"], [1]):
            when = t["deadline"] - timedelta(days=days)
            if when >= today:
                due = "today" if days == 0 else f"in {days} day(s)"
                reminders.append(
                    {
                        "remind_on": when.isoformat(),
                        "task": t["task"],
                        "priority": t["priority"],
                        "context": t["context"],
                        "message": f"'{t['task']}' is due {due} ({t['deadline']}).",
                    }
                )
    reminders.sort(key=lambda r: (r["remind_on"], -len(PRIORITY_RULES.get(r["priority"], []))))
    overdue.sort(key=lambda o: -o["days_overdue"])
    return {
        "generated_for": today.isoformat(),
        "summary": f"{len(reminders)} reminders for {len(tasks) - len(overdue)} upcoming tasks; {len(overdue)} overdue",
        "reminders": reminders,
        "overdue": overdue,
    }


def run(inputs: dict[str, Path], llm=None, today: date | None = None, **_) -> dict:
    return build_reminders(read_tasks(inputs["tasks"]), today or date.today())
