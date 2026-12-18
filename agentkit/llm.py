"""LLM access: any OpenAI-compatible endpoint, or an offline mock for demos and tests."""

from __future__ import annotations

import hashlib
import json
import math
import os
import re
from dataclasses import dataclass, field
from typing import Protocol

DEFAULT_MODEL = "gpt-4.1-mini"
DEFAULT_EMBEDDING_MODEL = "text-embedding-3-small"


class LLM(Protocol):
    model: str

    def complete_json(self, system: str, user: str, temperature: float) -> str: ...

    def complete_text(self, system: str, user: str, temperature: float) -> str: ...

    def embed(self, texts: list[str]) -> list[list[float]]: ...


class MissingAPIKeyError(RuntimeError):
    pass


@dataclass
class OpenAILLM:
    """Chat + embeddings through the OpenAI SDK.

    Works with OpenAI and any OpenAI-compatible server (Azure, Groq, OpenRouter, Ollama, vLLM …)
    via ``OPENAI_BASE_URL``. JSON mode is requested so the reply is always a JSON object.
    """

    model: str = field(default_factory=lambda: os.getenv("AGENT_MODEL", DEFAULT_MODEL))
    embedding_model: str = field(default_factory=lambda: os.getenv("AGENT_EMBEDDING_MODEL", DEFAULT_EMBEDDING_MODEL))
    timeout: float = 60.0
    max_retries: int = 3

    def __post_init__(self) -> None:
        if not os.getenv("OPENAI_API_KEY"):
            raise MissingAPIKeyError(
                "OPENAI_API_KEY is not set. Copy .env.example to .env and add your key, "
                "or run with --mock to try the agents offline."
            )
        from openai import OpenAI

        self._client = OpenAI(timeout=self.timeout, max_retries=self.max_retries)

    def _chat(self, system: str, user: str, temperature: float, json_mode: bool) -> str:
        kwargs = {"response_format": {"type": "json_object"}} if json_mode else {}
        response = self._client.chat.completions.create(
            model=self.model,
            temperature=temperature,
            messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
            **kwargs,
        )
        return response.choices[0].message.content or ""

    def complete_json(self, system: str, user: str, temperature: float) -> str:
        return self._chat(system, user, temperature, json_mode=True)

    def complete_text(self, system: str, user: str, temperature: float) -> str:
        return self._chat(system, user, temperature, json_mode=False)

    def embed(self, texts: list[str]) -> list[list[float]]:
        response = self._client.embeddings.create(model=self.embedding_model, input=texts)
        return [item.embedding for item in response.data]


@dataclass
class MockLLM:
    """Deterministic offline stand-in: returns schema-shaped placeholder JSON and hashed embeddings.

    Lets every agent run end-to-end (parsing, validation, rendering, files) without an API key.
    """

    model: str = "mock"
    calls: list[dict] = field(default_factory=list)

    def complete_json(self, system: str, user: str, temperature: float) -> str:
        self.calls.append({"system": system, "user": user, "temperature": temperature})
        match = re.search(r"<schema>\s*(\{.*\})\s*</schema>", system, re.S)
        template = json.loads(match.group(1)) if match else {}
        return json.dumps(_fill(template, "sample"), ensure_ascii=False)

    def complete_text(self, system: str, user: str, temperature: float) -> str:
        self.calls.append({"system": system, "user": user, "temperature": temperature})
        return "[mock answer] " + user.strip().splitlines()[-1][:200]

    def embed(self, texts: list[str]) -> list[list[float]]:
        return [_hash_embedding(t) for t in texts]


def _fill(template, label: str):
    if isinstance(template, dict):
        return {k: _fill(v, k) for k, v in template.items()}
    if isinstance(template, list):
        return [_fill(template[0], label)] if template else [f"[mock {label} 1]", f"[mock {label} 2]"]
    if isinstance(template, bool):
        return True
    if isinstance(template, int | float):
        return 1
    return f"[mock {label}]"


def _hash_embedding(text: str, dim: int = 256) -> list[float]:
    """Bag-of-words hashed into ``dim`` buckets — crude but deterministic semantic overlap."""
    vec = [0.0] * dim
    for word in re.findall(r"\w+", text.lower()):
        vec[int(hashlib.md5(word.encode()).hexdigest(), 16) % dim] += 1.0
    norm = math.sqrt(sum(v * v for v in vec)) or 1.0
    return [v / norm for v in vec]


def get_llm(mock: bool = False) -> LLM:
    return MockLLM() if mock else OpenAILLM()
