import csv
import json
from datetime import datetime, timedelta
from dataclasses import dataclass
from typing import List

# تحويل الأولويات النصية إلى أرقام لتسهيل المقارنة
PRIORITY_MAP = {"low": 1, "medium": 2, "high": 3}

# عدد الدقائق المطلوبة كفاصل بين الاجتماعات (Buffer)
BUFFER_MINUTES = 10


# تعريف Event كهيكل بيانات يمثل حدثًا في التقويم
@dataclass
class Event:
    title: str
    start: datetime
    end: datetime
    priority: int
    event_type: str
    flexible: bool


# تحويل النص إلى datetime
def parse_datetime(s: str) -> datetime:
    return datetime.strptime(s, "%Y-%m-%d %H:%M")


# قراءة الأحداث من ملف CSV وتحويلها إلى قائمة Events
def read_calendar(path=r"D:\Desktop\100_Ai_Agents\3project\calendar.csv") -> List[Event]:
    events = []
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            events.append(Event(
                title=row["title"],
                start=parse_datetime(row["start_time"]),
                end=parse_datetime(row["end_time"]),
                priority=PRIORITY_MAP[row["priority"].lower()],
                event_type=row["type"],
                flexible=row["flexible"].lower() == "yes"
            ))

    # ترتيب الأحداث حسب وقت البداية
    return sorted(events, key=lambda e: e.start)


# اكتشاف التعارضات: تداخل أو عدم وجود Buffer كافي
def detect_conflicts(events: List[Event]):
    conflicts = []

    for i in range(len(events) - 1):
        a = events[i]
        b = events[i + 1]

        # الحالة الأولى: تداخل زمني مباشر
        overlap = a.end > b.start

        # الحالة الثانية: لا يوجد وقت كافٍ بين الحدثين
        no_buffer = (b.start - a.end) < timedelta(minutes=BUFFER_MINUTES)

        if overlap or no_buffer:
            conflict_type = "overlap" if overlap else "no_buffer"

            # شدة التعارض عالية إذا أحد الحدثين عالي الأولوية
            severity = "high" if a.priority == 3 or b.priority == 3 else "medium"

            # اقتراح الحل
            suggestion = suggest_resolution(a, b)

            conflicts.append({
                "event_a": a.title,
                "event_b": b.title,
                "type": conflict_type,
                "severity": severity,
                "suggestion": suggestion
            })

    return conflicts


# اقتراح حل بناءً على المرونة والأولوية
def suggest_resolution(a: Event, b: Event) -> str:
    if a.priority > b.priority and b.flexible:
        return f"Reschedule '{b.title}'"

    if b.priority > a.priority and a.flexible:
        return f"Reschedule '{a.title}'"

    if a.flexible and b.flexible:
        return "Shorten or reschedule one event"

    return "Requires human decision"


# البرنامج الرئيسي
def main():
    events = read_calendar()
    conflicts = detect_conflicts(events)

    # حفظ النتائج في JSON
    with open("conflicts.json", "w", encoding="utf-8") as f:
        json.dump(conflicts, f, indent=2)

    # حفظ تقرير قابل للقراءة البشرية
    with open("conflicts.txt", "w", encoding="utf-8") as f:
        f.write("Calendar Conflict Report\n")
        f.write("=" * 40 + "\n\n")

        for c in conflicts:
            f.write(f"- Conflict between {c['event_a']} and {c['event_b']}\n")
            f.write(f"  Type: {c['type']}, Severity: {c['severity']}\n")
            f.write(f"  Suggested Action: {c['suggestion']}\n\n")

    print("Conflict analysis complete.")
    print(f"Detected {len(conflicts)} conflicts.")


if __name__ == "__main__":
    main()
