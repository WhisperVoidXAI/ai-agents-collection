from datetime import date

from agentkit import find_agent, run_agent
from agentkit.llm import MockLLM


def run(slug, **options):
    return run_agent(find_agent(slug), MockLLM(), **options).data


def test_task_prioritizer_ranks_urgent_high_impact_first_and_separates_blocked():
    plan = run("task-prioritizer", today=date(2025, 12, 21))
    assert plan["top_3"][0]["title"] == "Send proposal to client"
    scores = [t["score"] for t in plan["top_3"] + plan["next_5"]]
    assert scores == sorted(scores, reverse=True)
    assert all("blocked" in t["why"] for t in plan["unblock"])


def test_calendar_resolver_checks_all_pairs_not_only_neighbours(tmp_path):
    csv = tmp_path / "cal.csv"
    csv.write_text(
        "title,start_time,end_time,priority,type,flexible\n"
        "Workshop,2025-01-01 09:00,2025-01-01 12:00,high,meeting,no\n"
        "Call,2025-01-01 09:30,2025-01-01 10:00,low,meeting,yes\n"
        "Review,2025-01-01 10:30,2025-01-01 11:00,medium,meeting,yes\n",
        encoding="utf-8",
    )
    result = run_agent(find_agent("calendar-conflict-resolver"), MockLLM(), {"calendar": csv}).data
    pairs = {(c["event_a"], c["event_b"]) for c in result["conflicts"]}
    assert ("Workshop", "Review") in pairs  # non-adjacent overlap the original missed
    assert all(c["suggestion"].startswith("Move") for c in result["conflicts"] if c["event_a"] == "Workshop")


def test_smart_reminders_schedule_and_overdue():
    early = run("smart-reminders", today=date(2025, 3, 20))
    assert early["reminders"] and not early["overdue"]
    assert [r["remind_on"] for r in early["reminders"]] == sorted(r["remind_on"] for r in early["reminders"])
    late = run("smart-reminders", today=date(2026, 1, 1))
    assert not late["reminders"] and len(late["overdue"]) == 5


def test_time_blocker_respects_workday_and_buffers():
    result = run("time-blocker")
    blocks = result["schedule"]
    assert blocks[0]["start"] == "09:00" and blocks[-1]["end"] <= "17:00"
    assert all(a["end"] < b["start"] for a, b in zip(blocks, blocks[1:], strict=False))


def test_habit_tracker_streaks():
    habits = {h["habit"]: h for h in run("habit-tracker")["habits"]}
    walk = habits["Morning walk"]
    assert walk["tracked_days"] == 5 and walk["completed_days"] == 4 and walk["current_streak"] == 2
    assert walk["best_streak"] >= walk["current_streak"]


def test_knowledge_base_retrieves_relevant_note_and_grounds_answer():
    llm = MockLLM()
    result = run_agent(find_agent("personal-knowledge-base"), llm, question="How do vector databases search?").data
    assert "Vector databases" in result["sources"][0]["note"]
    assert "[1] Vector databases" in llm.calls[-1]["user"] and "ONLY" in llm.calls[-1]["system"]
