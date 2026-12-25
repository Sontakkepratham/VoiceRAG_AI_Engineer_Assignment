# VoiceRAG: Low-Latency Voice-Enabled Retrieval-Augmented Generation Assistant
## Detailed Technical Project Report

**Project:** Low-Latency Voice-Enabled RAG Assistant with MCP Tools  
**Submission type:** AI Engineer technical assignment  
**Implementation language:** Python 3.11  
**Repository:** https://github.com/Sontakkepratham/VoiceRAG_AI_Engineer_Assignment  
**Hosted API:** https://voicerag-ai-engineer-assignment.onrender.com  
**Report status:** Implementation and deployment report; benchmark evidence is explicitly qualified below.

---

## 1. Executive Summary

This project implements a voice-enabled, document-grounded question-answering assistant for a small sample health-insurance knowledge base. A user can submit a typed question or upload a completed audio recording. Typed questions are processed by a retrieval-augmented generation (RAG) pipeline. Uploaded audio is transcribed using a hosted speech-to-text model and the resulting transcript is sent through the same question-answering pipeline.

The system first attempts to answer from local reference documents. If local retrieval does not find sufficiently relevant material, the backend can use an external search provider configured to search only an approved documentation-domain allowlist. Retrieved text is treated as untrusted reference data, and the answer-generation prompt instructs the model not to follow instructions embedded in source material or invent unsupported facts.

The solution has two related execution forms:

1. **Colab research prototype:** The cleaned notebook implements semantic embeddings using Sentence Transformers, vector similarity search using FAISS, an in-memory MCP client/server integration for approved-domain search, audio input experiments, caching and evaluation harnesses.
2. **Hosted application:** The modular FastAPI and Streamlit implementation runs as a web application. The deployed backend uses a lightweight, standard-library TF-IDF-style lexical retrieval implementation rather than loading PyTorch, Sentence Transformers and FAISS. This was a deliberate resource adaptation after the original backend exceeded the 512 MiB memory limit on Render's free instance.

The hosted API has been deployed successfully and the repository's GitHub Actions checks passed on the latest report-preparation baseline. Deployment success and CI success are verified. A live end-to-end POST query and live audio transcription have not yet been independently verified; therefore this report does not claim those provider-dependent flows are fully validated in production.

The project demonstrates the main engineering concepts: document ingestion and chunking, retrieval, grounded generation, abstention, voice transcription, constrained external search, security checks, caching, API design, containerization, CI and deployment troubleshooting. It is a prototype rather than a production-ready multi-tenant service.

## 2. Problem Statement

General-purpose language models can produce fluent responses that are not necessarily supported by a user's reference documents. In domains such as insurance, this creates a reliability problem: users need answers grounded in the supplied policy material, and the system should acknowledge when the documents do not contain the answer.

The assignment is addressed by building an assistant that:

- Accepts typed questions and uploaded voice recordings.
- Retrieves relevant passages from a small local knowledge base.
- Uses an LLM to produce a concise answer based on retrieved context.
- Abstains from local generation when retrieval relevance is below a configurable threshold.
- Uses a constrained external search fallback when local evidence is insufficient.
- Returns source information and retrieval metadata with the answer.
- Applies basic controls to external URLs, retrieved content and uploaded audio.
- Exposes backend capabilities through an API and a simple user interface.

The sample insurance documents are synthetic demonstration data. They are not a real insurer's policy and must not be used as legal, financial or medical guidance.

## 3. Scope and Requirements

### 3.1 Functional requirements

