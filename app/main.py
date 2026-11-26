import sys
import os

# Добавляем корневую папку проекта в пути поиска Python
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
import requests
from app.search import SearchEngine
from app.llm import generate_answer

st.set_page_config(page_title="MusicGuide AI", page_icon="🎵", layout="centered")
st.title("🎵 MusicGuide AI")
st.caption("Поиск по музыкальной базе знаний (BM25 + LLM)")

USE_API = False 

@st.cache_resource
def get_engine():
    return SearchEngine(os.path.join("data", "corpus.jsonl"))

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if "sources" in message:
            with st.expander("Посмотреть источники"):
                for src in message["sources"]:
                    st.write(f"**{src.get('title')}** — {src.get('artist')} (BM25 score: {src.get('score')})")

if prompt := st.chat_input("Ваш вопрос о музыке:"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Ищу ответ..."):
            if USE_API:
                try:
                    res = requests.post("http://localhost:8000/ask", json={"text": prompt}).json()
                    answer, sources = res["answer"], res["sources"]
                except:
                    st.error("API недоступен")
                    answer, sources = "", []
            else:
                engine = get_engine()
                sources = engine.search(prompt)
                answer = generate_answer(prompt, sources)

            st.markdown(answer)
            with st.expander("Посмотреть источники"):
                for src in sources:
                    st.write(f"**{src.get('title')}** — {src.get('artist')} (BM25 score: {src.get('score')})")

    st.session_state.messages.append({"role": "assistant", "content": answer, "sources": sources})
