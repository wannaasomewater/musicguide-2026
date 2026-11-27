
import json
import re

from app.preprocessing import preprocess_text
from app.bm25 import BM25


class SearchEngine:
    def __init__(self, corpus_path: str):
        self.documents = []

        self.title_bm25 = None
        self.artist_bm25 = None
        self.text_bm25 = None

        self._load_corpus(corpus_path)

    @staticmethod
    def _normalize(value: str) -> list[str]:
        return re.findall(
            r"\w+",
            value.casefold(),
            flags=re.UNICODE,
        )

    @staticmethod
    def _contains_phrase(phrase, words) -> bool:
        if not phrase or len(phrase) > len(words):
            return False

        for index in range(len(words) - len(phrase) + 1):
            if words[index:index + len(phrase)] == phrase:
                return True

        return False

    def _load_corpus(self, path: str):
        with open(path, "r", encoding="utf-8") as file:
            for line in file:
                if line.strip():
                    self.documents.append(json.loads(line))

        title_corpus = [
            preprocess_text(doc.get("title", ""))
            for doc in self.documents
        ]

        artist_corpus = [
            preprocess_text(doc.get("artist", ""))
            for doc in self.documents
        ]

        text_corpus = [
            preprocess_text(doc.get("text", ""))
            for doc in self.documents
        ]

        self.title_bm25 = BM25(title_corpus)
        self.artist_bm25 = BM25(artist_corpus)
        self.text_bm25 = BM25(text_corpus)

    def search(self, query: str, top_k: int = 5) -> list[dict]:
        if top_k <= 0:
            return []

        tokens = preprocess_text(query)
        query_words = self._normalize(query)

        if not tokens or not query_words:
            return []

        title_scores = self.title_bm25.get_scores(tokens)
        artist_scores = self.artist_bm25.get_scores(tokens)
        text_scores = self.text_bm25.get_scores(tokens)

        results = []

        for index, doc in enumerate(self.documents):
            title_words = self._normalize(doc.get("title", ""))
            artist_words = self._normalize(doc.get("artist", ""))

            score = (
                title_scores[index] * 3
                + artist_scores[index] * 2
                + text_scores[index]
            )

            # Точное совпадение названия.
            if title_words == query_words:
                score += 1500

            # Точное совпадение исполнителя.
            if artist_words == query_words:
                score += 1400

            # Частичное совпадение названия.
            elif self._contains_phrase(query_words, title_words):
                score += 250

            # Частичное совпадение исполнителя.
            if (
                artist_words != query_words
                and self._contains_phrase(query_words, artist_words)
            ):
                score += 200

            if score <= 0:
                continue

            result = doc.copy()
            result["score"] = round(score, 2)
            results.append(result)

        results.sort(
            key=lambda item: item["score"],
            reverse=True,
        )

        return results[:top_k]
