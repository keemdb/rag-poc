"""Streamlit 프론트엔드. 실행: .venv/bin/streamlit run app.py"""
import streamlit as st
from dotenv import load_dotenv

from rag.ask import answer
from rag.config import EMBED_MODEL, MAX_DISTANCE, ROOT, TOP_K
from rag.embed import embed

load_dotenv(ROOT / ".env")
st.set_page_config(page_title="RAG PoC", page_icon="📄", layout="centered")


@st.cache_resource(show_spinner="임베딩 모델 로딩 중…")
def warmup():
    embed(["warmup"])
    return True


warmup()

st.title("RAG PoC")
st.caption(f"정책브리핑 보도자료 10건 기반 · SQLite(sqlite-vec) + {EMBED_MODEL.split('/')[-1]} + Claude")

with st.sidebar:
    st.header("설정")
    k = st.slider("검색 청크 수 (top-k)", 1, 8, TOP_K)
    st.markdown("**예시 질문**")
    examples = [
        "2075년 총인구 중위추계 전망은?",
        "알리익스프레스에 부과된 과징금은 얼마야?",
        "순환경제 기본계획에서 직매립 금지는 언제부터 시행해?",
        "지방의원 관련 수의계약 위반이 확인된 기관은 몇 곳이야?",
        "내일 서울 날씨는 어때?",
    ]
    for ex in examples:
        if st.button(ex, use_container_width=True):
            st.session_state["pending"] = ex
    if st.button("대화 지우기", use_container_width=True):
        st.session_state["history"] = []
        st.rerun()

history = st.session_state.setdefault("history", [])


def render_chunks(hits):
    if not hits:
        return
    with st.expander(f"근거 청크 (top-{len(hits)})"):
        for i, h in enumerate(hits, 1):
            st.markdown(f"**[{i}] {h[1]}** · 거리 {h[5]:.3f} · [원문]({h[2]})")
            st.text(h[4])


for turn in history:
    with st.chat_message("user"):
        st.write(turn["q"])
    with st.chat_message("assistant"):
        st.write(turn["a"])
        render_chunks(turn["hits"])

q = st.chat_input("질문을 입력하세요") or st.session_state.pop("pending", None)
if q:
    with st.chat_message("user"):
        st.write(q)
    with st.chat_message("assistant"):
        with st.spinner("관련 청크를 찾고 답변을 생성하는 중…"):
            try:
                text, hits = answer(q, k)
            except Exception as e:
                st.error(f"오류: {e}")
                st.stop()
        if MAX_DISTANCE is not None and hits and hits[0][5] > MAX_DISTANCE:
            st.caption("관련 자료 없음 (LLM 호출 생략)")
        st.write(text)
        render_chunks(hits)
    history.append({"q": q, "a": text, "hits": hits})
