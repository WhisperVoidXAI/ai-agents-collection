import json
from dataclasses import dataclass, field

import pytest

from agentkit import find_agent, load_agents, run_agent
from agentkit.llm import MockLLM
from agentkit.registry import CATEGORIES
from agentkit.runner import build_user_message, read_inputs


@dataclass
class ScriptedLLM:
    """Returns pre-written replies in order and records the prompts it received."""

    replies: list[str]
    model: str = "scripted"
    calls: list[tuple[str, str]] = field(default_factory=list)

    def complete_json(self, system, user, temperature):
        self.calls.append((system, user))
        return self.replies[len(self.calls) - 1]


def test_catalogue_is_complete_and_consistent():
    agents = load_agents()
    assert len(agents) == 50
    assert len({a.slug for a in agents}) == 50
    assert {a.category for a in agents} == set(CATEGORIES)
    for agent in agents:
        assert agent.description and agent.inputs
        for path in agent.example_inputs().values():
            assert path.is_file() and path.read_text(encoding="utf-8").strip(), path
        if agent.kind == "llm":
            assert agent.prompt and isinstance(agent.schema, dict) and agent.schema
            assert 0 <= agent.temperature <= 1
        else:
            assert callable(agent.module().run)


@pytest.mark.parametrize("agent", load_agents(), ids=lambda a: a.slug)
def test_every_agent_runs_end_to_end_offline(agent, tmp_path):
    result = run_agent(agent, MockLLM(), question="What is RAG?")
    assert result.data and not result.warnings
    json_path, md_path = result.save(tmp_path)
    assert json.loads(json_path.read_text(encoding="utf-8")) == result.data
    assert md_path.read_text(encoding="utf-8").startswith(f"# {agent.name}")


def test_invalid_reply_triggers_one_repair_round():
    agent = find_agent("grammar-corrector")
    llm = ScriptedLLM(['```json\n{"corrected_text": "Hi."}\n```', '{"corrected_text": "Hi.", "notes": ["fixed"]}'])
    result = run_agent(agent, llm, text="hi")
    assert result.data == {"corrected_text": "Hi.", "notes": ["fixed"]} and not result.warnings
    assert len(llm.calls) == 2 and "$.notes: missing" in llm.calls[1][1]


def test_still_invalid_after_repair_returns_warnings_and_defaults():
    agent = find_agent("grammar-corrector")
    result = run_agent(agent, ScriptedLLM(['{"corrected_text": "Hi."}', '{"corrected_text": "Hi."}']), text="hi")
    assert result.data["notes"] == [] and result.warnings == ["$.notes: missing"]


def test_multi_input_agents_label_each_section():
    agent = find_agent("resume-optimizer")
    message = build_user_message(read_inputs(agent))
    assert message.startswith("## Resume\n") and "\n## Job\n" in message


def test_input_validation(tmp_path):
    agent = find_agent("resume-optimizer")
    with pytest.raises(ValueError, match="needs 2 inputs"):
        read_inputs(agent, text="x")
    with pytest.raises(FileNotFoundError):
        read_inputs(agent, {"job": tmp_path / "missing.txt"})
    with pytest.raises(ValueError, match="unknown input"):
        read_inputs(agent, {"cv": tmp_path / "x.txt"})
    with pytest.raises(KeyError, match="resume-optimizer"):
        find_agent("resume")
