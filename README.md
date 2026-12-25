# Low-Latency Voice-Enabled RAG Assistant with MCP Tools

A prototype and evolving Python application combining document-grounded RAG, voice input, and approved-domain external search.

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

## Run the API locally

Requirements: Python 3.11+ and a working internet connection for model/provider calls.

```bash
python -m venv .venv
# Windows:
.venv\\Scripts\\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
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

## Deploy online (Streamlit Community Cloud + Render)

The Streamlit page and FastAPI API are separate services. For an online demo, deploy the API first, then point Streamlit at its public URL.

1. In Render, create a **New Web Service** and connect this repository. Render detects `render.yaml`; use the Docker runtime and the `voice-rag-api` service. The included configuration requests a 2 GB Standard instance because PyTorch, Sentence Transformers and FAISS can exceed a small free instance's memory.
2. In the Render service environment settings, add `GROQ_API_KEY` and `TAVILY_API_KEY` with your own provider keys. Do not put real keys in GitHub or `render.yaml`.
3. Deploy. Wait for the service to become live, then verify `https://YOUR-RENDER-SERVICE.onrender.com/health` returns `{"status":"ok"}`.
4. In Streamlit Community Cloud, open **App settings → Secrets** and add:
   ```toml
   API_BASE_URL = "https://YOUR-RENDER-SERVICE.onrender.com"
   ```
5. Save/reboot the Streamlit app. The sidebar should show the Render URL; click **Check backend health** before testing a question.

The Render service is configured for Singapore and uses `/health` as its health check. First startup can take several minutes while the embedding model downloads and loads. The API will not answer questions until both provider keys are configured.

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
- `MAX_AUDIO_BYTES`\n- `STT_MODEL`\n- `MAX_AUDIO_BYTES`

## Prototype limitations

- FastAPI `/voice` accepts bounded audio uploads and transcribes them with Groq Whisper before running the same RAG pipeline. A browser microphone UI is not included yet.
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
