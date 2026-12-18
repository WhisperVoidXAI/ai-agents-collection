import pytest

from agentkit.structured import StructuredOutputError, extract_json, validate

SCHEMA = {"title": "", "items": [{"name": "", "score": 0}], "tags": [], "ok": True}


@pytest.mark.parametrize("reply", [
    '{"a": 1}',
    '```json\n{"a": 1}\n```',
    'Sure! Here is the JSON:\n{"a": 1}\nHope it helps.',
])  # fmt: skip
def test_extract_json_tolerates_fences_and_chatter(reply):
    assert extract_json(reply) == {"a": 1}


@pytest.mark.parametrize("reply", ["no json here", "[1, 2]", "{broken"])
def test_extract_json_rejects_non_objects(reply):
    with pytest.raises(StructuredOutputError):
        extract_json(reply)


def test_validate_accepts_matching_data():
    data = {"title": "x", "items": [{"name": "a", "score": 3}], "tags": ["t"], "ok": False, "extra": 1}
    assert validate(data, SCHEMA) == []


def test_validate_reports_every_problem_with_its_path():
    data = {"title": "x", "items": [{"name": "a"}, "oops"], "tags": "t", "ok": "yes"}
    problems = validate(data, SCHEMA)
    assert "$.items[0].score: missing" in problems
    assert "$.items[1]: expected object, got str" in problems
    assert "$.tags: expected list, got str" in problems
    assert "$.ok: expected boolean" in problems
