import os

import requests
import streamlit as st

st.set_page_config(page_title='VoiceRAG Assistant', page_icon='🎙️', layout='centered')
# Read the deployed API URL from Streamlit Community Cloud secrets or environment.
try:
    configured_api_url = st.secrets.get('API_BASE_URL', '')
except Exception:
    configured_api_url = ''
API_BASE_URL = (os.getenv('API_BASE_URL') or configured_api_url or 'http://127.0.0.1:8000').rstrip('/')
REQUEST_TIMEOUT = int(os.getenv('API_REQUEST_TIMEOUT_SECONDS', '90'))

st.title('🎙️ VoiceRAG Assistant')
st.caption('Ask questions against the knowledge base, with approved-domain search as a fallback.')

with st.sidebar:
    st.subheader('Backend connection')
    st.code(API_BASE_URL)
    if st.button('Check backend health', use_container_width=True):
        try:
            response = requests.get(f'{API_BASE_URL}/health', timeout=10)
            response.raise_for_status()
            st.success('Backend is reachable.')
        except requests.RequestException as exc:
            st.error(f'Backend is not reachable: {exc}')

def render_result(data: dict):
    st.markdown('### Answer')
    st.write(data.get('answer', 'No answer returned.'))
    col1, col2 = st.columns(2)
    col1.metric('Source type', data.get('source_type', 'Unknown'))
    col2.metric('Cache', 'Hit' if data.get('cache_hit') else 'Miss')
    score = data.get('retrieval_score')
    if score is not None:
        st.caption(f'Retrieval similarity score: {score:.3f}')
    sources = data.get('sources') or []
    if sources:
        st.markdown('### Sources')
        for source in sources:
            title = source.get('title', 'Source')
            url = source.get('url', '')
            if url:
                st.markdown(f'- [{title}]({url})')
            else:
                st.markdown(f'- {title}')

tab_text, tab_voice = st.tabs(['⌨️ Ask by text', '🎤 Ask by audio'])
with tab_text:
    question = st.text_area('Your question', placeholder='e.g. What is the waiting period for pre-existing diseases?', max_chars=500, height=110)
    if st.button('Ask assistant', type='primary', use_container_width=True):
        if not question.strip():
            st.warning('Enter a question first.')
        else:
            try:
                with st.spinner('Retrieving information and generating an answer...'):
                    response = requests.post(f'{API_BASE_URL}/query', json={'query': question.strip()}, timeout=REQUEST_TIMEOUT)
                if response.ok:
                    render_result(response.json())
                else:
                    st.error(f'Backend error ({response.status_code}): {response.text}')
            except requests.RequestException as exc:
                st.error(f'Could not connect to the backend: {exc}')

with tab_voice:
    st.write('Upload a short audio recording. The backend transcribes it with Groq Whisper.')
    audio = st.file_uploader('Audio file', type=['wav', 'mp3', 'mpeg', 'webm', 'ogg', 'flac', 'm4a', 'mp4'])
    if st.button('Transcribe and ask', type='primary', use_container_width=True):
        if audio is None:
            st.warning('Upload an audio file first.')
        else:
            try:
                with st.spinner('Transcribing audio and preparing your answer...'):
                    response = requests.post(f'{API_BASE_URL}/voice', files={'file': (audio.name, audio.getvalue(), audio.type or 'application/octet-stream')}, timeout=REQUEST_TIMEOUT)
                if response.ok:
                    data = response.json()
                    st.markdown('### Transcript')
                    st.info(data.get('transcript', 'No transcript returned.'))
                    render_result(data)
                else:
                    st.error(f'Backend error ({response.status_code}): {response.text}')
            except requests.RequestException as exc:
                st.error(f'Could not connect to the backend: {exc}')

st.divider()
st.caption('Prototype note: audio is uploaded as a completed recording. Live microphone streaming and text-to-speech are not implemented.')
