"""Stage 1: data/ -> text -> chunks -> output/chunks.json

Run with: python -m rag.ingest
"""
import json
import sys

from rag.chunker import split_text
from rag.config import CHUNK_OVERLAP, CHUNK_SIZE, CHUNKS_FILE, DATA_DIR
from rag.loader import SUPPORTED, read_file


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
            text = read_file(path)
        except Exception as error:  # one bad file must not stop the rest
            print(f"FAILED   {source}: {error}")
            continue
        if not text.strip():
            print(f"EMPTY    {source} (scanned file? needs OCR)")
            continue
        parts = split_text(text, CHUNK_SIZE, CHUNK_OVERLAP)
        chunks.extend(
            {"id": f"{source}#{i}", "source": source, "index": i, "text": part}
            for i, part in enumerate(parts)
        )
        print(f"OK       {source}: {len(text)} characters, {len(parts)} chunks")

    CHUNKS_FILE.parent.mkdir(exist_ok=True)
    CHUNKS_FILE.write_text(
        json.dumps(chunks, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"Saved {len(chunks)} chunks to {CHUNKS_FILE}")


if __name__ == "__main__":
    main()
