"""Extract plain text from the source files."""
from pathlib import Path

from docx import Document
from docx.table import Table
from pypdf import PdfReader

SUPPORTED = {".pdf", ".docx", ".txt", ".md"}


def _read_docx(path: Path) -> str:
    parts = []
    for block in Document(str(path)).iter_inner_content():
        if isinstance(block, Table):
            for row in block.rows:
                parts.append(" | ".join(cell.text.strip() for cell in row.cells))
        else:
            parts.append(block.text)
    return "\n".join(parts)


def read_file(path: Path) -> str:
    ext = path.suffix.lower()
    if ext == ".pdf":
        return "\n".join(page.extract_text() or "" for page in PdfReader(path).pages)
    if ext == ".docx":
        return _read_docx(path)
    if ext in {".txt", ".md"}:
        return path.read_text(encoding="utf-8-sig")
    raise ValueError(f"Unsupported file type: {ext}")
