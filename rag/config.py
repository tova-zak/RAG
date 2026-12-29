from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
CHUNKS_FILE = ROOT / "output" / "chunks.json"

CHUNK_SIZE = 800      # characters
CHUNK_OVERLAP = 150   # characters shared by neighbouring chunks
