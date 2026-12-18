"""agentkit — a small framework for running structured-output AI agents.

Every agent is a folder under ``agents/<category>/<slug>/`` with an ``agent.toml`` manifest.
LLM agents add a ``prompt.md`` (role and rules) and a ``schema.json`` (the JSON the model must
return); rule-based agents add an ``agent.py`` with a ``run(inputs, llm)`` function.
"""

from agentkit.registry import Agent, find_agent, load_agents
from agentkit.runner import AgentResult, run_agent

__all__ = ["Agent", "AgentResult", "find_agent", "load_agents", "run_agent"]
__version__ = "2.0.0"
