"""Personal Knowledge Base — retrieval-augmented answers from your own notes.

1. Each non-empty paragraph/line of the notes file is a chunk.
2. Chunks are embedded once and cached next to the notes (``.<name>.embeddings.json``), keyed by
   a hash of the text and the embedding model, so re-runs only embed new or changed notes.
3. The question is embedded, the top-k chunks are retrieved by cosine similarity, and the model
   answers using ONLY those chunks, citing them as [1], [2] … — or says the notes do not cover it.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np

USES_LLM = True
TOP_K = 3
MIN_SIMILARITY = 0.15
SYSTEM = (
    "You answer questions using ONLY the numbered notes provided. Cite the notes you use like [1]. "
    "If the notes do not contain the answer, say so plainly. Answer in the language of the question."
)


def read_chunks(path: Path) -> list[str]:
    return [line.strip() for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def embed_with_cache(chunks: list[str], llm, cache_path: Path) -> np.ndarray:
    model = getattr(llm, "embedding_model", llm.model)
    cache = json.loads(cache_path.read_text(encoding="utf-8")) if cache_path.exists() else {}
    keys = [hashlib.sha256(f"{model}\n{c}".encode()).hexdigest()[:16] for c in chunks]
    missing = [c for c, k in zip(chunks, keys, strict=True) if k not in cache]
    if missing:
        for k, vec in zip(
            [k for c, k in zip(chunks, keys, strict=True) if k not in cache], llm.embed(missing), strict=True
        ):
            cache[k] = vec
        if model != "mock":
            cache_path.write_text(json.dumps({k: cache[k] for k in keys}), encoding="utf-8")
    return np.array([cache[k] for k in keys], dtype=float)


def retrieve(question: str, chunks: list[str], vectors: np.ndarray, llm, top_k: int = TOP_K) -> list[dict]:
    q = np.array(llm.embed([question])[0], dtype=float)
    sims = vectors @ q / (np.linalg.norm(vectors, axis=1) * np.linalg.norm(q) + 1e-12)
    order = np.argsort(-sims)[:top_k]
    return [{"note": chunks[i], "similarity": round(float(sims[i]), 3)} for i in order if sims[i] >= MIN_SIMILARITY]


def run(inputs: dict[str, Path], llm, question: str | None = None, **_) -> dict:
    notes = Path(inputs["notes"])
    chunks = read_chunks(notes)
    if not chunks:
        raise ValueError(f"no notes found in {notes}")
    question = question or "What are the main ideas in these notes?"
    vectors = embed_with_cache(chunks, llm, notes.with_name(f".{notes.stem}.embeddings.json"))
    sources = retrieve(question, chunks, vectors, llm)
    if not sources:
        answer = "Your notes do not seem to cover this question."
    else:
        numbered = "\n".join(f"[{i}] {s['note']}" for i, s in enumerate(sources, 1))
        answer = llm.complete_text(SYSTEM, f"Notes:\n{numbered}\n\nQuestion: {question}", temperature=0.2)
    return {"question": question, "answer": answer, "sources": sources, "notes_indexed": len(chunks)}