| Requirement | Implementation |
|---|---|
| Text-based question answering | Streamlit text form calls FastAPI `POST /query`. |
| Document-grounded retrieval | Local text corpus is chunked and indexed for retrieval. |
| Grounded answer generation | Groq chat completion receives the question and retrieved context. |
| Relevance threshold / abstention | Configurable threshold determines whether local RAG answers or abstains. |
| External search fallback | Tavily searches only configured approved domains. |
| Voice input | FastAPI `POST /voice` accepts a completed audio file and transcribes it using Groq Whisper. |
| Source visibility | API response includes source type and source references. |
| Caching | Process-local TTL cache avoids repeated work for identical normalized queries. |
| MCP capability | Standalone FastMCP server exposes an approved-source search tool; notebook also demonstrates in-memory MCP client/server use. |
| API documentation | FastAPI OpenAPI documentation is available at `/docs`. |
| Deployment | Dockerized FastAPI service deployed on Render; Streamlit frontend is hosted separately. |
| Automated checks | GitHub Actions installs dependencies, compiles modules and runs pytest. |

### 3.2 Explicitly out of scope

The current prototype does not implement live microphone streaming, integrated text-to-speech, production identity and access management, tenant isolation, distributed caching, a durable task queue, or production-grade autoscaling. The standalone MCP server is not yet called by the deployed FastAPI request path over MCP transport.

## 4. System Architecture

### 4.1 High-level architecture

```text
                  User
                   |
          +--------+--------+
          |                 |
       Typed text       Audio upload
          |                 |
          |              FastAPI /voice
          |                 |
          |            Groq Whisper STT
          |                 |
          +--------+--------+
                   |
              User query text
                   |
             FastAPI /query
                   |
            Query validation
                   |
              TTL cache
                   |
          Local RAG retrieval
                   |
        +----------+-----------+
        |                      |
  Relevant evidence       Insufficient evidence
        |                      |
  Context construction    Approved-domain search
        |                      |
        |                 URL allowlist check
        |                      |
        |                 Source safety checks
        |                      |
        +----------+-----------+
                   |
             Groq LLM
                   |
       Answer + sources + metadata
                   |
              Streamlit UI
```

The diagram represents the application-level flow. The MCP tool server is deployed as a separate capability and is not in the deployed FastAPI request path at present. The API calls the shared approved-domain search service directly.

### 4.2 Main components

**Streamlit frontend — `streamlit_app.py`**  
Provides two input modes: text questions and completed audio-file uploads. It sends requests to the configured FastAPI base URL, displays the answer, transcript where applicable, source type, cache status and retrieval score. The hosted backend URL is configured as the default, while `API_BASE_URL` can override it for another environment.

**FastAPI backend — `app/main.py`**  
Owns application startup, provider clients, RAG initialization, query orchestration, cache access and API endpoints. The main endpoints are:

- `GET /`: service information and links to health and API documentation.
- `GET /health`: liveness response.
- `POST /query`: validated text question.
- `POST /voice`: bounded audio upload, transcription and query execution.

**RAG service — `app/rag.py`**  
Loads the sample text files, creates section-based chunks, computes lexical TF-IDF-style document vectors and ranks chunks using cosine similarity. It sends selected context to the LLM only when the top retrieval score clears the configured threshold.

**External search — `app/search.py`**  
Uses Tavily with an explicit domain allowlist. It independently validates returned URLs and applies basic prompt-injection pattern screening to retrieved content before using it as reference material for answer generation.

**MCP server — `app/mcp_server.py`**  
Uses FastMCP to expose `search_approved_sources`. It validates query length, searches configured domains, filters URLs and returns a bounded set of results. This server is standalone in the modular application. The cleaned notebook additionally demonstrates an in-memory MCP client/server session.

**Configuration and schemas — `app/config.py`, `app/schemas.py`**  
Pydantic Settings validates environment-based configuration. Pydantic request and response models define query length, response shape and audio-related settings.

**Cache — `app/cache.py`**  
A process-local TTL cache stores responses for repeated normalized queries. It is useful for a single-process demonstration but is not a shared cache for multiple instances.

## 5. Knowledge Base and Data Preparation

The repository contains three synthetic sample documents:

1. `health_policy.txt`: room-rent limit, ICU coverage and pre-existing-disease waiting period.
2. `claim_process.txt`: cashless claims, reimbursement documentation and claim-processing time.
3. `policy_exclusions.txt`: cosmetic-procedure exclusions, self-inflicted injury exclusions and illness-specific waiting periods.

