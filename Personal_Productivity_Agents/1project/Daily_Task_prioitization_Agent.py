import csv
import json
from dataclasses import dataclass
from datetime import date, datetime
from typing import List, Dict, Optional, Tuple

# ----------------------------
# التهيئة (يمكن تعديلها)
# ----------------------------
EFFORT_DEFAULTS_MIN = {"S": 15, "M": 45, "L": 90}  # الجهد الافتراضي بالدقائق
IMPACT_MAP = {"low": 1, "medium": 2, "high": 3}   # خريطة الأثر

# أوزان عناصر الحساب
WEIGHTS = {
    "urgency": 2.0,          # وزن العجلة
    "importance": 3.0,       # وزن الأهمية
    "quickwin_bonus": 1.0,   # مكافأة المهام السريعة
    "blocked_penalty": 5.0,  # عقوبة المهام المحجوبة
}

TOP3_COUNT = 3
NEXT5_COUNT = 5

# ----------------------------
# تعريف الكلاس Task
# ----------------------------
@dataclass
class Task:
    title: str
    description: str
    deadline: Optional[date]  # None إذا لا يوجد موعد نهائي
    effort_min: int           # الجهد بالدقائق
    impact: int               # 1: منخفض، 2: متوسط، 3: عالي
    blocked: bool             # محجوبة أم لا
    tags: List[str]

# ----------------------------
# دوال مساعدة
# ----------------------------
def parse_date(s: str) -> Optional[date]:
    """تحويل النص إلى تاريخ، أو None إذا فارغ"""
    s = (s or "").strip()
    if not s:
        return None
    return datetime.strptime(s, "%Y-%m-%d").date()

def parse_effort(s: str) -> int:
    """تحويل قيمة الجهد إلى دقائق"""
    s = (s or "").strip()
    if not s:
        return EFFORT_DEFAULTS_MIN["M"]
    if s.upper() in EFFORT_DEFAULTS_MIN:
        return EFFORT_DEFAULTS_MIN[s.upper()]
    # دعم صيغ مثل "25m"
    s = s.lower().replace("min", "").replace("m", "").strip()
    try:
        val = int(s)
        return max(5, val)
    except ValueError:
        return EFFORT_DEFAULTS_MIN["M"]

def parse_bool(s: str) -> bool:
    """تحويل نص إلى قيمة منطقية"""
    return (s or "").strip().lower() in {"yes", "true", "1", "y"}

def days_until(d: Optional[date]) -> Optional[int]:
    """عدد الأيام المتبقية حتى الموعد النهائي"""
    if d is None:
        return None
    return (d - date.today()).days

def urgency_score(days_left: Optional[int]) -> float:
    """
    حساب العجلة على مقياس 0–5
    """
    if days_left is None:
        return 0.5
    if days_left < 0:
        return 5.0
    if days_left == 0:
        return 5.0
    if days_left == 1:
        return 4.0
    if days_left <= 3:
        return 3.0
    if days_left <= 7:
        return 2.0
    return 1.0

def quickwin_bonus(effort_min: int) -> float:
    """مكافأة للمهام السريعة (<=15 دقيقة)"""
    return 1.0 if effort_min <= 15 else 0.0

# ----------------------------
# حساب الدرجة لكل مهمة
# ----------------------------
def compute_score(task: Task) -> Tuple[float, Dict[str, float]]:
    dleft = days_until(task.deadline)
    urg = urgency_score(dleft)
    imp = float(task.impact)
    qwb = quickwin_bonus(task.effort_min) * WEIGHTS["quickwin_bonus"]
    bpen = WEIGHTS["blocked_penalty"] if task.blocked else 0.0

    score = (WEIGHTS["urgency"] * urg) + (WEIGHTS["importance"] * imp) + qwb - bpen
    breakdown = {
        "urgency": urg,
        "importance": imp,
        "quickwin": qwb,
        "blocked_penalty": bpen,
        "final_score": score,
    }
    return score, breakdown

def reason(task: Task, breakdown: Dict[str, float]) -> str:
    """تفسير سبب ترتيب المهمة"""
    reasons = []

    dleft = days_until(task.deadline)
    if dleft is not None:
        if dleft < 0:
            reasons.append("Overdue")
        elif dleft == 0:
            reasons.append("Due today")
        elif dleft <= 3:
            reasons.append("Due soon")
    else:
        reasons.append("No deadline")

    if task.impact == 3:
        reasons.append("High impact")
    elif task.impact == 2:
        reasons.append("Medium impact")

    if task.effort_min <= 15:
        reasons.append("Quick win")

    if task.blocked:
        reasons.append("Blocked (needs unblock step)")

    return ", ".join(reasons)

