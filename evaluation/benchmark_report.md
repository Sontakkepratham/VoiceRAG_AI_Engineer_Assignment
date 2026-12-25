# VoiceRAG — Performance Evaluation

## 1. Status and evidence policy

This report separates **historical preliminary measurements** from the new reproducible benchmark harness added in `VoiceRAG_Cleaned.ipynb`.

The historical measurements below were recorded during earlier notebook experiments. They have not been independently rerun as part of the repository update. Do not describe them as fresh Phase 2 results.

The Phase 2 harness records raw samples, successful sample count, errors, average, median, P95, minimum and maximum. It writes `evaluation/benchmark_results_latest.json` when executed. That generated file should be committed only after the notebook has been run successfully in Colab and the results have been reviewed.

## 2. Test environment (historical run)

- Environment: Google Colab
- Execution: CPU-only runtime
- LLM provider: Groq
- LLM model: `openai/gpt-oss-20b`
- Embedding model: `sentence-transformers/all-MiniLM-L6-v2`
- Vector index: FAISS `IndexFlatIP`
- Speech recognition: Groq Whisper API
- MCP transport: in-memory client/server transport
- TTS: not implemented

Exact runtime versions and benchmark timestamp were not preserved with the historical results.

## 3. Historical preliminary latency measurements

These values are retained for traceability only. Sample sizes are small and must not be presented as production SLAs.

| Scenario | Samples | Average | P95 | Min | Max |
|---|---:|---:|---:|---:|---:|
| Internal RAG pipeline | 5 | 0.229 s | 0.263 s | 0.213 s | 0.273 s |
| External MCP pipeline | 5 | 0.706 s | 0.985 s | 0.531 s | 1.050 s |

The external pipeline was approximately 3.1 times slower than the internal pipeline in these particular preliminary tests. The external scenario includes search and LLM generation.

### Speech-to-text comparison

One 10.56-second recording was repeated 10 times per model.

| Model | Average | P95 |
|---|---:|---:|
| whisper-large-v3-turbo | 0.177 s | 0.215 s |
| whisper-large-v3 | 0.204 s | 0.218 s |

The repeated transcripts were identical in the recorded experiment. This is not a broad accuracy evaluation and does not establish general model superiority.

### Voice pipeline

One observed voice-input-to-text-response run:

| Stage | Latency |
|---|---:|
| STT | 0.644 s |
| RAG + MCP | 1.110 s |
| End-to-end | 1.753 s |

This is a single observation. It ends at a text response. TTS first-audio latency is not available because TTS is not implemented.

### Streaming experiment

A separate standalone experiment previously reported:
- TTFT: 0.195 s
- Total generation: 0.303 s

The earlier experiment was not integrated into the full voice workflow and did not preserve a robust multi-run distribution.

### Cache and concurrency

An earlier same-query cache-hit test reported five successful cache-hit requests and 0.073 seconds wall time. This is not evidence of fresh LLM concurrency capacity.

Fresh LLM concurrency tests encountered provider limits:
- concurrency 1: 1 success
- concurrency 5: 4 successes, 1 failure
- concurrency 10: rate limited by provider RPM quota
- concurrency 20: not tested

These results describe the observed provider quota conditions, not application capacity.

## 4. Phase 2 benchmark methodology added

The cleaned notebook now contains a reproducible harness that measures:

1. **FAISS retrieval only** — embedding plus vector search, excluding LLM generation.
2. **Full internal RAG** — retrieval plus LLM generation.
3. **External MCP fallback** — internal abstention, MCP/Tavily search and external LLM generation.
4. **Cache cold/warm pair** — same external query with the cache cleared, then repeated as a cache hit.
5. **Streaming TTFT and total generation** — first non-empty streamed token and complete stream duration measured separately.

The harness:
- Performs warm-up calls where configured.
- Uses `time.perf_counter()` for elapsed time.
- Retains raw successful samples and captures per-run errors.
- Reports sample count, average, median, P95, minimum and maximum.
- Saves results to `evaluation/benchmark_results_latest.json`.

The harness has been added to the notebook but **has not yet been executed in a fresh Colab runtime**. No new measurements are claimed in this report.

## 5. How to interpret the new results

- Run in a fresh Colab runtime and record the runtime type and date.
- Use at least 20 successful samples for service-latency scenarios where provider quotas allow.
- Do not silently discard provider errors; report both successful samples and errors.
- Keep cold and warm cache measurements separate.
- Do not compare a cached request with an uncached request as if they were equivalent workloads.
- P95 from a small sample is indicative only. It is not a reliable production percentile.
- Record the exact audio duration, language, noise conditions and number of distinct recordings for STT comparisons.
- TTFT is only meaningful when the first streamed token is observed. Do not infer TTFT from a non-streaming response.
- The current voice measurement excludes TTS, so it is not an audible-response end-to-end latency.

## 6. Optimization implemented and interpretation

An in-memory cache with a 60-second TTL is implemented for external-search responses. A cache hit skips the external search and LLM call for that query.

This optimization benefits repeated identical queries, but:
- It does not improve first-request latency.
- It is local to one notebook process.
- It is not shared across workers.
- It requires tenant/permission-aware cache keys in a multi-user product.
- It requires invalidation when underlying documents or permissions change.
- It needs a size bound and eviction policy in production.

## 7. Bottleneck analysis

Based on the historical measurements, external search plus answer generation took longer than internal RAG in the tested cases. The likely additional work includes network search, provider latency and a second LLM generation stage.

The current prototype does not yet isolate every network and model sub-stage with distributed tracing. The new harness separates retrieval-only from full RAG and external fallback, but deeper provider-side timing would require provider request IDs or tracing support.

## 8. Limitations

- Historical benchmarks used small sample sizes.
- STT comparison used one repeated recording.
- No integrated TTS or first-audio measurement.
- Streaming is not integrated into the complete voice workflow.
- No deployed FastAPI service.
- MCP uses in-memory transport in this prototype.
- Fresh LLM concurrency is constrained by provider quotas.
- No 10, 100 or 1,000-user capacity claim is made.
- The cache is in-memory, not distributed.
- Similarity threshold 0.55 is provisional and needs a larger labelled evaluation set.
- Phase 2 harness results are pending execution in Colab.

## 9. Conclusion

The prototype demonstrates document-grounded RAG, similarity-based abstention, approved-domain MCP search, voice input through STT, basic prompt-injection screening and response caching.

Historical measurements suggest that the external search path is slower than the internal RAG path in the tested environment. The Phase 2 harness improves measurement reproducibility, but its outputs must be generated by running the notebook before updated benchmark claims are made.

Remaining engineering work includes TTS, integrated streaming, production deployment, distributed caching, controlled load testing and a larger retrieval/STT evaluation set.
