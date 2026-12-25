# VoiceRAG video demonstration — recording script

**Target duration:** 4–5 minutes  
**Format:** one continuous screen recording where practical, with clean cuts only between sections. Show the actual application and actual outputs; do not use slides as a substitute for product evidence.

## Important accuracy note

The hosted FastAPI backend currently uses lightweight lexical TF-IDF-style retrieval implemented with the Python standard library. The Colab notebook contains a separate Sentence Transformers + FAISS semantic-retrieval prototype. Do not describe the hosted backend as using embeddings or FAISS.

The deployed FastAPI application calls the shared approved-domain search service directly. The standalone FastMCP server exists, but FastAPI does not currently invoke it over MCP transport. The audio feature accepts completed audio-file uploads; live microphone streaming and TTS are not implemented.

## Before recording

1. Open the deployed Streamlit application if available. Otherwise, launch the app locally and configure it to use the deployed backend URL:
   `https://voicerag-ai-engineer-assignment.onrender.com`.
2. Confirm the UI is configured with the correct backend URL. Do not show secret values or environment-variable screens.
3. Click **Check backend health**. Record the result only if it actually succeeds. A successful health check is a liveness check, not proof that Groq, Whisper or Tavily provider calls work.
4. Prepare one short WAV or MP3 recording with a clear question that is answerable from the sample knowledge base.
5. Prepare a second, clearly out-of-scope question for the external-search fallback. Only show the fallback as working if a live request actually succeeds and returns approved sources.
6. Close unrelated tabs, notifications and personal information. Hide terminal environment values and all API keys.
7. Record at 1080p if available, browser zoom 100–110%, and keep the cursor movement deliberate.

## Shot list and narration

### 0:00–0:20 — Introduction

**Show:** VoiceRAG Streamlit landing page.

**Say:**  
“This is VoiceRAG, a voice-enabled retrieval-augmented generation assistant. It answers questions using a sample insurance knowledge base. When local evidence is insufficient, the backend can use an external search fallback restricted to approved documentation domains.”

### 0:20–0:55 — System architecture

**Show:** The system architecture diagram from the technical report. Briefly point out Streamlit, FastAPI, the knowledge base, local retrieval, Groq, Whisper, Tavily and the separate FastMCP server.

**Say:**  
“The user interacts through Streamlit. FastAPI handles requests and orchestration. Typed questions go to local retrieval; uploaded audio is first transcribed using Groq Whisper. The hosted backend uses lightweight lexical TF-IDF-style retrieval to stay within the memory constraints of the free hosting instance. Groq generates grounded answers, and Tavily is the configured fallback when local retrieval abstains. The FastMCP server is a separate component and is not yet called by FastAPI over MCP transport.”

### 0:55–1:45 — Text question and local RAG

**Show:** Ask a question whose answer is explicitly present in the current sample files, for example:  
“What is the waiting period for pre-existing diseases?”

Show the actual answer, source filename, source type and retrieval score if the UI exposes them.

**Say:**  
“For this question, the backend searches the local insurance text files and selects the most relevant passage using lexical term weighting and cosine similarity. The language model receives the retrieved context and is instructed to answer from that evidence. The retrieval threshold is provisional; the score is a retrieval score, not a calibrated probability of correctness.”

Do not claim a source or score that the UI does not actually display.

### 1:45–2:25 — Audio-file question

**Show:** Select the prepared audio file, submit it, and show the returned transcript and answer.

**Say:**  
“The voice workflow accepts a completed audio recording. The backend sends it to Groq Whisper for transcription, then routes the transcript through the same question-answering pipeline. This is file-upload transcription, not continuous live microphone streaming. Text-to-speech is not part of this implementation.”

If the live upload fails, do not substitute a fabricated transcript. Show the failure honestly or omit the claim that the live flow was demonstrated.

### 2:25–3:05 — External search fallback

**Show:** Submit the out-of-scope question. If successful, show the returned source URLs and explain the allowlist.

**Say:**  
“When local retrieval is insufficient, the application can use Tavily to search a restricted set of approved documentation domains. The backend validates returned URLs and treats external page content as untrusted reference material.”

**Fallback if the provider call cannot be verified:**  
“The fallback path is implemented in the code, but this recording could not verify a successful live provider response. I am not presenting an unverified call as a working demonstration.”

### 3:05–3:45 — Code and engineering controls

**Show:** Briefly open these files in GitHub:
- `app/main.py` — API routes and orchestration.
- `app/rag.py` — hosted lexical retrieval.
- `app/search.py` — approved-domain search and URL checks.
- `app/mcp_server.py` — standalone MCP tool server.
- `app/cache.py` — process-local TTL cache.

**Say:**  
“The backend separates API orchestration, retrieval, external search, caching and the standalone MCP tool. It includes request validation, audio size limits, URL allowlisting and basic prompt-injection screening. The cache is process-local. Authentication, tenant isolation, distributed rate limiting and production-grade shared caching are not implemented.”

### 3:45–4:25 — Evaluation and limitations

**Show:** `evaluation/benchmark_report.md` and the report's testing/verification section.

**Say:**  
“The repository includes historical small-sample Colab measurements. These are not fresh benchmarks of the deployed lexical backend, so I do not use them to claim current hosted latency or user capacity. The remaining work includes live provider-flow verification, retrieval evaluation on a labelled dataset, production MCP transport integration, and load testing.”

### 4:25–4:45 — Closing

**Show:** Return to the application or repository overview.

**Say:**  
“This demonstration shows the implemented text and audio-file RAG workflow, the hosted architecture and the boundaries that remain before production use. The source code, technical report and evaluation notes are available in the project repository.”

## Recording integrity checklist

- Record the real application and actual responses.
- Never fake a successful request or edit out a failure in a way that changes the meaning.
- Do not show API keys, `.env` files, account identifiers, billing details or personal notifications.
- Clearly distinguish the hosted lexical retriever from the notebook's semantic FAISS prototype.
- Clearly distinguish the standalone MCP server from the deployed FastAPI request path.
- Label historical benchmark figures as historical Colab measurements, not current Render measurements.
- If a feature fails, either fix and re-record it or state that the live behavior remains unverified.
- Include the repository URL in the video description or final frame:  
  https://github.com/Sontakkepratham/VoiceRAG_AI_Engineer_Assignment
