import os
from typing import Any

import requests
import streamlit as st

st.set_page_config(
    page_title="VoiceRAG Assistant",
    page_icon="🎙️",
    layout="centered",
)

DEFAULT_API_URL = "http://127.0.0.1:8000"
DEFAULT_TIMEOUT = 120


def configured_api_url() -> str:
    """Resolve URL from Streamlit secrets, environment, then local default."""
    secret_url = ""
    try:
        secret_url = str(st.secrets.get("API_BASE_URL", "")).strip()
    except Exception:
        # No secrets.toml is normal for local development.
        pass
    env_url = os.getenv("API_BASE_URL", "").strip()
    return (env_url or secret_url or DEFAULT_API_URL).rstrip("/")


def request_timeout() -> int:
    raw_value = os.getenv("API_REQUEST_TIMEOUT_SECONDS", str(DEFAULT_TIMEOUT))
    try:
        return max(5, min(int(raw_value), 600))
    except (TypeError, ValueError):
        return DEFAULT_TIMEOUT


def api_error_message(response: requests.Response) -> str:
    """Extract FastAPI's detail field without dumping an HTML error page."""
    try:
        payload = response.json()
        detail = payload.get("detail") if isinstance(payload, dict) else None
        if detail:
            return str(detail)
    except ValueError:
        pass
    return f"The backend returned HTTP {response.status_code}."


def render_result(data: dict[str, Any]) -> None:
    answer = data.get("answer")
    st.markdown("### Answer")
    st.write(answer if answer else "The backend returned an empty answer.")

    col1, col2, col3 = st.columns(3)
    col1.metric("Source", data.get("source_type", "Unknown"))
    col2.metric("Cache", "Hit" if data.get("cache_hit") else "Miss")
    score = data.get("retrieval_score")
    col3.metric("Retrieval score", f"{score:.3f}" if isinstance(score, (int, float)) else "N/A")

    if data.get("external_search_used"):
        st.info("The answer used the approved-domain external search fallback.")

    sources = data.get("sources") or []
    if sources:
        st.markdown("### Sources")
        for index, source in enumerate(sources, start=1):
            if not isinstance(source, dict):
                st.write(f"{index}. {source}")
                continue
            title = str(source.get("title") or "Source")
            url = str(source.get("url") or "")
            if url.startswith(("https://", "http://")):
                st.markdown(f"{index}. [{title}]({url})")
            else:
                st.write(f"{index}. {title}")
    else:
        st.caption("No source references were returned.")


if "api_base_url" not in st.session_state:
    st.session_state.api_base_url = configured_api_url()

API_BASE_URL = str(st.session_state.api_base_url).strip().rstrip("/")
TIMEOUT = request_timeout()

st.title("🎙️ VoiceRAG Assistant")
st.caption(
    "Ask questions against the sample knowledge base. If local evidence is insufficient, "
    "the backend can use search restricted to approved documentation domains."
)

with st.sidebar:
    st.subheader("Backend connection")
    edited_url = st.text_input(
        "FastAPI base URL",
        value=API_BASE_URL,
        help="Local default: http://127.0.0.1:8000. For a hosted UI, enter your deployed API URL.",
    ).strip().rstrip("/")
    if edited_url != API_BASE_URL:
        st.session_state.api_base_url = edited_url
        st.rerun()

    st.caption(f"Request timeout: {TIMEOUT}s")
    check_health = st.button("Check backend health", use_container_width=True)
    if check_health:
        if not API_BASE_URL.startswith(("http://", "https://")):
            st.error("Backend URL must begin with http:// or https://.")
        else:
            try:
                health_response = requests.get(f"{API_BASE_URL}/health", timeout=10)
                health_response.raise_for_status()
                health_data = health_response.json()
                if health_data.get("status") == "ok":
                    st.success("Backend is reachable.")
                else:
                    st.warning(f"Backend responded, but status was unexpected: {health_data}")
            except requests.Timeout:
                st.error("Backend health check timed out. Confirm the API is running and the URL is correct.")
            except requests.ConnectionError:
                st.error("Connection refused. Start the FastAPI backend or enter its deployed URL.")
            except requests.RequestException as exc:
                st.error(f"Health check failed: {exc}")

