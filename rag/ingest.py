"""Stage 1: data/docs/ -> text -> output/documents.json

Run with: python -m rag.ingest
"""
import json
import sys

from rag.config import DATA_DIR, DOCUMENTS_FILE
from rag.loader import SUPPORTED, read_file


def main() -> None:
    # Hebrew file names must not crash a Windows console.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")

    documents = []
    for path in sorted(DATA_DIR.rglob("*")):
        if not path.is_file():
            continue
        source = path.relative_to(DATA_DIR).as_posix()
        if path.suffix.lower() not in SUPPORTED:
            print(f"SKIPPED  {source} (unsupported type)")
            continue
        try:
            text = read_file(path)
        except Exception as error:  # one bad file must not stop the rest
            print(f"FAILED   {source}: {error}")
            continue
        if not text.strip():
            print(f"EMPTY    {source} (scanned file? needs OCR)")
            continue
        documents.append({"source": source, "text": text})
        print(f"OK       {source}: {len(text)} characters")

    DOCUMENTS_FILE.parent.mkdir(exist_ok=True)
    DOCUMENTS_FILE.write_text(
        json.dumps(documents, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"Saved {len(documents)} documents to {DOCUMENTS_FILE}")


if __name__ == "__main__":
    main()
