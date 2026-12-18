"""Habit Tracker — consistency, current and best streaks, and what needs attention.

CSV columns: habit, date (YYYY-MM-DD), completed (yes/no), notes.
"""

from __future__ import annotations

import csv
from collections import defaultdict
from datetime import datetime
from pathlib import Path

STRONG, WEAK = 75.0, 50.0


def read_habits(path: Path) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as f:
        return [
            {
                "habit": r["habit"].strip(),
                "date": datetime.strptime(r["date"].strip(), "%Y-%m-%d").date(),
                "completed": r["completed"].strip().lower() in {"yes", "y", "true", "1"},
                "notes": (r.get("notes") or "").strip(),
            }
            for r in csv.DictReader(f)
            if r.get("habit", "").strip()
        ]


def analyse(records: list[dict]) -> dict:
    by_habit = defaultdict(list)
    for r in records:
        by_habit[r["habit"]].append(r)
    habits = []
    for name, entries in by_habit.items():
        entries.sort(key=lambda e: e["date"])
        done = [e["completed"] for e in entries]
        consistency = round(100 * sum(done) / len(done), 1)
        current = next((i for i, d in enumerate(reversed(done)) if not d), len(done))
        best = run_len = 0
        for d in done:
            run_len = run_len + 1 if d else 0
            best = max(best, run_len)
        status = "strong" if consistency >= STRONG else "building" if consistency >= WEAK else "at risk"
        advice = {
            "strong": "Keep the routine as it is.",
            "building": "Anchor it to an existing routine to make it automatic.",
            "at risk": "Make it smaller or move it to a better time of day.",
        }[status]
        habits.append(
            {
                "habit": name,
                "status": status,
                "consistency_percent": consistency,
                "completed_days": sum(done),
                "tracked_days": len(done),
                "current_streak": current,
                "best_streak": best,
                "missed_days": [e["date"].isoformat() for e in entries if not e["completed"]],
                "notes_on_missed_days": [
                    f"{e['date']}: {e['notes']}" for e in entries if not e["completed"] and e["notes"]
                ],
                "advice": advice,
            }
        )
    habits.sort(key=lambda h: h["consistency_percent"])
    at_risk = [h["habit"] for h in habits if h["status"] == "at risk"]
    return {
        "summary": f"{len(habits)} habits tracked; "
        + (f"needs attention: {', '.join(at_risk)}" if at_risk else "no habit at risk"),
        "habits": habits,
    }


def run(inputs: dict[str, Path], llm=None, **_) -> dict:
    return analyse(read_habits(inputs["habits"]))
