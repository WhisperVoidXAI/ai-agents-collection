"""Run an agent: build the prompt, call the model, validate (with one repair round), save outputs."""

from __future__ import annotations

import json
import logging
from dataclasses import dataclass, field
from pathlib import Path

from agentkit.llm import LLM
from agentkit.registry import Agent
from agentkit.render import to_markdown
from agentkit.structured import StructuredOutputError, extract_json, schema_instructions, validate

log = logging.getLogger("agentkit")
MAX_INPUT_CHARS = 60_000


@dataclass
class AgentResult:
    agent: Agent
    data: dict
    model: str
    warnings: list[str] = field(default_factory=list)

    @property
    def markdown(self) -> str:
        return to_markdown(self.agent.name, self.data, self.model)

    def save(self, output_dir: Path) -> tuple[Path, Path]:
        output_dir.mkdir(parents=True, exist_ok=True)
        json_path, md_path = output_dir / "result.json", output_dir / "report.md"
        json_path.write_text(json.dumps(self.data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        md_path.write_text(self.markdown, encoding="utf-8")
        return json_path, md_path


def read_inputs(agent: Agent, files: dict[str, Path] | None = None, text: str | None = None) -> dict[str, str]:
    """Load the agent's inputs: explicit files, a single inline text, or the bundled examples."""
    if text is not None:
        if len(agent.inputs) > 1:
            raise ValueError(f"{agent.slug} needs {len(agent.inputs)} inputs ({', '.join(agent.inputs)}); use --input")
        return {next(iter(agent.inputs)): text}
    paths = {**agent.example_inputs(), **(files or {})}
    unknown = set(files or {}) - set(agent.inputs)
    if unknown:
        raise ValueError(f"unknown input(s) {sorted(unknown)}; {agent.slug} expects {list(agent.inputs)}")
    contents = {}
    for name, path in paths.items():
        if not Path(path).is_file():
            raise FileNotFoundError(f"input '{name}' not found: {path}")
        content = Path(path).read_text(encoding="utf-8").strip()
        if not content:
            raise ValueError(f"input '{name}' is empty: {path}")
        if len(content) > MAX_INPUT_CHARS:
            log.warning("input '%s' truncated to %d characters", name, MAX_INPUT_CHARS)
            content = content[:MAX_INPUT_CHARS]
        contents[name] = content
    return contents


def build_user_message(inputs: dict[str, str]) -> str:
    if len(inputs) == 1:
        return next(iter(inputs.values()))
    return "\n\n".join(f"## {name.replace('_', ' ').title()}\n{content}" for name, content in inputs.items())


def run_llm_agent(agent: Agent, inputs: dict[str, str], llm: LLM) -> AgentResult:
    schema = agent.schema
    system = agent.prompt + schema_instructions(schema)
    user = build_user_message(inputs)
    reply = llm.complete_json(system, user, agent.temperature)
    warnings: list[str] = []
    try:
        data = extract_json(reply)
        problems = validate(data, schema)
    except StructuredOutputError as exc:
        data, problems = {}, [str(exc)]
    if problems:  # one repair round: show the model exactly what was wrong
        log.info("repairing output of %s: %s", agent.slug, problems)
        repair = (
            f"{user}\n\n---\nYour previous answer did not match the required JSON structure:\n"
            + "\n".join(f"- {p}" for p in problems[:20])
            + f"\n\nPrevious answer:\n{reply[:4000]}\n\nReturn the corrected JSON object only."
        )
        reply = llm.complete_json(system, repair, agent.temperature)
        data = extract_json(reply)
        warnings = validate(data, schema)
        for key, default in schema.items():  # guarantee top-level keys exist for downstream code
            data.setdefault(key, default)
    return AgentResult(agent, data, llm.model, warnings)


def run_agent(agent: Agent, llm: LLM, files: dict[str, Path] | None = None, text: str | None = None,
              **options) -> AgentResult:  # fmt: skip
    if agent.kind == "python":
        paths = {**agent.example_inputs(), **(files or {})}
        data = agent.module().run(paths, llm=llm, **options)
        return AgentResult(agent, data, llm.model if getattr(agent.module(), "USES_LLM", False) else "rule-based")
    return run_llm_agent(agent, read_inputs(agent, files, text), llm)
