# Low-Latency Voice-Enabled RAG Assistant with MCP Tools

A prototype combining document-grounded RAG, voice input, and approved-domain external search through MCP.

## Features
- Typed question answering over local knowledge documents.
- Section-aware chunking and Sentence Transformer embeddings.
- FAISS similarity retrieval.
- Similarity-threshold-based abstention.
- Groq LLM integration.
- Browser microphone recording and Whisper STT.
- MCP search using Tavily.
- Approved-domain URL validation.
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

## Architecture
User -> Typed/Voice Input -> STT -> RAG Orchestrator
-> FAISS Retrieval -> Similarity Threshold
-> Internal Context OR MCP/Tavily Search
-> LLM Generation -> Answer and Sources

The current MCP integration uses in-memory transport. This is a logical architecture, not a deployed production service.

## Project Structure
```text
.
├── knowledge_base/
│   ├── health_policy.txt
│   ├── claim_process.txt
│   └── policy_exclusions.txt
├── evaluation/
│   └── benchmark_report.md
├── VoiceRAG_Cleaned.ipynb\n├── VoiceRAG_AI_Engineer_Assignment.ipynb
├── requirements.txt
├── .gitignore
└── README.md
```

## Sample Knowledge Base

The three included insurance text files are illustrative test data created for this prototype. They are not real policy documents and must not be used to make actual insurance or medical decisions.

## Setup
Install dependencies:
```bash
pip install sentence-transformers faiss-cpu groq tavily-python mcp
```

Configure GROQ_API_KEY and TAVILY_API_KEY securely. Never commit API keys.

## Running
1. Open `VoiceRAG_Cleaned.ipynb` in Google Colab (recommended consolidated notebook). The original `VoiceRAG_AI_Engineer_Assignment.ipynb` is retained as the development notebook.
2. Configure API keys using Colab Secrets.
3. Run notebook cells in order.
4. Load documents and build the FAISS index.
5. Test RAG, abstention, MCP search, and voice input.

## Security
- API keys stored in Colab Secrets.
- Empty and oversized search queries rejected.
- HTTPS domain allowlist for external results.
- Retrieved content treated as untrusted data.
- Basic regex-based prompt-injection screening.

These are prototype safeguards, not a complete production security system.

## Performance
See evaluation/benchmark_report.md for measurements and limitations.

| Measurement | Result |
|---|---:|
| Internal RAG average | 0.229 s |
| MCP pipeline average | 0.706 s |
| Whisper Turbo average | 0.177 s |
| Voice end-to-end observation | 1.753 s |
| Cached concurrency | 5/5 successful |

These are small-sample measurements, not production SLAs.

## Scalability Plan
- 10 users: small stateless API deployment and basic quotas.
- 100 users: multiple API workers, Redis, dedicated vector database.
- 1,000 users: autoscaling, queues, distributed vector database, circuit breakers and load shedding.

These are proposed designs. Capacity at these user counts has not been tested.

## Notebook organization\n\n`VoiceRAG_Cleaned.ipynb` consolidates the final implementation into a sequential notebook and removes exploratory duplicate definitions. The original notebook is retained for traceability. Run the cleaned notebook from top to bottom in a fresh Colab runtime before relying on it.\n\n## Known Limitations
- No standalone FastAPI deployment.
- No integrated text-to-speech.
- Streaming not integrated into the full voice workflow.
- MCP not deployed over a production transport.
- Cache is in-memory, not distributed.
- Fresh LLM concurrency is constrained by provider quotas.
- Sample documents and retrieval evaluation are small.

## Future Improvements
- Build FastAPI streaming endpoints.
- Integrate TTS and measure first-audio latency.
- Deploy MCP over a suitable network transport.
- Add Redis, authentication, and application-level rate limiting.
- Expand retrieval evaluation and conduct controlled load tests.

## Evaluation Philosophy
Implemented features, measured behavior, and proposed production architecture are reported separately.
