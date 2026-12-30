import chromadb
import pytest
from llama_index.core.embeddings import MockEmbedding

from rag.config import COLLECTION
from rag.index import build_index, open_index


class KeywordEmbedding(MockEmbedding):
    """Offline stand-in for OpenAI: one dimension per known word."""

    def _vector(self, text):
        return [float(word in text) + 0.01 for word in ("אברך", "קבלה", "טלפון")]

    def _get_text_embedding(self, text):
        return self._vector(text)

    def _get_query_embedding(self, query):
        return self._vector(query)


def chunk(id_, text):
    return {"id": id_, "text": text, "metadata": {"source": id_, "section": text}}


@pytest.fixture
def embedder():
    return KeywordEmbedding(embed_dim=3)


def test_finds_matching_chunk_with_metadata(tmp_path, embedder):
    chunks = [chunk("a", "החזקת אברך"), chunk("b", "קבלה במייל")]
    assert build_index(chunks, embedder, tmp_path) == 2
    retriever = open_index(embedder, tmp_path).as_retriever(similarity_top_k=1)
    [result] = retriever.retrieve("כמה עולה אברך?")
    assert result.text == "החזקת אברך"
    assert result.metadata["source"] == "a"


def test_rebuild_removes_old_chunks(tmp_path, embedder):
    build_index([chunk("a", "אברך"), chunk("b", "קבלה")], embedder, tmp_path)
    assert build_index([chunk("c", "טלפון")], embedder, tmp_path) == 1
    collection = chromadb.PersistentClient(path=str(tmp_path)).get_collection(COLLECTION)
    assert collection.get()["ids"] == ["c"]
