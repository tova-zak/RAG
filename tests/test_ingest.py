import pytest
from docx import Document

from rag.chunker import split_text
from rag.loader import read_file


def test_short_text_is_one_chunk():
    assert split_text("שלום עולם", 100, 10) == ["שלום עולם"]


def test_empty_text_has_no_chunks():
    assert split_text("  \n ", 100, 10) == []


def test_chunks_keep_all_words_whole_and_within_size():
    words = [f"מילה{i}" for i in range(500)]
    chunks = split_text(" ".join(words), 200, 40)
    assert all(len(c) <= 200 for c in chunks)
    found = [w for c in chunks for w in c.split()]
    assert set(found) == set(words)
    assert len(found) > len(words)  # overlap exists


def test_invalid_overlap():
    with pytest.raises(ValueError):
        split_text("abc", 100, 60)


def test_docx_includes_tables(tmp_path):
    doc = Document()
    doc.add_paragraph("פסקה")
    table = doc.add_table(rows=1, cols=2)
    table.cell(0, 0).text = "שם"
    table.cell(0, 1).text = "ערך"
    path = tmp_path / "a.docx"
    doc.save(str(path))
    assert read_file(path) == "פסקה\nשם | ערך"
