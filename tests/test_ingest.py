from docx import Document

from rag.loader import read_file


def test_docx_includes_tables(tmp_path):
    doc = Document()
    doc.add_paragraph("פסקה")
    table = doc.add_table(rows=1, cols=2)
    table.cell(0, 0).text = "שם"
    table.cell(0, 1).text = "ערך"
    path = tmp_path / "a.docx"
    doc.save(str(path))
    assert read_file(path) == "פסקה\nשם | ערך"


def test_markdown_keeps_hebrew_and_headings(tmp_path):
    text = "# כותרת\n\n## סעיף\nהחזקת אברך לחודש: 700"
    path = tmp_path / "a.md"
    path.write_text(text, encoding="utf-8")
    assert read_file(path) == text
