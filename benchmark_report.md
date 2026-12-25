# VoiceRAG - Performance Evaluation

## 1. Test Environment

- Environment: Google Colab
- Execution: CPU-only runtime
- LLM provider: Groq
- LLM model: openai/gpt-oss-20b
- Embedding model: sentence-transformers/all-MiniLM-L6-v2
- Vector index: FAISS IndexFlatIP
- Speech recognition: Groq Whisper API

## 2. Internal RAG Latency

| Metric | Result |
|---|---:|
| Samples | 5 |
| Average | 0.229 seconds |
| P95 | 0.263 seconds |
| Minimum | 0.213 seconds |
| Maximum | 0.273 seconds |

## 3. External MCP Pipeline Latency

| Metric | Result |
|---|---:|
| Samples | 5 |
| Average | 0.706 seconds |
| P95 | 0.985 seconds |
| Minimum | 0.531 seconds |
| Maximum | 1.050 seconds |

The external pipeline was approximately 3.1 times slower than internal RAG
in these tests. It includes external search and answer generation.

## 4. Speech-to-Text Comparison

Audio duration: 10.56 seconds. Each model was tested 10 times
using the same recording.

| Model | Average | P95 |
|---|---:|---:|
| whisper-large-v3-turbo | 0.177 s | 0.215 s |
| whisper-large-v3 | 0.204 s | 0.218 s |

Both models produced identical transcripts across these repeated tests.
Turbo was approximately 13% faster on average and was selected as the
default. This is a latency comparison, not a broad speech accuracy evaluation.

## 5. Voice Pipeline

One observed end-to-end run:

| Stage | Latency |
|---|---:|
| STT | 0.644 s |
| RAG + MCP | 1.110 s |
| End-to-end | 1.753 s |

This is a single observation, not an average or P95.
Text-to-speech is not integrated.

## 6. Streaming Experiment

| Metric | Result |
|---|---:|
| Time to first token | 0.195 s |
| Total generation | 0.303 s |

This was a standalone streaming experiment, not integrated into the
voice pipeline. The captured output was truncated, so this is not
evidence of a complete streaming response.

## 7. Cache and Concurrency

### Cached concurrency

| Metric | Result |
|---|---:|
| Concurrent requests | 5 |
| Successful | 5 |
| Failed | 0 |
| Wall time | 0.073 s |
| Average latency | 0.070 s |

All five requests used the same cached query. This measures concurrent
cache-hit handling, not fresh LLM generation capacity.

### Fresh LLM concurrency

| Concurrency | Successful | Failed | Observation |
|---|---:|---:|---|
| 1 | 1 | 0 | Wall time: 0.440 s |
| 5 | 4 | 1 | Wall time: 0.751 s |
| 10 | Not completed | Rate limited | Provider RPM quota reached |
| 20 | Not tested | Not tested | Not tested |

The concurrency-10 test encountered the Groq provider's request-per-minute
limit. This is a provider quota constraint and does not establish the
application's maximum concurrency.

## 8. Optimization Implemented

An in-memory response cache with a 60-second TTL was implemented for
external-search responses.

Repeated queries can skip both external search and LLM generation while
the cached response remains valid.

Production considerations:
- Use Redis or another shared cache across API workers.
- Include tenant and permission context in cache keys.
- Invalidate cached responses when source documents change.
- Set explicit memory limits and eviction policies.

## 9. Limitations

- Small benchmark sample sizes.
- STT comparison uses one repeated recording.
- No statistically reliable production P95 estimates.
- No integrated TTS.
- Streaming is not integrated into the complete voice workflow.
- No deployed FastAPI service.
- MCP uses in-memory transport in this prototype.
- Fresh LLM concurrency is constrained by provider quotas.
- No 10, 100, or 1,000-user capacity claim is made.
- The cache is in-memory and not distributed.
- The similarity threshold is provisional and needs a larger labelled evaluation set.

## 10. Conclusion

The prototype demonstrates document-grounded RAG, similarity-based
abstention, approved-domain MCP search, voice input through STT,
basic prompt-injection screening, and response caching.

The measurements indicate that internal retrieval is faster than the
external search pipeline in the tested environment. The main outstanding
engineering work is production deployment, integrated streaming and TTS,
distributed caching, and controlled load testing.
