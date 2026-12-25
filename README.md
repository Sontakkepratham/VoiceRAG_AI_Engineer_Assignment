# Low-Latency Voice-Enabled RAG Assistant with MCP Tools

A prototype combining document-grounded RAG, voice input, and approved-domain external search through MCP.

## Features
- Typed question answering over local knowledge documents.
- Section-aware chunking and Sentence Transformer embeddings.
- FAISS similarity retrieval and similarity-threshold abstention.
- Groq LLM integration.
- Browser microphone recording and Whisper speech-to-text.
- MCP search using Tavily with an approved-domain allowlist.
- Basic prompt-injection screening.
- In-memory response caching.

## Technology Stack
| Component | Technology |
|---|---|
| Language | Python |
| Embeddings | all-MiniLM-L6-v2 |
| Vector search | FAISS IndexFlatIP |
| LLM | Groq openai/gpt-oss-20b |
| Speech recognition | Groq Whisper |
| External search | Tavily |
| Tool protocol | MCP |
| Audio processing | MediaRecorder and FFmpeg |

## Architecture (implemented prototype)
User -> Typed / Voice Input -> STT (voice only) -> RAG Orchestrator
-> FAISS Retrieval -> Similarity Threshold
-> Internal Context OR MCP/Tavily Search
-> LLM Generation -> Answer and Sources

The current MCP integration uses in-memory transport. This is a logical notebook architecture, not a deployed production service.

## Project Structure
```text
.
├── knowledge_base/
│   ├── health_policy.txt
│   ├── claim_process.txt
│   └── policy_exclusions.txt
├── evaluation/
│   └── benchmark_report.md
├── docs/
│   ├── ARCHITECTURE.md
│   └── SECURITY.md
├── VoiceRAG_Cleaned.ipynb
├── VoiceRAG_AI_Engineer_Assignment.ipynb
├── requirements.txt
└── .gitignore
```

## Sample Knowledge Base

The three included insurance text files are illustrative test data created for this prototype. They are not real policy documents and must not be used to make actual insurance or medical decisions.

## Setup

```bash
pip install -r requirements.txt
```

Configure `GROQ_API_KEY` and `TAVILY_API_KEY` securely. Never commit API keys.

## Run in Google Colab
1. Open [VoiceRAG_Cleaned.ipynb](https://colab.research.google.com/github/Sontakkepratham/VoiceRAG_AI_Engineer_Assignment/blob/main/VoiceRAG_Cleaned.ipynb).
2. Add required keys through Colab Secrets.
3. Run cells in order from a fresh runtime.
4. Test document ingestion, retrieval, abstention, MCP fallback and microphone input.
5. Run the Phase 2 benchmark section and review the generated JSON before publishing updated measurements.

The original notebook is retained as a development record. The cleaned notebook is the intended submission path; it has not yet been independently validated in a fresh runtime.

## Security (prototype controls)
- API keys are read from Colab Secrets.
- Search query length and empty input are validated.
- External results are restricted to an HTTPS domain allowlist.
- Retrieved web content is treated as untrusted input.
- Basic regex-based prompt-injection screening is present.

These safeguards are not a complete production security system. See [docs/SECURITY.md](docs/SECURITY.md) for threat boundaries, required controls and negative tests.

## Performance

See [evaluation/benchmark_report.md](evaluation/benchmark_report.md). Historical preliminary measurements are explicitly separated from the Phase 2 benchmark harness. The new harness has not yet been run in a fresh Colab runtime, so no fresh Phase 2 performance claims are made.

## Scalability

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for proposed 10/100/1,000-concurrent-user architecture. These are design recommendations, not tested capacity claims.

## Known Limitations
- No standalone FastAPI deployment.
- No integrated text-to-speech.
- Streaming is not integrated into the full voice workflow.
- MCP is not deployed over a production transport.
- Cache is in-memory, not distributed.
- Fresh LLM concurrency is constrained by provider quotas.
- Sample documents and retrieval evaluation are small.
- Similarity threshold is provisional and requires calibration on labelled data.

## Evaluation Philosophy

Implemented features, measured behavior, and proposed production architecture are reported separately. Never represent proposed scaling or security controls as implemented functionality.
