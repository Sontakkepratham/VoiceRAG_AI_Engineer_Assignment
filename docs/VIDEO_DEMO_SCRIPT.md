# Demo video plan and narration

Target length: 4–5 minutes. Record the actual running application; do not use slides as a substitute for product evidence.

## Before recording

1. Start the API and Streamlit locally using the Windows launcher.
2. Wait for the FastAPI process to finish loading the embedding model.
3. In Streamlit, click Check backend health and confirm success.
4. Keep a short WAV or MP3 recording ready. Record a clear spoken question about the sample knowledge base.
5. Close unrelated tabs and hide API keys, terminal environment values and personal notifications.
6. Use 1080p screen recording if available. Keep browser zoom at 100–110%.

## Shot list and narration

### 0:00–0:20 — Introduction
**Show:** Streamlit VoiceRAG Assistant landing page.

**Say:** “This is VoiceRAG, a voice-enabled retrieval-augmented generation assistant. It answers from a small insurance knowledge base and can fall back to search restricted to approved documentation domains when local evidence is insufficient.”

### 0:20–0:55 — Architecture
**Show:** docs/ARCHITECTURE.md architecture section or a simple repository view.

**Say:** “The interface is built with Streamlit. FastAPI exposes query and audio endpoints. Sentence Transformers creates embeddings, FAISS performs similarity search, Groq provides generation and Whisper transcription, and Tavily powers the approved-domain search tool. The MCP server is included as a standalone tool server; the current API fallback calls the shared search service directly rather than invoking it over MCP transport.”

### 0:55–1:45 — Internal RAG
**Show:** Ask a question whose answer is in health_policy.txt or claim_process.txt. Show the answer, source type, retrieval score and source filename.

**Say:** “For an in-scope question, the system embeds the query, retrieves the nearest chunks from FAISS, and sends only the retrieved context to the language model. The response identifies the source document. The similarity threshold is a provisional abstention setting, not a calibrated confidence probability.”

### 1:45–2:25 — Voice input
**Show:** Open Ask by audio, upload the prepared recording, click Transcribe and ask, show transcript and answer.

**Say:** “The audio endpoint accepts a bounded recording, transcribes it using Groq Whisper, and sends the transcript through the same RAG flow. This prototype supports uploaded recordings; live microphone streaming and text-to-speech are not implemented.”

### 2:25–3:05 — External search fallback
**Show:** Ask an out-of-scope technical question that should trigger approved-domain search. Show source URLs.

**Say:** “When local retrieval falls below the configured threshold, the backend can search only the configured documentation domains. URLs are checked against the allowlist and retrieved text is treated as untrusted reference material.”

If external search credentials or connectivity are unavailable, do not fake this scene. State that the fallback path is implemented but this live run could not verify the provider call.

### 3:05–3:40 — Engineering and safety
**Show:** app/search.py, app/cache.py, tests/test_security.py, and docs/SECURITY.md.

**Say:** “The implementation includes HTTPS and host allowlist checks, basic prompt-injection screening, request and audio size limits, generic API errors, and a process-local TTL cache. The current prototype does not include user authentication, tenant isolation, distributed rate limiting or a shared production cache.”

### 3:40–4:20 — Evaluation and limitations
**Show:** evaluation/benchmark_report.md.

**Say:** “The report separates historical small-sample measurements from benchmarks still awaiting a fresh run. We do not claim production concurrency capacity. TTS, integrated streaming, production MCP transport and full load testing remain future work.”

### 4:20–4:40 — Closing
**Show:** Return to the app.

**Say:** “This submission demonstrates the core RAG and voice-input workflow, a constrained external search fallback, and the engineering considerations required to move from prototype to production.”

## Recording integrity checklist

- Record the actual app and actual outputs.
- Do not edit a failed request into a successful one or invent metrics.
- Do not show API keys, .env, account IDs or billing details.
- If a feature fails during recording, either fix and re-record it or explicitly label it as unverified.
- Include the repository URL in the video description or final frame.
