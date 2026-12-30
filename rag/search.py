"""Stage 3: show which chunks are retrieved for a question, without an LLM.

Run with: python -m rag.search "question"
"""
import sys

from rag.config import CHROMA_DIR, TOP_K
from rag.index import open_index, openai_embedder
from rag.privacy import has_personal_details


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    question = " ".join(sys.argv[1:]).strip()
    if not question:
        sys.exit('Usage: python -m rag.search "question"')
    if has_personal_details(question):
        sys.exit("The question was not sent: remove ID numbers and email addresses.")

    index = open_index(openai_embedder(), CHROMA_DIR)
    for result in index.as_retriever(similarity_top_k=TOP_K).retrieve(question):
        fields = result.metadata
        print(f"{result.score:.3f}  {fields['source']} | {fields['section']} "
              f"| {fields['audience']}")


if __name__ == "__main__":
    main()
