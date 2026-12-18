"""Task Prioritizer — rule-based daily plan.

score = 2 × urgency(0–5) + 3 × impact(1–3) + quick-win bonus − blocked penalty
Unblocked tasks are ranked into Top 3 and Next 5; blocked tasks go to "Unblock";
low-urgency, low-impact leftovers go to "Defer".

CSV columns: title, description, deadline (YYYY-MM-DD, optional), effort (S/M/L or minutes such as 25m),
impact (low/medium/high), blocked (yes/no), tags (comma separated).
"""

from __future__ import annotations

import csv
from dataclasses import dataclass, field
from datetime import date, datetime
from pathlib import Path

EFFORT_DEFAULTS_MIN = {"S": 15, "M": 45, "L": 90}
IMPACT_MAP = {"low": 1, "medium": 2, "high": 3}
WEIGHTS = {"urgency": 2.0, "importance": 3.0, "quickwin_bonus": 1.0, "blocked_penalty": 5.0}
TOP_COUNT, NEXT_COUNT = 3, 5


@dataclass
class Task:
    title: str
    description: str = ""
    deadline: date | None = None
    effort_min: int = 45
    impact: int = 2
    blocked: bool = False
    tags: list[str] = field(default_factory=list)


def parse_effort(value: str) -> int:
    value = (value or "").strip()
    if not value:
        return EFFORT_DEFAULTS_MIN["M"]
    if value.upper() in EFFORT_DEFAULTS_MIN:
        return EFFORT_DEFAULTS_MIN[value.upper()]
    digits = value.lower().replace("min", "").replace("m", "").strip()
    try:
        return max(5, int(digits))
    except ValueError:
        return EFFORT_DEFAULTS_MIN["M"]


def read_tasks(path: Path) -> list[Task]:
    tasks = []
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            title = (row.get("title") or "").strip()
            if not title:
                continue
            deadline = (row.get("deadline") or "").strip()
            tasks.append(
                Task(
                    title=title,
                    description=(row.get("description") or "").strip(),
                    deadline=datetime.strptime(deadline, "%Y-%m-%d").date() if deadline else None,
                    effort_min=parse_effort(row.get("effort", "")),
                    impact=IMPACT_MAP.get((row.get("impact") or "medium").strip().lower(), 2),
                    blocked=(row.get("blocked") or "").strip().lower() in {"yes", "true", "1", "y"},
                    tags=[t.strip() for t in (row.get("tags") or "").split(",") if t.strip()],
                )
            )
    return tasks


def urgency(days_left: int | None) -> float:
    if days_left is None:
        return 0.5
    if days_left <= 0:
        return 5.0
    if days_left == 1:
        return 4.0
    if days_left <= 3:
        return 3.0
    if days_left <= 7:
        return 2.0
    return 1.0


def score(task: Task, today: date) -> tuple[float, list[str]]:
    days_left = (task.deadline - today).days if task.deadline else None
    quick = task.effort_min <= 15
    value = (
        WEIGHTS["urgency"] * urgency(days_left)
        + WEIGHTS["importance"] * task.impact
        + (WEIGHTS["quickwin_bonus"] if quick else 0)
        - (WEIGHTS["blocked_penalty"] if task.blocked else 0)
    )
    reasons = []
    if days_left is None:
        reasons.append("no deadline")
    elif days_left < 0:
        reasons.append(f"overdue by {-days_left} day(s)")
    elif days_left == 0:
        reasons.append("due today")
    elif days_left <= 3:
        reasons.append(f"due in {days_left} day(s)")
    reasons.append({3: "high impact", 2: "medium impact", 1: "low impact"}[task.impact])
    if quick:
        reasons.append("quick win")
    if task.blocked:
        reasons.append("blocked — needs an unblock step")
    return round(value, 2), reasons


def build_plan(tasks: list[Task], today: date) -> dict:
    scored = sorted(((t, *score(t, today)) for t in tasks), key=lambda x: (-x[1], x[0].effort_min, x[0].title.lower()))

    def item(t: Task, s: float, why: list[str]) -> dict:
        return {
            "title": t.title,
            "deadline": t.deadline.isoformat() if t.deadline else None,
            "effort_min": t.effort_min,
            "score": s,
            "why": ", ".join(why),
            "tags": t.tags,
        }

    unblocked = [x for x in scored if not x[0].blocked]
    rest = unblocked[TOP_COUNT + NEXT_COUNT :]
    defer = [x for x in rest if x[0].impact == 1 and (x[0].deadline is None or (x[0].deadline - today).days > 7)]
    later = [x for x in rest if x not in defer]
    top = unblocked[:TOP_COUNT]
    return {
        "generated_for": today.isoformat(),
        "summary": f"{len(tasks)} tasks · focus time for Top {TOP_COUNT}: {sum(t.effort_min for t, *_ in top)} min",
        "top_3": [item(*x) for x in top],
        "next_5": [item(*x) for x in unblocked[TOP_COUNT : TOP_COUNT + NEXT_COUNT]],
        "unblock": [item(*x) for x in scored if x[0].blocked],
        "later": [item(*x) for x in later],
        "defer": [item(*x) for x in defer],
    }


def run(inputs: dict[str, Path], llm=None, today: date | None = None, **_) -> dict:
    tasks = read_tasks(inputs["tasks"])
    if not tasks:
        raise ValueError("no tasks found — check the CSV has a 'title' column")
    return build_plan(tasks, today or date.today())
