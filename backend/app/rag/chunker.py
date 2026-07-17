"""Chunk documents into ~800-token windows with overlap, preserving
section headings. Section-aware chunking is important for citation
quality: when the retriever pulls a chunk the user can scroll to the
heading rather than seeing an arbitrary slice.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Iterable

from app.rag.loaders import Document


@dataclass
class Chunk:
    text: str
    source: str
    section: str | None = None
    chunk_index: int = 0
    metadata: dict[str, str] = field(default_factory=dict)


_HEADING_RE = __import__("re").compile(r"^(#{1,6})\s+(.+?)\s*$", __import__("re").MULTILINE)


def _split_into_sections(doc: Document) -> list[tuple[str, str]]:
    """Yield (heading, body) pairs for a markdown document.

    For PDFs / plain text there is no reliable heading marker — fall
    back to a single pseudo-section ``"<source>"``.
    """
    if doc.metadata.get("format") == "markdown":
        matches = list(_HEADING_RE.finditer(doc.page_content))
        if not matches:
            return [(doc.metadata.get("source", "document"), doc.page_content)]
        sections: list[tuple[str, str]] = []
        for i, m in enumerate(matches):
            heading = m.group(2).strip()
            start = m.end()
            end = matches[i + 1].start() if i + 1 < len(matches) else len(doc.page_content)
            body = doc.page_content[start:end].strip()
            if body:
                sections.append((heading, body))
        return sections
    return [(doc.metadata.get("source", "document"), doc.page_content)]


def chunk_documents(
    docs: Iterable[Document],
    *,
    chunk_size: int = 800,
    chunk_overlap: int = 120,
) -> list[Chunk]:
    from langchain_text_splitters import RecursiveCharacterTextSplitter  # deferred

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    out: list[Chunk] = []
    for doc in docs:
        for heading, body in _split_into_sections(doc):
            sub_chunks = splitter.split_text(body)
            for i, text in enumerate(sub_chunks):
                out.append(
                    Chunk(
                        text=text,
                        source=doc.metadata.get("source", "unknown"),
                        section=heading,
                        chunk_index=i,
                        metadata=doc.metadata,
                    )
                )
    return out
