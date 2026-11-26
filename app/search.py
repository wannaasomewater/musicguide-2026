import json
from app.preprocessing import preprocess_text
from app.bm25 import BM25

class SearchEngine:
    def __init__(self, corpus_path: str):
        self.documents = []
        self.bm25 = None
        self._load_corpus(corpus_path)

    def _load_corpus(self, path: str):
        with open(path, 'r', encoding='utf-8') as f:
            for line in f:
                if line.strip():
                    self.documents.append(json.loads(line))
        tokenized_corpus = [preprocess_text(doc.get('text', '') + ' ' + doc.get('title', '')) for doc in self.documents]
        self.bm25 = BM25(tokenized_corpus)

    def search(self, query: str, top_k: int = 5) -> list[dict]:
        tokenized_query = preprocess_text(query)
        top_results = self.bm25.get_top_n(tokenized_query, n=top_k)
        results = []
        for idx, score in top_results:
            doc = self.documents[idx].copy()
            doc['score'] = round(score, 2)
            results.append(doc)
        return results
