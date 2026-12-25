import asyncio
from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI, HTTPException, Request
from groq import Groq
from tavily import TavilyClient
from app.cache import TTLCache
from app.config import get_settings
from app.rag import RAGService
from app.schemas import QueryRequest, QueryResponse, HealthResponse
from app.search import SearchService

BASE_DIR = Path(__file__).resolve().parents[1]
KB_DIR = BASE_DIR / "knowledge_base"

@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    groq = Groq(api_key=settings.groq_api_key)
    tavily = TavilyClient(api_key=settings.tavily_api_key)
    app.state.settings = settings
    app.state.rag = await asyncio.to_thread(RAGService, settings, groq, KB_DIR)
    app.state.search = SearchService(settings, tavily, groq)
    app.state.cache = TTLCache(settings.cache_ttl_seconds)
    yield

app = FastAPI(title="VoiceRAG API", version="0.1.0", lifespan=lifespan)

@app.get("/health", response_model=HealthResponse)
async def health():
    return {"status": "ok"}

@app.post("/query", response_model=QueryResponse)
async def query(payload: QueryRequest, request: Request):
    settings = request.app.state.settings
    cache = request.app.state.cache
    key = payload.query.strip().lower()
    cached = cache.get(key)
    if cached:
        cached["cache_hit"] = True
        return cached
    try:
        rag = await asyncio.to_thread(request.app.state.rag.answer, payload.query)
        if not rag["abstained"]:
            result = {"answer": rag["answer"], "source_type": "Internal Knowledge Base", "sources": [{"title": name, "url": ""} for name in rag["sources"]], "retrieval_score": rag["retrieval_score"], "external_search_used": False, "cache_hit": False}
            return result
        sources = await asyncio.to_thread(request.app.state.search.search, payload.query)
        external = await asyncio.to_thread(request.app.state.search.answer, payload.query, sources)
        result = {"answer": external["answer"], "source_type": "MCP-backed approved-domain search service", "sources": external["sources"], "retrieval_score": rag["retrieval_score"], "external_search_used": True, "cache_hit": False}
        cache.set(key, result)
        return result
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        # Avoid leaking provider exception details or credentials to clients.
        raise HTTPException(status_code=503, detail="The assistant is temporarily unavailable. Please retry.") from exc