The ingestion logic reads text files and splits each document into sections separated by blank lines. The first section is treated as the document title. Each following section becomes a retrievable chunk, with the title prepended to preserve document context.

This is a simple strategy suitable for the small, structured sample corpus. It is not a general document-ingestion pipeline: PDFs, tables, scanned documents, complex layouts, multilingual text and incremental document updates are not handled by the deployed service.

## 6. Retrieval and Answer Generation

### 6.1 Notebook semantic retrieval

The cleaned Colab notebook uses:

- `sentence-transformers/all-MiniLM-L6-v2` to encode chunks and queries.
- Normalized embeddings.
- FAISS `IndexFlatIP` for inner-product similarity search.
- Top-k retrieval, with a provisional similarity threshold of 0.55.

With normalized vectors, inner product is equivalent to cosine similarity. This approach can match semantically related wording even when the query and document do not share exact terms.

### 6.2 Hosted lexical retrieval adaptation

The hosted backend originally attempted to load Sentence Transformers and FAISS during startup. Render's free instance has a 512 MiB memory limit, and the original deployment was terminated because it exceeded that limit.

To make the hosted service fit the available free-tier resources, the deployed RAG implementation was changed to a lightweight lexical TF-IDF-style approach using Python's standard library:

1. Tokenize text into lowercase alphanumeric terms.
2. Calculate document frequency and inverse-document-frequency weights.
3. Build sparse term-frequency/inverse-document-frequency vectors.
4. Normalize vectors.
5. Calculate cosine similarity between the query vector and each document vector.
6. Return the top-k chunks and their scores.

This reduces memory use substantially and avoids loading PyTorch, Sentence Transformers and FAISS in the API process. The trade-off is important: lexical retrieval is less capable of recognizing paraphrases and semantic similarity than dense embeddings. The hosted implementation and the notebook implementation must therefore not be described as identical.

### 6.3 Grounded generation

When local retrieval passes the configured threshold, the backend builds a context block containing source filenames and chunk text. The Groq chat completion receives:

- A system instruction to answer only from supplied context.
- An instruction not to invent unsupported facts.
- An instruction to treat retrieved content as untrusted reference data rather than instructions.
- The user question and retrieved context.

The model is configured with low temperature and a bounded response length. The response includes the answer, source filenames, retrieval score and latency metadata internally; the API exposes the answer and source-related fields.

### 6.4 Abstention and fallback

If no useful terms overlap or the best lexical retrieval score is below the configured threshold, the local RAG service abstains. The orchestrator then attempts approved-domain search. This prevents the LLM from being prompted with unrelated local chunks as though they were evidence.

The deployed lexical threshold is currently 0.12. It is a provisional operating parameter chosen for the changed retrieval score distribution, not a calibrated probability or a validated confidence score. It should be tuned using labelled in-scope and out-of-scope questions.

## 7. Voice Processing

The voice flow accepts an uploaded completed recording through `POST /voice`.

1. The endpoint checks the content type.
2. The file is read with a configured maximum-byte limit.
3. The audio is sent to Groq's Whisper transcription endpoint using `whisper-large-v3-turbo`.
4. The transcript is checked for non-empty text.
5. The transcript is sent to the same query orchestration used by typed questions.
6. The response includes both transcript and answer metadata.

The cleaned notebook also contains experiments comparing Whisper model latency. Those historical measurements are described in the evaluation section and are not a current hosted-service benchmark.

**Boundary:** This is file-upload transcription, not continuous streaming speech recognition. The project does not generate spoken audio or implement text-to-speech.

## 8. MCP and External Search

The project includes an approved-source search capability backed by Tavily. The configured allowlist includes:

- `docs.aws.amazon.com`
- `learn.microsoft.com`
- `developer.mozilla.org`

The search request supplies the allowlist to the provider. Returned URLs are then checked locally. A URL is accepted only when it uses HTTPS, has no embedded username or password, and its hostname exactly matches an allowed domain or is a subdomain of one.