# ----------------------------
# قراءة المهام من CSV
# ----------------------------
def read_tasks(path: str) -> List[Task]:
    tasks: List[Task] = []
    with open(path, "r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            title = (row.get("title") or "").strip()
            if not title:
                continue
            desc = (row.get("description") or "").strip()
            deadline = parse_date(row.get("deadline") or "")
            effort_min = parse_effort(row.get("effort") or "")
            impact_str = (row.get("impact") or "medium").strip().lower()
            impact = IMPACT_MAP.get(impact_str, 2)
            blocked = parse_bool(row.get("blocked") or "no")
            tags = [t.strip() for t in (row.get("tags") or "").split(",") if t.strip()]

            tasks.append(Task(
                title=title,
                description=desc,
                deadline=deadline,
                effort_min=effort_min,
                impact=impact,
                blocked=blocked,
                tags=tags
            ))
    return tasks

# ----------------------------
# بناء خطة الأولويات
# ----------------------------
def build_plan(tasks: List[Task]) -> Dict:
    scored = []
    for t in tasks:
        s, breakdown = compute_score(t)
        scored.append((t, s, breakdown))

    # ترتيب حسب الدرجة تنازليًا، ثم الجهد تصاعديًا، ثم العنوان
    scored.sort(key=lambda x: (-x[1], x[0].effort_min, x[0].title.lower()))

    unblocked = [(t, s, b) for (t, s, b) in scored if not t.blocked]
    blocked = [(t, s, b) for (t, s, b) in scored if t.blocked]

    top3 = unblocked[:TOP3_COUNT]
    next5 = unblocked[TOP3_COUNT:TOP3_COUNT + NEXT5_COUNT]

    # تأجيل المهام غير المهمة وغير العاجلة
    defer = []
    for (t, s, b) in unblocked[TOP3_COUNT + NEXT5_COUNT:]:
        dleft = days_until(t.deadline)
        low_urg = (urgency_score(dleft) <= 1.0)
        low_imp = (t.impact <= 1)
        if low_urg and low_imp:
            defer.append((t, s, b))

    def serialize(items):
        out = []
        for (t, s, b) in items:
            out.append({
                "title": t.title,
                "description": t.description,
                "deadline": t.deadline.isoformat() if t.deadline else None,
                "effort_min": t.effort_min,
                "impact": t.impact,
                "blocked": t.blocked,
                "tags": t.tags,
                "score": round(s, 2),
                "reason": reason(t, b),
                "score_breakdown": {k: round(v, 2) for k, v in b.items()},
            })
        return out

    plan = {
        "generated_on": date.today().isoformat(),
        "top3": serialize(top3),
        "next5": serialize(next5),
        "unblock": serialize(blocked),
        "defer": serialize(defer),
        "assumptions": {
            "effort_defaults_min": EFFORT_DEFAULTS_MIN,
            "impact_map": IMPACT_MAP,
            "weights": WEIGHTS,
            "top3_count": TOP3_COUNT,
            "next5_count": NEXT5_COUNT,
        }
    }
    return plan

# ----------------------------
# عرض ملخص الخطة
# ----------------------------
def render_summary(plan: Dict) -> str:
    lines = []
    lines.append(f"Daily Task Prioritization Plan ({plan['generated_on']})")
    lines.append("=" * 45)

    def section(name: str, items: List[Dict]):
        lines.append(f"\n{name}")
        lines.append("-" * len(name))
        if not items:
            lines.append("  (none)")
            return
        for i, it in enumerate(items, 1):
            dl = it["deadline"] or "none"
            lines.append(f"{i}. {it['title']}  | deadline: {dl} | effort: {it['effort_min']}m | score: {it['score']}")
            lines.append(f"   Why: {it['reason']}")

    section("TOP 3 (Do these first)", plan["top3"])
    section("NEXT 5", plan["next5"])
    section("UNBLOCK (Blocked tasks)", plan["unblock"])
    section("DEFER (Low urgency/impact)", plan["defer"])

    return "\n".join(lines)

# ----------------------------
# البرنامج الرئيسي
# ----------------------------
def main():
    tasks = read_tasks(r"D:\Desktop\100_Ai_Agents\1project\tasks.csv")
    if not tasks:
        print("No tasks found in tasks.csv")
        return

    plan = build_plan(tasks)

    # حفظ النتائج
    with open("plan.json", "w", encoding="utf-8") as f:
        json.dump(plan, f, indent=2)

    summary = render_summary(plan)
    with open("plan.txt", "w", encoding="utf-8") as f:
        f.write(summary)

    print(summary)
    print("\nSaved: plan.json and plan.txt")

if __name__ == "__main__":
    main()