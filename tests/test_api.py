import asyncio
from types import SimpleNamespace

from app.main import _answer_query
from app.schemas import QueryRequest


class FakeCache:
    def __init__(self):
        self.items = {}

    def get(self, key):
        value = self.items.get(key)
        return dict(value) if value else None

    def set(self, key, value):
        self.items[key] = dict(value)


class FakeRAG:
    def __init__(self, abstained=False):
        self.abstained = abstained
        self.calls = 0

    def answer(self, query):
        self.calls += 1
        return {
            "answer": "The waiting period is 36 months.",
            "sources": ["health_policy.txt"],
            "retrieval_score": 0.82,
            "abstained": self.abstained,
        }


class FakeSearch:
    def search(self, query):
        return [{"title": "Docs", "url": "https://docs.aws.amazon.com/x", "content": "Evidence"}]

    def answer(self, query, sources):
        return {
            "answer": "External answer.",
            "sources": [{"title": "Docs", "url": "https://docs.aws.amazon.com/x"}],
        }


def fake_request(rag=None, search=None):
    state = SimpleNamespace(
        cache=FakeCache(),
        rag=rag or FakeRAG(),
        search=search or FakeSearch(),
    )
    return SimpleNamespace(app=SimpleNamespace(state=state))


def test_query_request_strips_whitespace():
    assert QueryRequest(query="  hello  ").query == "hello"


def test_query_request_rejects_blank_query():
    try:
        QueryRequest(query="   ")
    except ValueError:
        return
    raise AssertionError("Blank query should be rejected")


def test_internal_rag_answer_and_cache():
    request = fake_request()
    first = asyncio.run(_answer_query(request, "waiting period"))
    second = asyncio.run(_answer_query(request, "waiting period"))
    assert first["source_type"] == "Internal Knowledge Base"
    assert first["cache_hit"] is False
    assert second["cache_hit"] is True
    assert request.app.state.rag.calls == 1


def test_abstention_uses_external_search():
    request = fake_request(rag=FakeRAG(abstained=True))
    result = asyncio.run(_answer_query(request, "question outside knowledge base"))
    assert result["external_search_used"] is True
    assert result["sources"][0]["url"].startswith("https://")
