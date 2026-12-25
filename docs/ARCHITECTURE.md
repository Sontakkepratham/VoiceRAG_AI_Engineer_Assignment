# Architecture and Scalability Plan

## 1. Current prototype boundary

The repository currently contains a notebook-based, single-process prototype:

1. User submits typed text or browser-recorded audio.
2. Audio is converted to a supported WAV format and transcribed through a hosted Whisper API.
3. The orchestrator embeds the query and retrieves candidate chunks from a local FAISS index.
4. A similarity threshold determines whether internal knowledge is sufficiently relevant.
5. If internal retrieval is insufficient, the prototype can invoke an MCP tool backed by Tavily, restricted to an approved domain allowlist.
6. An LLM generates an answer using retrieved context and returns source references.

The MCP client/server uses in-memory transport. FAISS, cache and orchestration are process-local. There is no deployed API service, production identity layer, distributed cache, durable job queue or multi-instance vector service in this repository.

## 2. Logical production architecture

```text
Web / Mobile Client
  | HTTPS, access token
  v
API Gateway / WAF
  | authentication, quotas, request limits
  v
Stateless FastAPI Orchestrator ---- Redis (cache, rate limits, short-lived state)
  |              |                  |
  |              +------------------+---- Observability (traces, metrics, logs)
  |
  +--> Voice Service / Worker ---- STT Provider
  |          |
  |          +---- Optional streaming TTS
  |
  +--> Retrieval Service ---- Vector Database
  |          |                    |
  |          +---- Object Storage / Versioned Knowledge Documents
  |
  +--> MCP Client ---- Approved MCP Tool Gateway
                         |
                         +---- Domain-constrained search providers
  |
  +--> LLM Provider Adapter ---- Hosted or self-hosted model endpoint
```

This is a target design, not the current implementation.

## 3. Request lifecycle and latency instrumentation

Every request should carry a generated request ID and record these timestamps:

- `request_received`
- `audio_upload_completed` (voice only)
- `stt_started`, `stt_first_result`, `stt_completed`
- `embedding_started`, `embedding_completed`
- `vector_search_started`, `vector_search_completed`
- `mcp_started`, `mcp_completed` (when fallback is invoked)
- `llm_request_started`, `llm_first_token`, `llm_completed`
- `tts_started`, `tts_first_audio`, `tts_completed` (when TTS is implemented)
- `response_completed`

Measure stage durations and end-to-end latency separately. Capture provider, model, route, cache status, token counts, error class and retry count. Do not log raw audio, secrets or full sensitive prompts by default.

## 4. Scaling hypotheses (not capacity claims)

| Concurrent active users | Proposed deployment shape | Main risks to validate |
|---:|---|---|
| 10 | 1–2 API replicas; shared managed vector service or modest vector instance; bounded worker pool; provider quotas | Cold starts, provider rate limits, audio upload size, blocking I/O |
| 100 | Multiple stateless API replicas; Redis; dedicated vector service; asynchronous voice workers; per-tenant quotas | Queue delay, connection pools, hot tenants, vector throughput, cache stampede |
| 1,000 | Autoscaled API tier; partitioned/replicated vector service; durable queue; isolated voice workers; circuit breakers and load shedding | Provider capacity, queue backlog, cost, tail latency, noisy neighbors, regional failure |

These are starting design hypotheses. They do not establish that the current prototype, or the proposed architecture, can sustain these user counts. Capacity must be tested with a defined workload and service-level objectives.

## 5. Backpressure and failure behavior

- Apply request-size and audio-duration limits before expensive processing.
- Use bounded queues; reject or defer work when queue depth exceeds configured thresholds.
- Set connect, read and overall deadlines for every provider call.
- Use bounded retries with exponential backoff and jitter only for retryable failures.
- Do not retry non-idempotent operations without an idempotency strategy.
- Use circuit breakers for providers with repeated timeouts or rate-limit responses.
- If external search fails, return a transparent internal abstention rather than fabricating a sourced answer.
- If STT fails, offer typed input or a clear retry path.
- If TTS fails, preserve the text response.
- Apply load shedding to optional external search before compromising core request safety.

## 6. Cache design

The prototype has a process-local TTL cache for external responses. A production cache should:
- Use Redis or an equivalent shared cache.
- Include tenant, authorization scope, normalized query, corpus version and model/prompt version in the key.
- Enforce TTL, maximum size and eviction policy.
- Avoid caching sensitive or user-specific answers unless policy explicitly permits it.
- Invalidate on source-document, permission or prompt-version changes.
- Prevent cache stampedes with request coalescing or short-lived locks.
- Expose hit rate, miss rate, eviction count and stale-response metrics.

## 7. Data and retrieval lifecycle

- Store source documents in versioned object storage.
- Record document ID, version, owner/tenant, access scope, ingestion timestamp and checksum.
- Chunk with stable source offsets and metadata.
- Rebuild or incrementally update embeddings when source content changes.
- Filter by authorization scope before returning candidate chunks.
- Evaluate retrieval with a labelled test set: Recall@k, Precision@k, MRR and grounded-answer correctness.
- Calibrate the abstention threshold on held-out examples; do not treat the prototype's 0.55 threshold as validated.

## 8. Deployment sequence

1. Extract notebook logic into tested Python modules.
2. Add FastAPI endpoints for typed query, audio transcription and health/readiness.
3. Add provider adapters, typed request/response schemas and deadlines.
4. Move cache and rate limiting to Redis.
5. Move vector search to a managed or independently operated service if single-process limits are reached.
6. Deploy MCP tool gateway with authenticated transport, strict tool schemas and outbound egress controls.
7. Add structured logs, traces, dashboards and alerting.
8. Run load, soak, failover and abuse tests before publishing capacity claims.
