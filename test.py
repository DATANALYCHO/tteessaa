import os
import streamlit as st
from datetime import datetime
from typing import List, Dict

# (선택) OpenAI 공식 SDK: pip install openai>=1.55
try:
    from openai import OpenAI
except ImportError:
    OpenAI = None


# -----------------------------
# 기본 페이지 설정
# -----------------------------
st.set_page_config(page_title="Mini Chatbot", page_icon="💬", layout="centered")

# -----------------------------
# 사이드바 (설정 / 키 입력)
# -----------------------------
with st.sidebar:
    st.title("⚙️ 설정")
    st.caption("간단한 스트림릿 챗봇 데모")
    # 1) 환경변수에 설정되어 있으면 우선 사용
    # 2) 없으면 사이드바에서 입력받기
    api_key = st.secrets["OPENAI_API_KEY"]
    model = st.selectbox("모델", ["gpt-4o-mini", "gpt-4o", "gpt-4.1-mini"], index=0)
    temperature = st.slider("Temperature", 0.0, 1.0, 0.3, 0.1)
    btn_clear = st.button("🧹 대화 초기화")

# -----------------------------
# 세션 스테이트 초기화
# -----------------------------
if "messages" not in st.session_state:
    # OpenAI Chat Completions 형식과 유사하게 role/content 구조로 저장
    st.session_state.messages: List[Dict[str, str]] = [
        {"role": "system", "content": "당신은 친절하고 간결하게 답하는 한국어 AI 어시스턴트입니다."}
    ]

if btn_clear:
    st.session_state.messages = [
        {"role": "system", "content": "당신은 친절하고 간결하게 답하는 한국어 AI 어시스턴트입니다."}
    ]
    st.toast("대화를 초기화했어요.", icon="🧹")

# -----------------------------
# 상단 헤더
# -----------------------------
st.title("💬 Mini Chatbot")
st.caption("Streamlit + OpenAI로 만드는 가장 단순한 챗봇 예시")

# -----------------------------
# 메시지 출력
# -----------------------------
for m in st.session_state.messages:
    if m["role"] == "system":
        continue
    with st.chat_message("assistant" if m["role"] == "assistant" else "user"):
        st.markdown(m["content"])

# -----------------------------
# 사용자 입력창
# -----------------------------
user_input = st.chat_input("메시지를 입력하세요…")

# -----------------------------
# OpenAI 호출 함수
# -----------------------------
def call_openai(api_key: str, model: str, messages: List[Dict[str, str]], temperature: float) -> str:
    """
    OpenAI SDK를 사용해 응답 텍스트를 반환합니다.
    SDK 미설치/키 없음 등의 경우 간단한 에러 메시지 반환.
    """
    if not api_key:
        return "⚠️ OpenAI API 키가 필요해요. 사이드바에서 입력하거나 환경변수 OPENAI_API_KEY를 설정해 주세요."
    if OpenAI is None:
        return "⚠️ openai 패키지가 설치되어 있지 않아요. 터미널에서 `pip install openai` 후 다시 시도해 주세요."

    client = OpenAI(api_key=api_key)

    # Chat Completions 엔드포인트
    try:
        resp = client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=temperature,
        )
        return resp.choices[0].message.content.strip()
    except Exception as e:
        return f"❌ API 호출 중 오류가 발생했어요: {e}"

# -----------------------------
# 입력 처리 & 응답 생성
# -----------------------------
if user_input:
    # 1) 사용자 메시지 세션에 추가
    st.session_state.messages.append({"role": "user", "content": user_input})

    # 2) 화면에 사용자 말풍선
    with st.chat_message("user"):
        st.markdown(user_input)

    # 3) 어시스턴트 타이핑 영역
    with st.chat_message("assistant"):
        with st.spinner("생각 중…"):
            # system 프롬프트 포함한 전체 히스토리를 그대로 전달
            reply = call_openai(
                api_key=api_key,
                model=model,
                messages=st.session_state.messages,
                temperature=temperature,
            )
            st.markdown(reply)

    # 4) 어시스턴트 응답을 히스토리에 저장
    st.session_state.messages.append({"role": "assistant", "content": reply})

# -----------------------------
# 하단 푸터
# -----------------------------
st.divider()
st.caption(
    f"ⓒ {datetime.now().year} Mini Chatbot • Streamlit 예제 | "
    f"대화 수: {len([m for m in st.session_state.messages if m['role']!='system'])}"
)