The external answer-generation path checks retrieved content for a small set of common prompt-injection patterns. The model prompt separately states that retrieved material is untrusted data and must not override system instructions.

**MCP integration boundary:** The notebook demonstrates an MCP server and in-memory client session. The modular repository exposes a standalone FastMCP server. The deployed FastAPI endpoint currently calls the shared Tavily search service directly; it does not establish an MCP client connection to the standalone server. This is an acknowledged integration gap, not a completed end-to-end MCP transport integration.

## 9. Security and Reliability Considerations

Implemented controls include:

- Provider credentials supplied through environment variables or platform secrets rather than committed source files.
- Query validation and maximum query length.
- Audio content-type checks and maximum upload size.
- HTTPS-only external URL validation and hostname allowlisting.
- Basic screening for selected prompt-injection phrases in external search content.
- Prompts that explicitly treat retrieved content as untrusted reference data.
- Generic API errors rather than returning raw provider exceptions to clients.
- Bounded top-k retrieval and response generation.
- A short-lived cache to reduce repeated provider calls.

These are baseline prototype controls. They do not constitute a complete security review or production security certification.

Outstanding risks include lack of authentication, authorization and tenant isolation; no distributed rate limiting; no per-user quotas; no comprehensive SSRF or content-sanitization test suite; no malware scanning for uploaded files; no durable audit trail; and no distributed cache. Pattern-based prompt-injection screening is incomplete by nature and cannot guarantee detection of all malicious instructions.

## 10. Deployment and Engineering Decisions

### 10.1 Deployment topology

- **Frontend:** Streamlit Community Cloud.
- **Backend:** Render web service using Docker.
- **Backend runtime:** Python 3.11 slim container with Uvicorn.
- **External providers:** Groq for LLM and STT; Tavily for external search.
- **CI:** GitHub Actions for dependency installation, Python compilation and pytest.

Hosted backend URL: https://voicerag-ai-engineer-assignment.onrender.com

### 10.2 Memory-related deployment failure

The first Render deployment built but failed at runtime. Render reported that the instance was OOM-killed at its 512 MiB memory limit. The original dependency stack loaded PyTorch-backed Sentence Transformers and FAISS, which was too heavy for the selected free instance.

The remediation was to:

1. Replace the hosted embedding and FAISS retrieval implementation with lightweight lexical TF-IDF-style retrieval.
2. Remove `sentence-transformers` and `faiss-cpu` from backend runtime requirements.
3. Remove unnecessary operating-system packages from the Docker image.
4. Keep the semantic embedding/FAISS implementation in the Colab research notebook, where a larger execution environment can be selected.

The revised backend subsequently completed startup and Render marked the service live. The latest deployment also includes a root service-information endpoint.

### 10.3 CI and automated checks

GitHub Actions is configured to:

1. Check out the repository.
2. Set up Python 3.11.
3. Install frontend and backend dependencies.
4. Compile the application and test modules.
5. Run pytest.

The latest recorded workflow run completed successfully, including dependency installation, compilation and unit tests. This confirms that the configured CI checks passed for that commit. It does not replace live provider-backed API testing.

## 11. Performance Evaluation and Evidence

### 11.1 Historical notebook measurements

The repository's benchmark report preserves preliminary measurements from earlier Colab experiments. These results are retained for traceability and are not fresh measurements of the deployed Render service.

| Scenario | Samples | Average | P95 | Min | Max |
|---|---:|---:|---:|---:|---:|
| Internal RAG pipeline | 5 | 0.229 s | 0.263 s | 0.213 s | 0.273 s |
| External MCP pipeline | 5 | 0.706 s | 0.985 s | 0.531 s | 1.050 s |

In those small preliminary samples, the external path was approximately 3.1 times slower than the internal path. The external path includes search and LLM generation, so the added network/provider work is a plausible contributor. The sample size is too small to establish a production latency distribution.

### 11.2 Historical speech-to-text comparison

One 10.56-second recording was repeated ten times per model:

