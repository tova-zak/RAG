import pytest
from llama_index.core.embeddings import MockEmbedding
from llama_index.core.llms import MockLLM

from rag.answer import ask
from rag.index import build_index, open_index
from rag.privacy import has_personal_details


@pytest.mark.parametrize("question", [
    "מה עם תרומה של 123456782?", "ת.ז. 12345678-2", "הקבלה של a.b@gmail.com"])
def test_personal_details_are_detected(question):
    assert has_personal_details(question)


@pytest.mark.parametrize("question", [
    "כמה עולה אברך לשנה, 8,400?", "מה זה סעיף 46?", "תרומה ב-27.12.2026"])
def test_normal_questions_pass(question):
    assert not has_personal_details(question)


def test_prompt_contains_context_and_only_cited_sources_return(tmp_path):
    embedder = MockEmbedding(embed_dim=3)
    metadata = {"source": "a.md", "section": "סכומים", "audience": "public"}
    build_index([{"id": "a", "text": "אברך 700", "metadata": metadata}], embedder, tmp_path)
    index = open_index(embedder, tmp_path)
    # MockLLM returns the prompt it received.
    prompt, cited = ask("כמה?", index, MockLLM())
    assert "אברך 700" in prompt and "section: סכומים" in prompt
    assert cited == []
    _, cited = ask("[a.md | סכומים]", index, MockLLM())
    assert cited[0]["source"] == "a.md"
