"""One-shot ingestion script.

Reads every supported document under ``data/reference_docs/``, chunks
it, embeds the chunks with Bedrock Titan, and upserts into the
configured Qdrant collection. Idempotent — running twice just rewrites
the same points.
"""
from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

# allow running both ``python scripts/ingest_reference_docs.py`` and
# ``python -m scripts.ingest_reference_docs`` -- the project root
# needs to be on sys.path either way.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.config import get_settings
from app.rag.chunker import chunk_documents
from app.rag.loaders import discover
from app.rag.vectorstore import ensure_collection, index_chunks

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
logger = logging.getLogger("ingest")


def main() -> None:
    settings = get_settings()
    parser = argparse.ArgumentParser(description="Ingest AWS reference docs.")
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parents[2] / "data" / "reference_docs",
    )
    parser.add_argument("--chunk-size", type=int, default=settings.rag_chunk_size)
    parser.add_argument("--chunk-overlap", type=int, default=settings.rag_chunk_overlap)
    args = parser.parse_args()

    docs = discover(args.root)
    if not docs:
        logger.error("no reference documents found under %s", args.root)
        raise SystemExit(1)

    chunks = chunk_documents(
        docs,
        chunk_size=args.chunk_size,
        chunk_overlap=args.chunk_overlap,
    )
    ensure_collection()
    index_chunks(chunks)
    logger.info("done. indexed %d chunks.", len(chunks))


if __name__ == "__main__":
    main()
