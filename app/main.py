import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
import requests
from app.search import SearchEngine
from app.llm import generate_answer

st.set_page_config(page_title="RAG System (Music & Movies)", page_icon="🧠", layout="centered")

# --- БОКОВАЯ ПАНЕЛЬ ДЛЯ ВЫБОРА ДАТАСЕТА ---
st.sidebar.header("Настройки базы знаний")
dataset_choice = st.sidebar.radio(
    "Выберите корпус:",
    ["🎵 Музыка (Своя тема)", "🎬 Фильмы (Чужая тема)"]
)

if dataset_choice == "🎵 Музыка (Своя тема)":
    CORPUS_PATH = os.path.join("data", "corpus.jsonl")
    st.title("🎵 MusicGuide AI")
    st.caption("RAG-поиск по музыкальной базе знаний (BM25 + LLM)")
    example_query = "В какой песне встречаются слова If I'm not your kind of woman?"
else:
    CORPUS_PATH = os.path.join("data", "corpus_films.jsonl")
    st.title("🎬 MovieGuide AI")
    st.caption("RAG-поиск по базе фильмов TMDB (BM25 + LLM)")
    example_query = "A team of thieves plans and executes a clever bank, casino or valuable-object heist."

st.sidebar.info(f"💡 Пример запроса:\n\n_{example_query}_")

USE_API = False

@st.cache_resource
def get_engine(path):
    return SearchEngine(path)

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if "sources" in message:
            with st.expander("Посмотреть источники (Top-5)"):
                for src in message["sources"]:
                    st.write(f"**{src.get('title')}** — {src.get('artist')} (BM25 score: {src.get('score')})")

if prompt := st.chat_input("Ваш вопрос:"):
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
                # Загружаем движок под выбранный датасет
                engine = get_engine(CORPUS_PATH)
                sources = engine.search(prompt)
                answer = generate_answer(prompt, sources)

            st.markdown(answer)
            with st.expander("Посмотреть источники (Top-5)"):
                for src in sources:
                    st.write(f"**{src.get('title')}** — {src.get('artist')} (BM25 score: {src.get('score')})")

    st.session_state.messages.append({"role": "assistant", "content": answer, "sources": sources})
