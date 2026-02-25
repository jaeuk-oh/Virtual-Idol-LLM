"""
Bang Chan 페르소나 채팅 UI
FastAPI 추론 서버와 SSE 스트리밍으로 통신
"""

import json
import os
import uuid

import requests
import streamlit as st
from dotenv import load_dotenv

load_dotenv()
API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")

st.set_page_config(page_title="Bang Chan", page_icon="🎵", layout="centered")

# 세션 초기화
if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())
if "messages" not in st.session_state:
    st.session_state.messages = []


def stream_response(message: str) -> str:
    """FastAPI SSE 스트리밍 응답 수신."""
    with requests.post(
        f"{API_BASE_URL}/chat",
        json={"session_id": st.session_state.session_id, "message": message},
        stream=True,
        timeout=60,
    ) as resp:
        resp.raise_for_status()
        placeholder = st.empty()
        full_text = ""
        for line in resp.iter_lines():
            if not line:
                continue
            chunk = line.decode().removeprefix("data: ")
            if chunk == "[DONE]":
                break
            full_text += json.loads(chunk)
            placeholder.markdown(full_text + "▌")
        placeholder.markdown(full_text)
    return full_text


# 사이드바
with st.sidebar:
    st.title("Bang Chan 🎵")
    st.caption("Stray Kids 리더 · 찬의방")
    st.divider()

    # 서버 연결 상태
    try:
        r = requests.get(f"{API_BASE_URL}/health", timeout=2)
        if r.ok:
            st.success("서버 연결됨")
        else:
            st.error("서버 오류")
    except Exception:
        st.error("서버 연결 안 됨")

    st.divider()
    st.caption(f"세션 ID: `{st.session_state.session_id[:8]}...`")

    if st.button("대화 초기화", use_container_width=True):
        st.session_state.messages = []
        st.session_state.session_id = str(uuid.uuid4())
        st.rerun()


# 메인 채팅
st.title("찬의방")

# 이전 대화 렌더링
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# 입력 처리
if prompt := st.chat_input("메세지를 입력하세요"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        try:
            response = stream_response(prompt)
            st.session_state.messages.append({"role": "assistant", "content": response})
        except Exception as e:
            st.error(f"오류: {e}")
