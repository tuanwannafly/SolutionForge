"""Compose the chunker + vector store into a single retriever.

Used by the Architecture Designer agent.
"""
from __future__ import annotations

from app.rag.vectorstore import retrieve


class ReferenceRetriever:
    """Thin async-friendly wrapper around the Qdrant retriever."""

    def get_relevant(self, query: str, *, k: int = 6) -> list[dict]:
        return retrieve(query, top_k=k)

    def format_for_prompt(self, hits: list[dict]) -> str:
        blocks = []
        for i, h in enumerate(hits, 1):
            section = f" ({h['section']})" if h.get("section") else ""
            blocks.append(
                f"[{i}] {h['source']}{section} -- score {h['score']:.3f}\n{h['text']}"
            )
        return "\n\n---\n\n".join(blocks)
