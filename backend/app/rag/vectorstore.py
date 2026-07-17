"""Qdrant vector-store wrapper.

The collection stores one point per chunk. Payload carries the source,
section, and original text so the retriever can return citations
without a second hop to the document store.
"""
from __future__ import annotations

import logging
import uuid
from functools import lru_cache

from app.config import get_settings
from app.rag.bedrock_client import invoke_embed, invoke_embed_batch
from app.rag.chunker import Chunk

logger = logging.getLogger(__name__)

VECTOR_DIM = 1024  # Titan Embed Text v2 native dimension


@lru_cache
def get_qdrant():
    """Return a cached Qdrant client. The qdrant_client import is
    deferred so test environments without Qdrant can still load this
    module."""
    from qdrant_client import QdrantClient  # deferred

    settings = get_settings()
    return QdrantClient(
        url=settings.qdrant_url,
        api_key=settings.qdrant_api_key,
        timeout=30.0,
    )


def ensure_collection() -> None:
    """Create the reference collection if it does not yet exist."""
    settings = get_settings()
    client = get_qdrant()
    existing = {c.name for c in client.get_collections().collections}
    if settings.qdrant_collection in existing:
        return
    client.create_collection(
        collection_name=settings.qdrant_collection,
        vectors_config=VectorParams(size=VECTOR_DIM, distance=Distance.COSINE),
    )
    logger.info("created qdrant collection %s", settings.qdrant_collection)


def index_chunks(chunks: list[Chunk]) -> None:
    """Embed and upsert chunks into Qdrant.

    Uses batched embedding (one Bedrock call per chunk — Titan has no
    native batch) and ``upload_collection`` for speed.
    """
    settings = get_settings()
    ensure_collection()
    if not chunks:
        return

    texts = [c.text for c in chunks]
    logger.info("embedding %d chunks", len(texts))
    embeddings = invoke_embed_batch(texts)

    points = [
        PointStruct(
            id=str(uuid.uuid5(uuid.NAMESPACE_URL, f"{c.source}-{c.chunk_index}")),
            vector=vec,
            payload={
                "text": c.text,
                "source": c.source,
                "section": c.section or "",
                "chunk_index": c.chunk_index,
            },
        )
        for c, vec in zip(chunks, embeddings)
    ]
    client = get_qdrant()
    client.upsert(collection_name=settings.qdrant_collection, points=points)
    logger.info("indexed %d chunks into %s", len(points), settings.qdrant_collection)


def retrieve(query: str, *, top_k: int | None = None) -> list[dict]:
    """Return top-k chunks for a query, ordered by score descending."""
    settings = get_settings()
    ensure_collection()
    k = top_k or settings.rag_top_k
    vec = invoke_embed(query)
    client = get_qdrant()
    response = client.search(
        collection_name=settings.qdrant_collection,
        query_vector=vec,
        limit=k,
        with_payload=True,
    )
    return [
        {
            "score": hit.score,
            "text": hit.payload.get("text", ""),
            "source": hit.payload.get("source", ""),
            "section": hit.payload.get("section", "") or None,
        }
        for hit in response
    ]
