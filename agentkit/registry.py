"""Discover agents from their ``agent.toml`` manifests."""

from __future__ import annotations

import importlib.util
import json
import sys
from dataclasses import dataclass, field
from functools import cache
from pathlib import Path

if sys.version_info >= (3, 11):
    import tomllib
else:  # pragma: no cover
    import tomli as tomllib

AGENTS_DIR = Path(__file__).resolve().parent.parent / "agents"
CATEGORIES = {
    "business": "Business Operations",
    "marketing": "Marketing & Growth",
    "productivity": "Personal Productivity",
    "research": "Research & Analysis",
    "writing": "Writing & Content",
}


@dataclass(frozen=True)
class Agent:
    slug: str
    name: str
    category: str
    description: str
    kind: str  # "llm" or "python"
    folder: Path
    inputs: dict[str, str] = field(default_factory=dict)  # input name -> example file
    temperature: float = 0.3
    language: str = "en"

    @property
    def prompt(self) -> str:
        return (self.folder / "prompt.md").read_text(encoding="utf-8").strip()

    @property
    def schema(self) -> dict:
        return json.loads((self.folder / "schema.json").read_text(encoding="utf-8"))

    def example_inputs(self) -> dict[str, Path]:
        return {name: self.folder / "examples" / file for name, file in self.inputs.items()}

    def module(self):
        """Import the rule-based agent's ``agent.py``."""
        name = f"agents_{self.category}_{self.slug.replace('-', '_')}"
        if name not in sys.modules:
            spec = importlib.util.spec_from_file_location(name, self.folder / "agent.py")
            module = importlib.util.module_from_spec(spec)
            sys.modules[name] = module
            spec.loader.exec_module(module)
        return sys.modules[name]


@cache
def load_agents(root: Path = AGENTS_DIR) -> tuple[Agent, ...]:
    agents = []
    for manifest in sorted(root.glob("*/*/agent.toml")):
        meta = tomllib.loads(manifest.read_text(encoding="utf-8"))
        agents.append(
            Agent(
                slug=manifest.parent.name,
                name=meta["name"],
                category=manifest.parent.parent.name,
                description=meta["description"],
                kind=meta.get("kind", "llm"),
                folder=manifest.parent,
                inputs=meta.get("inputs", {}),
                temperature=float(meta.get("temperature", 0.3)),
                language=meta.get("language", "en"),
            )
        )
    return tuple(agents)


def find_agent(slug: str) -> Agent:
    matches = [a for a in load_agents() if a.slug == slug]
    if not matches:
        close = [a.slug for a in load_agents() if slug.lower() in a.slug]
        hint = f" Did you mean: {', '.join(close)}?" if close else " Run `python -m agentkit list`."
        raise KeyError(f"unknown agent '{slug}'.{hint}")
    return matches[0]
