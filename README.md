# Low-Latency Voice-Enabled RAG Assistant with MCP Tools

A prototype and evolving Python application combining document-grounded RAG, voice input, and approved-domain external search.

## Dependency layout
- `requirements.txt` contains only the lightweight Streamlit frontend dependencies. Streamlit Community Cloud installs this file, avoiding unnecessary installation of the ML backend stack.
- `requirements-api.txt` contains FastAPI, Sentence Transformers, FAISS, Groq, Tavily and MCP dependencies for the backend.
- Local development and CI install both files; the Docker image installs backend dependencies only.

## Current components
- Cleaned Google Colab prototype: `VoiceRAG_Cleaned.ipynb`.
- Modular FastAPI application: `app/`.
- Streamlit frontend: `streamlit_app.py`.
- Standalone MCP search tool server: `app/mcp_server.py`.
- Unit tests: `tests/`.
- Architecture, security and implementation notes: `docs/`.

## Technology
Python, FastAPI, Sentence Transformers, FAISS, Groq, Tavily, MCP, Pydantic Settings and pytest.

## Project structure
```text
.
├── app/
│   ├── cache.py
│   ├── config.py
│   ├── main.py
│   ├── mcp_server.py
│   ├── rag.py
│   ├── schemas.py
│   └── search.py
├── docs/
├── evaluation/
├── knowledge_base/
├── tests/
├── Dockerfile
├── .env.example
├── requirements.txt
└── VoiceRAG_Cleaned.ipynb
```

## Quick start on Windows

1. Install Python 3.11 (64-bit).
2. Copy .env.example to .env and add valid GROQ_API_KEY and TAVILY_API_KEY values.
3. Double-click run_demo_windows.bat. It creates a virtual environment, installs dependencies, and opens separate backend and frontend terminals.
4. Open http://localhost:8501 and click Check backend health.

Keep both terminal windows open while using the app. First startup may take several minutes while the embedding model downloads.

## Run the API locally

Requirements: Python 3.11+ and a working internet connection for model/provider calls.

```bash
python -m venv .venv
# Windows:
.venv\\Scripts\\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt -r requirements-api.txt
```

Copy `.env.example` to `.env`, then replace the placeholders with valid credentials. Never commit `.env`.

```bash
uvicorn app.main:app --reload
```

API documentation: http://127.0.0.1:8000/docs

In a second terminal, launch the Streamlit UI:

```bash
streamlit run streamlit_app.py
```

By default, the UI calls the backend at `http://127.0.0.1:8000`. Set `API_BASE_URL` to the deployed backend URL when hosting the UI separately. Deploying Streamlit alone does not deploy the FastAPI backend.

## Demo video

Follow the 4–5 minute demo script in docs/VIDEO_DEMO_SCRIPT.md. Record only features that work in the actual run and state limitations accurately.

## Deploy online (Streamlit Community Cloud + Google Cloud Run)

See [Google Cloud Run deployment](docs/DEPLOY_CLOUD_RUN.md). The intended demo setup is Streamlit Community Cloud for the UI and Cloud Run in Mumbai (`asia-south1`) for FastAPI. Keep provider credentials in Google Secret Manager, not in GitHub. After deploying the API, set `API_BASE_URL` in Streamlit Community Cloud Secrets to the Cloud Run service URL.

For local development, leave `API_BASE_URL` unset; the UI defaults to `http://127.0.0.1:8000`.

### Example request

```bash
curl -X POST http://127.0.0.1:8000/query \\
  -H "Content-Type: application/json" \\
  -d '{"query":"What is the waiting period for pre-existing diseases?"}'
```

## Run tests

```bash
pytest -q
```

The test suite includes unit coverage for query orchestration, cache behavior, schema validation and URL filtering. A successful test run has not yet been recorded in a clean environment.

## Run the MCP tool server separately

```bash
python -m app.mcp_server
```

The FastAPI route currently invokes the shared approved-domain search service directly. The standalone MCP server exposes the same search capability as an MCP tool, but the API has not yet connected to it over MCP transport. This distinction is documented deliberately.

## Configuration

See `.env.example`. Main settings include:
- `GROQ_API_KEY`
- `TAVILY_API_KEY`
- `GROQ_MODEL`
- `SIMILARITY_THRESHOLD`
- `TOP_K`
- `CACHE_TTL_SECONDS`
- `REQUEST_TIMEOUT_SECONDS`
- `STT_MODEL`
- `MAX_AUDIO_BYTES`

## Prototype limitations

- Streamlit supports typed questions and completed audio-file uploads. The audio workflow previews the selected recording, calls FastAPI `/voice`, and displays the transcript and grounded answer. Live microphone streaming is not included.
- No integrated TTS, live microphone streaming, or streaming speech response.
- MCP server is standalone; FastAPI does not yet call it via MCP transport.
- In-memory cache is per process and not suitable for multi-worker sharing.
- No authentication, tenant authorization or distributed rate limiting.
- No production capacity claim.
- Similarity threshold is provisional and needs calibration with labelled evaluation data.
- Runtime execution and tests are pending validation in a clean local/Colab environment.

## Supporting documentation

- [Architecture and scalability](docs/ARCHITECTURE.md)
- [Security review and threat model](docs/SECURITY.md)
- [Phase 4 implementation notes](docs/PHASE4_IMPLEMENTATION.md)
- [Performance evaluation](evaluation/benchmark_report.md)

Implemented behavior, measured performance and proposed production design are reported separately.