| Model | Average | P95 |
|---|---:|---:|
| whisper-large-v3-turbo | 0.177 s | 0.215 s |
| whisper-large-v3 | 0.204 s | 0.218 s |

The repeated transcripts were identical in that experiment. One recording repeated multiple times is not a broad speech-recognition accuracy test and does not establish general model superiority.

### 11.3 Historical voice pipeline observation

One observed audio-to-text-response run recorded:

| Stage | Latency |
|---|---:|
| STT | 0.644 s |
| RAG + MCP | 1.110 s |
| End-to-end | 1.753 s |

This was one observation and ended at a text response. There is no TTS or first-audio latency measurement because spoken output is not implemented.

### 11.4 Benchmark limitations

- Historical sample counts are small.
- Historical results were recorded with the semantic embedding/FAISS notebook implementation, not the current lexical Render implementation.
- The Colab benchmark harness was added for reproducibility, but a fresh complete run has not been verified in this report.
- No fresh Render latency benchmark has been completed.
- No statistically meaningful concurrency or capacity test has been completed.
- Provider rate limits can affect measurements.
- No 10, 100 or 1,000 concurrent-user capacity claim is made.

For a defensible next evaluation, use a labelled question set, separate retrieval-only and full-generation latency, collect at least 20 successful observations per scenario where provider quotas allow, report failures as well as successes, and calculate Recall@k, Precision@k, MRR and grounded-answer correctness. Keep cold-cache and warm-cache requests separate.

## 12. Testing Strategy and Current Verification

The repository contains tests for query validation, internal RAG orchestration, cache hits and external-search fallback. Additional security tests cover URL validation and selected prompt-injection patterns. The GitHub Actions workflow ran the test suite successfully.

The current verification status is:

| Area | Status | Evidence / qualification |
|---|---|---|
| Backend container build | Passed | Render build completed successfully. |
| Backend process startup | Passed | Uvicorn startup completed and Render marked the service live. |
| GitHub CI compilation | Passed | Latest workflow compilation step succeeded. |
| Automated unit tests | Passed | Latest workflow pytest step succeeded. |
| Hosted health endpoint | Not independently exercised in this report | Render startup is verified; a direct external health request is still needed. |
| Hosted text query with live Groq call | Not verified | Requires a real POST request and provider response. |
| Hosted voice upload with live Whisper call | Not verified | Requires a real audio upload and provider response. |
| External Tavily fallback | Not verified end-to-end on hosted service | Unit-level orchestration is covered; live provider execution remains to be demonstrated. |
| MCP protocol call from FastAPI | Not implemented | Standalone MCP server exists; API uses shared search service directly. |
| Production load / concurrency | Not tested | No capacity claim is made. |

A deployment marked live means the application process started; it does not prove that every external provider request, endpoint or user workflow works correctly.

## 13. Known Limitations

1. **Lexical retrieval in hosted deployment:** More memory-efficient, but less robust to semantic paraphrases than dense embeddings.
2. **Small synthetic corpus:** Three text files are sufficient for a demonstration, not representative of a real insurance knowledge system.
3. **Provisional threshold:** The lexical retrieval threshold requires calibration against labelled examples.
4. **MCP transport gap:** The API does not yet call the standalone MCP server over MCP transport.
5. **Voice scope:** Completed audio uploads only; no live microphone streaming and no TTS.
6. **Single-process state:** Cache is local to one process and disappears on restart.
7. **Security scope:** No authentication, tenant authorization or distributed rate limiting.
8. **Operational scope:** No distributed tracing, dashboards, alerting, durable queues or formal SLOs.
9. **Evaluation scope:** Historical latency measurements are small-sample notebook observations, not hosted production benchmarks.
10. **Deployment scope:** Render free-tier instances can sleep while idle and have resource constraints.

## 14. Future Work and Prioritization

### Priority 1 — Validate the deployed user journey
- Call `GET /health` and confirm the exact response.
- Submit representative in-scope and out-of-scope text queries to `POST /query`.
- Upload a short supported audio recording to `POST /voice`.
- Confirm Groq and Tavily credentials, response schemas and source references.
- Capture timestamped request/response evidence and redact secrets.

