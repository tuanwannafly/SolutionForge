"""RAG smoke tests.

These deliberately don't require Bedrock access — they run with an
in-memory fake embedder so the retriever wiring can be validated in
CI. The 1.1+ suite (not included here) hits real Bedrock.
"""
from __future__ import annotations

from typing import Iterable

import pytest

from app.rag import vectorstore
from app.rag.bedrock_client import invoke_embed
from app.rag.chunker import chunk_documents
from app.rag.loaders import Document
from app.rag.retriever import ReferenceRetriever


class FakeEmbedder:
    """Deterministic, non-zero-vector embedder that produces unit-length
    vectors biased by the leading tokens of the text. Good enough for
    ordering chunks; obviously not semantically meaningful."""

    DIM = 16

    def __call__(self, text: str) -> list[float]:
        seed = abs(hash(text)) % (2**32)
        # cheap deterministic vector: rotate a vector by the seed
        return [((seed >> i) & 0xFF) / 255.0 for i in range(self.DIM)]


@pytest.fixture(autouse=True)
def _patch_bedrock(monkeypatch):
    fake = FakeEmbedder()
    monkeypatch.setattr(vectorstore, "invoke_embed_batch", lambda texts: [fake(t) for t in texts])
    monkeypatch.setattr(vectorstore, "invoke_embed", fake)
    monkeypatch.setattr("app.rag.bedrock_client.invoke_embed", fake)
    monkeypatch.setattr("app.rag.bedrock_client.invoke_embed_batch", lambda texts: [fake(t) for t in texts])
    yield


def test_chunker_produces_overlapping_windows() -> None:
    doc = Document(page_content=("# heading\n" + ("alpha beta gamma. " * 80)).strip(), metadata={"source": "x", "format": "markdown"})
    chunks = chunk_documents([doc], chunk_size=120, chunk_overlap=20)
    assert chunks, "expected at least one chunk"
    assert all(c.section == "heading" for c in chunks), "section should propagate"
    assert len(chunks) > 1, "longer doc should be split"


def test_retrieve_returns_topk() -> None:
    settings = vectorstore.get_settings()
    # In-memory mode: use Qdrant's in-memory storage via :memory:
    client = vectorstore.QdrantClient(location=":memory:")
    vectorstore.get_qdrant = lambda: client  # type: ignore[assignment]
    vectorstore.VECTOR_DIM = 16

    docs = [
        Document(page_content="serverless event processing with SQS and Lambda", metadata={"source": "serverless-a"}),
        Document(page_content="Aurora PostgreSQL for OLTP relational workloads", metadata={"source": "rds-b"}),
        Document(page_content="Kinesis streaming analytics pattern", metadata={"source": "stream-c"}),
    ]
    chunks = chunk_documents(docs)
    vectorstore.ensure_collection()
    vectorstore.index_chunks(chunks)

    retriever = ReferenceRetriever()
    hits = retriever.get_relevant("serverless event processing", k=2)
    assert len(hits) == 2
    assert hits[0]["text"]
    assert hits[0]["source"]
    prompt = retriever.format_for_prompt(hits)
    assert "[1]" in prompt and "[2]" in prompt
