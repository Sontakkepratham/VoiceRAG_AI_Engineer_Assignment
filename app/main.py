import asyncio
import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, Request, UploadFile
from groq import Groq
from tavily import TavilyClient

from app.cache import TTLCache
from app.config import get_settings
from app.rag import RAGService
from app.schemas import HealthResponse, QueryRequest, QueryResponse, VoiceResponse
from app.search import SearchService

logger = logging.getLogger(__name__)
BASE_DIR = Path(__file__).resolve().parents[1]
KB_DIR = BASE_DIR / "knowledge_base"
ALLOWED_AUDIO_TYPES = {
    "audio/mpeg", "audio/mp3", "audio/wav", "audio/x-wav",
    "audio/webm", "audio/ogg", "audio/flac", "audio/mp4",
    "video/mp4", "application/octet-stream",
}


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    groq = Groq(api_key=settings.groq_api_key)
    tavily = TavilyClient(api_key=settings.tavily_api_key)
    app.state.settings = settings
    app.state.groq = groq
    app.state.rag = await asyncio.to_thread(RAGService, settings, groq, KB_DIR)
    app.state.search = SearchService(settings, tavily, groq)
    app.state.cache = TTLCache(settings.cache_ttl_seconds)
    yield


app = FastAPI(
    title="VoiceRAG API",
    version="0.2.0",
    description="Document-grounded RAG with approved-domain search and audio transcription.",
    lifespan=lifespan,
)


@app.get("/")
async def root():
    return {
        "service": "VoiceRAG API",
        "status": "ok",
        "health": "/health",
        "docs": "/docs",
    }


@app.get("/health", response_model=HealthResponse)
async def health():
    # Liveness only. Provider and model readiness are initialized during lifespan.
    return {"status": "ok"}


async def _answer_query(request: Request, query: str) -> dict:
    cache = request.app.state.cache
    key = query.strip().casefold()
    cached = cache.get(key)
    if cached is not None:
        cached["cache_hit"] = True
        return cached

    rag = await asyncio.to_thread(request.app.state.rag.answer, query)
    if not rag["abstained"]:
        result = {
            "answer": rag["answer"],
            "source_type": "Internal Knowledge Base",
            "sources": [{"title": name, "url": ""} for name in rag["sources"]],
            "retrieval_score": rag["retrieval_score"],
            "external_search_used": False,
            "cache_hit": False,
        }
    else:
        search_service = request.app.state.search
        found = await asyncio.to_thread(search_service.search, query)
        external = await asyncio.to_thread(search_service.answer, query, found)
        result = {
            "answer": external["answer"],
            "source_type": "Approved-domain external search",
            "sources": external["sources"],
            "retrieval_score": rag["retrieval_score"],
            "external_search_used": True,
            "cache_hit": False,
        }

    cache.set(key, result)
    return result


@app.post("/query", response_model=QueryResponse)
async def query(payload: QueryRequest, request: Request):
    try:
        return await _answer_query(request, payload.query)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        logger.exception("Query processing failed")
        raise HTTPException(
            status_code=503,
            detail="The assistant is temporarily unavailable. Please retry.",
        ) from exc


@app.post("/voice", response_model=VoiceResponse)
async def voice_query(request: Request, file: UploadFile = File(...)):
    """Transcribe an uploaded audio clip and run the transcript through the RAG pipeline."""
    settings = request.app.state.settings
    if file.content_type not in ALLOWED_AUDIO_TYPES:
        raise HTTPException(status_code=415, detail="Unsupported audio content type.")

    try:
        audio_bytes = await file.read(settings.max_audio_bytes + 1)
    finally:
        await file.close()

    if not audio_bytes:
        raise HTTPException(status_code=400, detail="The uploaded audio file is empty.")
    if len(audio_bytes) > settings.max_audio_bytes:
        raise HTTPException(status_code=413, detail="Audio file exceeds the configured size limit.")

    filename = Path(file.filename or "recording.wav").name
    try:
        transcription = await asyncio.to_thread(
            request.app.state.groq.audio.transcriptions.create,
            file=(filename, audio_bytes),
            model=settings.stt_model,
            response_format="json",
            timeout=settings.request_timeout_seconds,
        )
        transcript = (getattr(transcription, "text", "") or "").strip()
        if not transcript:
            raise HTTPException(status_code=422, detail="No speech could be transcribed from the audio.")
        result = await _answer_query(request, transcript)
        return {"transcript": transcript, **result}
    except HTTPException:
        raise
    except Exception as exc:
        logger.exception("Voice query processing failed")
        raise HTTPException(
            status_code=503,
            detail="Voice processing is temporarily unavailable. Please retry.",
        ) from exc