### Priority 2 — Improve retrieval quality
- Build a labelled evaluation set with in-scope, paraphrased and out-of-scope questions.
- Compare lexical retrieval with dense embeddings in an environment with sufficient memory.
- Calibrate the threshold using precision/recall and abstention trade-offs.
- Consider a compact embedding service or remote vector store if semantic retrieval is required in the hosted tier.

### Priority 3 — Complete MCP integration
- Connect FastAPI to the standalone MCP server using an explicit supported transport.
- Validate tool schemas, timeouts, error handling and authentication.
- Add integration tests proving the API invokes the MCP tool rather than directly calling the shared search function.

### Priority 4 — Improve voice interaction
- Add browser microphone capture and streaming STT if required.
- Add TTS only if spoken responses are part of the product requirement.
- Measure audio upload, transcription, retrieval, generation and first-audio latency separately.

### Priority 5 — Production hardening
- Add authentication, tenant-aware authorization and per-user quotas.
- Replace process-local cache with Redis and design safe cache keys and invalidation.
- Add structured logs, request IDs, metrics and traces.
- Add bounded concurrency, circuit breakers and provider retry policies.
- Add document versioning, ingestion validation and access-control metadata.
- Perform load, soak, failover and abuse testing before publishing capacity claims.

## 15. Conclusion

The project delivers a working software architecture for a voice-enabled RAG assistant, including typed and audio-upload input paths, document retrieval, grounded answer generation, abstention, approved-domain search, security checks, caching, API schemas, containerization and automated CI.

The notebook preserves a semantic Sentence Transformers and FAISS prototype, while the hosted backend uses lightweight lexical retrieval to meet the memory constraints of the selected free deployment tier. This trade-off is explicit: the deployed service is smaller and easier to host, but semantic retrieval quality is reduced.

The backend is deployed and the automated repository checks pass. The remaining evidence gap is live end-to-end verification of hosted text, voice and external-search requests. The MCP server is also present but not yet integrated into the FastAPI request path over MCP transport. These gaps are stated rather than hidden so the submission accurately distinguishes implemented features, verified behavior and future engineering work.

---

## Appendix A — Key Repository Paths

| Path | Purpose |
|---|---|
| `VoiceRAG_Cleaned.ipynb` | Consolidated Colab semantic RAG, MCP, voice and benchmark prototype |
| `app/main.py` | FastAPI lifecycle, orchestration and endpoints |
| `app/rag.py` | Hosted lexical retrieval and grounded generation |
| `app/search.py` | Tavily search, URL allowlist and source safety checks |
| `app/mcp_server.py` | Standalone FastMCP search tool |
| `app/cache.py` | In-process TTL cache |
| `app/config.py` | Environment-based configuration |
| `app/schemas.py` | Request and response schemas |
| `streamlit_app.py` | User interface |
| `knowledge_base/` | Synthetic sample insurance documents |
| `tests/` | Unit and security tests |
| `evaluation/benchmark_report.md` | Historical benchmark evidence and evaluation methodology |
| `.github/workflows/tests.yml` | Automated CI checks |

## Appendix B — Configuration and Secrets

The backend expects provider credentials through environment variables:

- `GROQ_API_KEY`
- `TAVILY_API_KEY`

Other configurable values include the LLM model, STT model, retrieval threshold, top-k count, allowed domains, maximum query length, maximum audio size, cache TTL and provider request timeout.

Credentials must be stored in the hosting provider's secret/environment-variable manager. They must never be committed to the repository or included in screenshots, recordings or this report.

## Appendix C — Reproducibility Notes

- Repository branch: `main`.
- Python target: 3.11.
- The CI workflow installs both frontend and backend dependency files, compiles the code and runs pytest.
- Historical benchmark values are labelled as historical.
- Hosted deployment status is not treated as proof of successful provider-backed inference.
- Any future benchmark update should include the runtime, date, model versions, sample count, raw samples, errors and exact code revision.
