"""Serve every agent over HTTP.

uvicorn agentkit.api:app --reload        # docs at http://127.0.0.1:8000/docs
"""

from __future__ import annotations

import os

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from agentkit.llm import MissingAPIKeyError, get_llm
from agentkit.registry import CATEGORIES, find_agent, load_agents
from agentkit.runner import run_llm_agent

DESCRIPTION = "44 structured-output LLM agents behind one API (the 6 file-based productivity agents use the CLI)."
app = FastAPI(title="AI Agents Collection", version="2.0.0", description=DESCRIPTION)


class RunRequest(BaseModel):
    inputs: dict[str, str] = Field(..., description="input name → text", examples=[{"text": "their going tomorow"}])


@app.get("/agents")
def list_agents() -> list[dict]:
    return [{"slug": a.slug, "name": a.name, "category": CATEGORIES[a.category], "description": a.description,
             "inputs": list(a.inputs), "kind": a.kind} for a in load_agents()]  # fmt: skip


@app.post("/agents/{slug}/run")
def run(slug: str, request: RunRequest) -> dict:
    try:
        agent = find_agent(slug)
    except KeyError as exc:
        raise HTTPException(404, str(exc.args[0])) from exc
    if agent.kind != "llm":
        raise HTTPException(400, f"{slug} is a file-based agent; run it with the CLI")
    missing = set(agent.inputs) - set(request.inputs)
    if missing:
        raise HTTPException(422, f"missing inputs: {sorted(missing)}")
    try:
        llm = get_llm(mock=os.getenv("AGENT_MOCK") == "1")
    except MissingAPIKeyError as exc:
        raise HTTPException(503, str(exc)) from exc
    result = run_llm_agent(agent, {k: request.inputs[k] for k in agent.inputs}, llm)
    return {"agent": slug, "model": result.model, "output": result.data, "warnings": result.warnings}
