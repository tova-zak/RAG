"""Stage 2: output/chunks.json -> embeddings -> local Chroma database

Run with: python -m rag.index   (sends the chunk texts to OpenAI)
"""
import json
import os
import sys
from pathlib import Path

import chromadb
from dotenv import load_dotenv
from llama_index.core import VectorStoreIndex
from llama_index.core.base.embeddings.base import BaseEmbedding
from llama_index.core.schema import TextNode
from llama_index.vector_stores.chroma import ChromaVectorStore

from rag.config import CHROMA_DIR, CHUNKS_FILE, COLLECTION, EMBED_MODEL, ROOT


def openai_embedder() -> BaseEmbedding:
    from llama_index.embeddings.openai import OpenAIEmbedding

    load_dotenv(ROOT / ".env")
    if not os.getenv("OPENAI_API_KEY"):
        sys.exit("OPENAI_API_KEY is missing. Add it to the .env file.")
    return OpenAIEmbedding(model=EMBED_MODEL)


def build_index(chunks: list[dict], embedder: BaseEmbedding, path: Path) -> int:
    # Embed first: if this fails, the existing database is left untouched.
    vectors = embedder.get_text_embedding_batch([c["text"] for c in chunks])
    nodes = [
        TextNode(
            id_=c["id"], text=c["text"], metadata=c["metadata"], embedding=vector
        )
        for c, vector in zip(chunks, vectors, strict=True)
    ]
    client = chromadb.PersistentClient(path=str(path))
    # Rebuild from scratch so deleted or renamed sections do not stay behind.
    if COLLECTION in [c.name for c in client.list_collections()]:
        client.delete_collection(COLLECTION)
    collection = client.create_collection(
        COLLECTION, configuration={"hnsw": {"space": "cosine"}}
    )
    ChromaVectorStore(chroma_collection=collection).add(nodes)
    return collection.count()


def open_index(embedder: BaseEmbedding, path: Path) -> VectorStoreIndex:
    collection = chromadb.PersistentClient(path=str(path)).get_collection(COLLECTION)
    store = ChromaVectorStore(chroma_collection=collection)
    return VectorStoreIndex.from_vector_store(store, embed_model=embedder)


def main() -> None:
    chunks = json.loads(CHUNKS_FILE.read_text(encoding="utf-8"))
    count = build_index(chunks, openai_embedder(), CHROMA_DIR)
    print(f"Saved {count} vectors to {CHROMA_DIR}")


if __name__ == "__main__":
    main()
