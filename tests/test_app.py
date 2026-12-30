import pytest
from fastapi.testclient import TestClient

from rag import app as web


@pytest.fixture
def client():
    return TestClient(web.create_app(None, None), base_url="http://localhost")


def test_answer_returns_only_cited_sources(client, monkeypatch):
    chunks = [{"source": "a.md", "section": s, "text": s} for s in ("סכומים", "אחר")]
    monkeypatch.setattr(web, "ask", lambda *_: ("700 [a.md | סכומים]", chunks))
    data = client.post("/api/ask", json={"question": "כמה?"}).json()
    assert data["sources"] == chunks[:1]


def test_personal_details_never_reach_the_model(client, monkeypatch):
    monkeypatch.setattr(web, "ask", lambda *_: pytest.fail("question was sent"))
    assert client.post("/api/ask", json={"question": "ת.ז. 123456782"}).status_code == 422


def test_failure_hides_details(client, monkeypatch):
    def broken(*_):
        raise RuntimeError("secret")
    monkeypatch.setattr(web, "ask", broken)
    response = client.post("/api/ask", json={"question": "כמה?"})
    assert response.status_code == 502 and "secret" not in response.text


def test_page_is_served_and_other_hosts_are_refused(client):
    assert "קרן עולם התורה" in client.get("/").text
    assert client.get("/", headers={"host": "evil.example"}).status_code == 400
