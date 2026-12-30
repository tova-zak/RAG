import pytest

from rag.chunker import split_document

TEXT = """---
title: קבלות
topic: tax
collected_at: 2026-12-27
sources:
  - https://example.com
---

# קבלות

לתורמים מישראל בלבד.

## קבלה במייל
נשלחת אוטומטית.

## נוהל פנימי
| א | ב |
|---|---|
| 1 | 2 |
"""


def test_one_chunk_per_section_with_context():
    chunks = split_document("a.md", TEXT, set())
    assert [c["id"] for c in chunks] == ["a.md#0", "a.md#1"]
    assert chunks[0]["text"] == (
        "# קבלות\n\nלתורמים מישראל בלבד.\n\n## קבלה במייל\n\nנשלחת אוטומטית."
    )
    assert chunks[1]["text"].endswith("| א | ב |\n|---|---|\n| 1 | 2 |")
    assert "לתורמים מישראל בלבד." in chunks[1]["text"]


def test_metadata_and_internal_sections():
    chunks = split_document("a.md", TEXT, {("a.md", "נוהל פנימי")})
    assert chunks[0]["metadata"] == {
        "source": "a.md",
        "section": "קבלה במייל",
        "topic": "tax",
        "collected_at": "2026-12-27",
        "audience": "public",
    }
    assert chunks[1]["metadata"]["audience"] == "internal"


def test_document_without_sections_is_reported():
    with pytest.raises(ValueError):
        split_document("a.md", "טקסט בלי כותרות", set())
