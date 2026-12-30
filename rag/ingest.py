"""Stage 1: data/docs/ -> text -> chunks -> output/chunks.json

Run with: python -m rag.ingest
"""
import json
import sys

from rag.chunker import split_document
from rag.config import CHUNKS_FILE, DATA_DIR, INTERNAL_SECTIONS, PREVIEW_FILE
from rag.loader import SUPPORTED, read_file


def _preview(chunk: dict) -> str:
    fields = "\n".join(f"- {key}: {value}" for key, value in chunk["metadata"].items())
    return f"**{chunk['id']}**\n\n{fields}\n\n{chunk['text']}\n"


def main() -> None:
    # Hebrew file names must not crash a Windows console.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")

    chunks = []
    for path in sorted(DATA_DIR.rglob("*")):
        if not path.is_file():
            continue
        source = path.relative_to(DATA_DIR).as_posix()
        if path.suffix.lower() not in SUPPORTED:
            print(f"SKIPPED  {source} (unsupported type)")
            continue
        try:
            parts = split_document(source, read_file(path), INTERNAL_SECTIONS)
        except Exception as error:  # one bad file must not stop the rest
            print(f"FAILED   {source}: {error}")
            continue
        chunks.extend(parts)
        print(f"OK       {source}: {len(parts)} chunks")

    # A renamed heading must not silently turn an internal section public.
    found = {(c["metadata"]["source"], c["metadata"]["section"]) for c in chunks}
    missing = INTERNAL_SECTIONS - found
    if missing:
        sys.exit(f"Nothing saved. Internal sections not found: {sorted(missing)}")

    CHUNKS_FILE.parent.mkdir(exist_ok=True)
    CHUNKS_FILE.write_text(
        json.dumps(chunks, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    PREVIEW_FILE.write_text("\n---\n\n".join(map(_preview, chunks)), encoding="utf-8")
    print(f"Saved {len(chunks)} chunks to {CHUNKS_FILE}")


if __name__ == "__main__":
    main()
