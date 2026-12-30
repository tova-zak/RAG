from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data" / "docs"
CHUNKS_FILE = ROOT / "output" / "chunks.json"
PREVIEW_FILE = ROOT / "output" / "chunks.md"  # the same chunks, for reading

# Sections that must not be read out to donors. Everything else is public.
# See planning/decisions.md, decision 2.
INTERNAL_SECTIONS = {
    ("03-donations.md", "הרשאה ללא הגבלה: הנחיה לעובדי המשרד"),
    ("04-tax-receipts.md", "הטבת מס לתורמים מישראל"),
    ("04-tax-receipts.md", "לאיזו תעודת זהות אפשר לשנות"),
    ("07-registered-associations.md", "עמותה אחרת עם שם דומה"),
    ("10-scholarships-office.md", "מי זכאי למענק"),
}

CHROMA_DIR = ROOT / "chroma_db"
COLLECTION = "keren_docs"
EMBED_MODEL = "text-embedding-3-small"
LLM_MODEL = "gpt-6-luna"
TOP_K = 8
NUM_QUERIES = 4  # the original question + 3 generated ones; 1 = off

EVAL_FILE = ROOT / "planning" / "eval-questions.json"
EVAL_REPORT = ROOT / "output" / "eval.md"
