"""Document loaders for the RAG reference set.

Supports two formats:
- Markdown / plain-text files (the canonical storage format for AWS
  whitepaper excerpts; cheap to diff and review)
- PDF (whitepapers that we cannot reformat)

All loaders produce a list of ``Document`` objects with stable
``source`` metadata so we can present citations back to the user.
"""
from __future__ import annotations

import logging
import re
from dataclasses import dataclass, field
from pathlib import Path

logger = logging.getLogger(__name__)


@dataclass
class Document:
    page_content: str
    metadata: dict[str, str] = field(default_factory=dict)


def _clean(text: str) -> str:
    """Normalise whitespace + strip non-printables from extracted text."""
    text = text.replace("\x00", " ")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def load_markdown(path: Path) -> Document:
    raw = path.read_text(encoding="utf-8")
    return Document(
        page_content=_clean(raw),
        metadata={"source": path.stem, "format": "markdown"},
    )


def load_pdf(path: Path) -> Document:
    from pypdf import PdfReader  # heavy import, localise

    reader = PdfReader(str(path))
    pages: list[str] = []
    for i, page in enumerate(reader.pages):
        text = page.extract_text() or ""
        if text:
            pages.append(f"[page {i + 1}]\n{text}")
    return Document(
        page_content=_clean("\n\n".join(pages)),
        metadata={"source": path.stem, "format": "pdf"},
    )


def discover(root: Path) -> list[Document]:
    """Load every supported document under ``root`` recursively."""
    if not root.exists():
        logger.warning("reference root %s does not exist; nothing to load", root)
        return []
    docs: list[Document] = []
    for path in sorted(root.rglob("*")):
        if path.is_dir():
            continue
        suffix = path.suffix.lower()
        try:
            if suffix in {".md", ".markdown", ".txt"}:
                docs.append(load_markdown(path))
            elif suffix == ".pdf":
                docs.append(load_pdf(path))
        except Exception as exc:  # pragma: no cover - defensive
            logger.exception("failed to load %s: %s", path, exc)
    logger.info("loaded %d reference documents from %s", len(docs), root)
    return docs
