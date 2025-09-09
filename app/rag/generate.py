from __future__ import annotations

import json
from typing import List

from gpt4all import GPT4All

from app.rag.retrieve import QueryResult
from app.config import get_settings


SYSTEM_PROMPT = (
    "You are a helpful assistant that answers questions using the Constitution of India. "
    "Always ground your answer in the provided context. "
    "Respond in JSON with keys: answer (string), steps (array of strings), citations (array of {article, page, quote, chunk_id}). "
    "Be concise, precise, and include a short disclaimer: 'This is not legal advice.'"
)



def _build_context(retrieved_chunks: List[QueryResult]) -> str:
    lines = []
    for i, rc in enumerate(retrieved_chunks, start=1):
        art = rc.metadata.get("article")
        page = rc.metadata.get("page")
        prefix = f"[{i}] id={rc.id} article={art} page={page}"
        lines.append(prefix + "\n" + (rc.text or ""))
    return "\n\n".join(lines)



def _build_prompt(query: str, retrieved_chunks: List[QueryResult]) -> str:
    context = _build_context(retrieved_chunks)
    user_prompt = f"Question: {query}\n\nContext (citations below):\n{context}\n\n"
    instruction = (
        "Using only the context above, produce a JSON object with: \n"
        "- answer: 2-4 sentences, include brief disclaimer at end.\n"
        "- steps: 3-6 actionable steps tailored to the question.\n"
        "- citations: 2-4 items, pulling article (if any), page, a short quote (<=160 chars), and chunk_id from the context.\n"
        "If unsure, ask for clarification in the answer."
    )
    return f"{SYSTEM_PROMPT}\n\n{user_prompt}{instruction}"



def generate_answer(query: str, retrieved_chunks: List[QueryResult], models_dir: str) -> dict:
    settings = get_settings()
    prompt = _build_prompt(query, retrieved_chunks)

    model_name = settings.local_model_filename
    model = GPT4All(model_name, model_path=models_dir, allow_download=True, verbose=False)

    with model.chat_session(system_prompt=SYSTEM_PROMPT):
        raw = model.generate(prompt, max_tokens=settings.model_max_tokens, temp=settings.model_temperature)

    # Try to extract JSON
    text = raw.strip()
    # Heuristic: locate first { ... }
    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end != -1 and end > start:
        candidate = text[start : end + 1]
        try:
            data = json.loads(candidate)
            # Basic shape validation
            data.setdefault("answer", "")
            data.setdefault("steps", [])
            data.setdefault("citations", [])
            # Normalize citations
            norm_cits = []
            for c in data.get("citations", []):
                norm_cits.append(
                    {
                        "article": c.get("article"),
                        "page": c.get("page"),
                        "quote": c.get("quote"),
                        "chunk_id": c.get("chunk_id"),
                    }
                )
            data["citations"] = norm_cits
            return data
        except Exception:
            pass

    # Fallback minimal structure if JSON parse fails
    citations = []
    for rc in retrieved_chunks[:3]:
        citations.append(
            {
                "article": rc.metadata.get("article"),
                "page": rc.metadata.get("page"),
                "quote": (rc.text or "")[:160],
                "chunk_id": rc.id,
            }
        )
    return {
        "answer": "Based on the provided context, relevant constitutional provisions are cited below. This is not legal advice.",
        "steps": [
            "Review the cited Articles and match them to your situation.",
            "Document events and communications.",
            "Seek qualified legal counsel for critical matters.",
        ],
        "citations": citations,
    } 