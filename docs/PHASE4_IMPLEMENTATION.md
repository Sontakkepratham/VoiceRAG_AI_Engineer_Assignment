# Phase 4 — Python application hardening

## Delivered in this phase

- Modular FastAPI application under `app/`.
- RAG ingestion, embeddings, FAISS retrieval and abstention in `app/rag.py`.
- Approved-domain Tavily search and source-grounded external answer generation in `app/search.py`.
- Standalone MCP tool server in `app/mcp_server.py`.
- Bounded in-process TTL cache in `app/cache.py`.
- Pydantic request/response schemas and validated environment-based settings, including STT and audio-size configuration.
- API query, health, and bounded audio-upload/STT endpoints (`/voice`).
- Basic URL allowlist and prompt-injection unit tests.
- Dockerfile and environment example.

## Important integration boundary

The FastAPI `/query` route currently calls the shared approved-domain search service directly. The separate MCP server exposes the same search capability as an MCP tool, but the FastAPI route does not yet connect to that MCP server over a transport. Do not describe the API route as making an MCP protocol call until that client connection is implemented and tested.

The cache is process-local. The API has no authentication or tenant authorization yet. The `/health` endpoint is a liveness check; it does not verify provider readiness.

## Run locally

1. Create a virtual environment and install `requirements.txt`.
2. Copy `.env.example` to `.env` and insert real credentials locally. Never commit `.env`.
3. Ensure the `knowledge_base/` folder contains the three sample text documents.
4. Start the API:

```bash
uvicorn app.main:app --reload
```

5. Open `http://127.0.0.1:8000/docs`.

Run tests with:

```bash
pytest -q
```

Run the MCP tool server separately:

```bash
python -m app.mcp_server
```

## API

`GET /health`

`POST /query`\n\n`POST /voice` accepts multipart audio in a field named `file`, validates the content type and configured byte limit, transcribes with the configured Groq Whisper model, then submits the transcript to the shared query pipeline.

Request:
```json
{"query": "What is the waiting period for pre-existing diseases?"}
```

Response includes the answer, source type, source references, retrieval score, whether external search was used, and cache-hit status.

## Known gaps / next engineering tasks

- Connect FastAPI to the MCP server through a supported authenticated transport.
- Add browser microphone capture and true streaming STT; the current endpoint accepts completed audio uploads and enforces a byte limit, not a media-duration limit.
- Add streaming response endpoint and integrate TTS if required.
- Add authentication, tenant-level authorization, per-user/IP rate limiting and request quotas.
- Add provider readiness checks, explicit cancellation/deadlines and observability.
- Expand API integration tests with mocked providers and test knowledge documents; current tests cover the shared query orchestration, cache behavior, schema validation and URL filtering.
- Add a lockfile, dependency scanning and CI.
- Replace process-local cache with Redis before multi-worker deployment.
- Run the application in a clean environment and record test results before claiming runtime validation.
