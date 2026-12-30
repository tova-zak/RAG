"""Measure retrieval and answers on planning/eval-questions.json

Run with: python -m rag.evaluate   (sends questions and chunks to OpenAI)

In the questions file, "sources" lists the sections an answer needs; each entry
is a list of interchangeable sections. "must" and "must_not" are patterns.
Pattern checks are only a first filter: read the answers in output/eval.md.
"""
import json
import re
import sys
from concurrent.futures import ThreadPoolExecutor

from rag.answer import ask, label
from rag.config import CHROMA_DIR, EVAL_FILE, EVAL_REPORT, LLM_MODEL, TOP_K
from rag.index import open_index, openai_embedder


def source_ranks(needed: list[list[str]], retrieved: list[str]) -> list[int | None]:
    """Rank (from 1) of the best section in each needed group, or None."""
    return [
        min((retrieved.index(s) + 1 for s in group if s in retrieved), default=None)
        for group in needed
    ]


def failed_checks(answer: str, must: list[str], must_not: list[str]) -> list[str]:
    missing = [f"missing: {p}" for p in must if not re.search(p, answer)]
    return missing + [f"forbidden: {p}" for p in must_not if re.search(p, answer)]


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    from llama_index.llms.openai import OpenAI

    index = open_index(openai_embedder(), CHROMA_DIR)
    llm = OpenAI(model=LLM_MODEL)

    def run(case: dict) -> dict:
        answer, retrieved = ask(case["question"], index, llm)
        found = [label(fields) for fields in retrieved]
        return {
            "ranks": source_ranks(case["sources"], found),
            "answer": answer,
            "failed": failed_checks(answer, case["must"], case["must_not"]),
        }

    cases = json.loads(EVAL_FILE.read_text(encoding="utf-8"))
    with ThreadPoolExecutor(max_workers=10) as pool:
        results = list(pool.map(run, cases))

    report = []
    for number, (case, result) in enumerate(zip(cases, results), 1):
        status = "FAIL" if result["failed"] else "ok"
        print(f"{number:2} {status:4} ranks={result['ranks']} {case['question']} "
              f"{'; '.join(result['failed'])}")
        report.append(f"## {number}. {case['question']}\n\n{result['answer']}\n\n"
                      f"- {status} {result['failed']}\n- ranks: {result['ranks']}\n")
    EVAL_REPORT.write_text("\n".join(report), encoding="utf-8")

    ranked = [r["ranks"] for r in results if r["ranks"]]
    for k in sorted({3, TOP_K}):
        full = sum(all(r and r <= k for r in ranks) for ranks in ranked)
        print(f"All needed sections in top {k}: {full}/{len(ranked)}")
    firsts = [min((r for r in ranks if r), default=None) for ranks in ranked]
    print(f"MRR: {sum(1 / r for r in firsts if r) / len(ranked):.2f}")
    print(f"Answers passing checks: {sum(not r['failed'] for r in results)}/{len(cases)}")


if __name__ == "__main__":
    main()