tab_text, tab_audio = st.tabs(["⌨️ Ask by text", "🎤 Ask by audio"])

with tab_text:
    with st.form("text_question_form"):
        question = st.text_area(
            "Your question",
            placeholder="e.g. What is the waiting period for pre-existing diseases?",
            max_chars=500,
            height=120,
        )
        submit_text = st.form_submit_button("Ask assistant", type="primary", use_container_width=True)

    if submit_text:
        if not question.strip():
            st.warning("Enter a question first.")
        elif not API_BASE_URL.startswith(("http://", "https://")):
            st.error("Set a valid backend URL in the sidebar.")
        else:
            try:
                with st.spinner("Searching the knowledge base and generating an answer..."):
                    response = requests.post(
                        f"{API_BASE_URL}/query",
                        json={"query": question.strip()},
                        timeout=TIMEOUT,
                    )
                if response.ok:
                    try:
                        render_result(response.json())
                    except ValueError:
                        st.error("The backend returned an invalid JSON response.")
                else:
                    st.error(f"Backend error ({response.status_code}): {api_error_message(response)}")
            except requests.Timeout:
                st.error("The request timed out. The model may be loading or the provider may be slow. Try again.")
            except requests.ConnectionError:
                st.error("Could not connect. Start FastAPI or correct the backend URL in the sidebar.")
            except requests.RequestException as exc:
                st.error(f"Request failed: {exc}")

with tab_audio:
    st.write("Upload a completed recording. The backend transcribes it with Groq Whisper.")
    audio = st.file_uploader(
        "Audio file",
        type=["wav", "mp3", "mpeg", "webm", "ogg", "flac", "m4a", "mp4"],
        help="Use a short, clear recording. Maximum upload size is controlled by the backend.",
    )
    if audio is not None:
        st.audio(audio)
        st.caption(f"Selected: {audio.name} · {len(audio.getvalue()) / 1024:.1f} KB")

    submit_audio = st.button("Transcribe and ask", type="primary", use_container_width=True)
    if submit_audio:
        if audio is None:
            st.warning("Upload an audio file first.")
        elif not API_BASE_URL.startswith(("http://", "https://")):
            st.error("Set a valid backend URL in the sidebar.")
        else:
            try:
                audio_bytes = audio.getvalue()
                if not audio_bytes:
                    st.warning("The selected audio file is empty.")
                else:
                    mime_type = audio.type or "application/octet-stream"
                    with st.spinner("Transcribing audio and preparing your answer..."):
                        response = requests.post(
                            f"{API_BASE_URL}/voice",
                            files={"file": (audio.name, audio_bytes, mime_type)},
                            timeout=TIMEOUT,
                        )
                    if response.ok:
                        try:
                            data = response.json()
                            st.markdown("### Transcript")
                            st.info(data.get("transcript") or "No transcript returned.")
                            render_result(data)
                        except ValueError:
                            st.error("The backend returned an invalid JSON response.")
                    else:
                        st.error(f"Backend error ({response.status_code}): {api_error_message(response)}")
            except requests.Timeout:
                st.error("Audio processing timed out. Try a shorter recording or increase API_REQUEST_TIMEOUT_SECONDS.")
            except requests.ConnectionError:
                st.error("Could not connect. Start FastAPI or correct the backend URL in the sidebar.")
            except requests.RequestException as exc:
                st.error(f"Audio request failed: {exc}")

st.divider()
st.caption(
    "Prototype limitations: audio is uploaded as a completed recording. "
    "Live microphone streaming and text-to-speech are not implemented."
)
