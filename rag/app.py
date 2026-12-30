"""Web interface, on this computer only.

Run with: python -m rag.app   then open http://localhost:8000
"""
import logging
from pathlib import Path

import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from rag.answer import ask, cited_sources
from rag.config import CHROMA_DIR, LLM_MODEL
from rag.index import open_index, openai_embedder
from rag.privacy import has_personal_details

WEB_DIR = Path(__file__).parent / "web"


class Question(BaseModel):
    question: str = Field(min_length=2, max_length=500)


def create_app(index, llm) -> FastAPI:
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
    # Other websites must not be able to reach the local server.
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=["localhost", "127.0.0.1"])
    app.mount("/web", StaticFiles(directory=WEB_DIR), name="web")

    @app.get("/")
    def home() -> FileResponse:
        return FileResponse(WEB_DIR / "index.html")

    @app.post("/api/ask")
    def answer_question(body: Question) -> dict:
        if has_personal_details(body.question):
            raise HTTPException(
                422, "השאלה לא נשלחה: יש להסיר ממנה מספרי זהות וכתובות מייל."
            )
        try:
            answer, retrieved = ask(body.question, index, llm)
        except Exception as error:
            # The question itself is never logged.
            logging.error("Answer failed: %s", type(error).__name__)
            raise HTTPException(502, "לא הצלחנו לקבל תשובה. כדאי לנסות שוב בעוד רגע.")
        return {"answer": answer, "sources": cited_sources(answer, retrieved)}

    return app


def main() -> None:
    from llama_index.llms.openai import OpenAI

    index = open_index(openai_embedder(), CHROMA_DIR)
    print("Open http://localhost:8000   (Ctrl+C to stop)")
    uvicorn.run(
        create_app(index, OpenAI(model=LLM_MODEL)),
        host="127.0.0.1", port=8000, log_level="warning",
    )


if __name__ == "__main__":
    main()
