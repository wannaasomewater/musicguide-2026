import math
from collections import Counter

class BM25:
    def __init__(self, corpus: list[list[str]], k1: float = 1.2, b: float = 0.75):
        self.corpus = corpus
        self.k1 = k1
        self.b = b
        self.N = len(corpus)
        self.avgdl = sum(len(doc) for doc in corpus) / self.N if self.N > 0 else 0
        self.doc_freqs = []
        self.idf = {}
        self._initialize()

    def _initialize(self):
        df = Counter()
        for doc in self.corpus:
            self.doc_freqs.append(Counter(doc))
            for word in set(doc):
                df[word] += 1
        for word, freq in df.items():
            # Формула IDF со слайда 13
            self.idf[word] = math.log(1 + (self.N - freq + 0.5) / (freq + 0.5))

    def get_scores(self, query: list[str]) -> list[float]:
        scores = [0.0] * self.N
        for q in query:
            if q not in self.idf:
                continue
            for i, doc in enumerate(self.corpus):
                tf = self.doc_freqs[i][q]
                if tf == 0:
                    continue
                # Формула BM25 со слайдов 16-20
                score = self.idf[q] * (tf * (self.k1 + 1)) / (
                    tf + self.k1 * (1 - self.b + self.b * len(doc) / self.avgdl)
                )
                scores[i] += score
        return scores

    def get_top_n(self, query: list[str], n: int = 5) -> list[tuple[int, float]]:
        scores = self.get_scores(query)
        top_indices = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)[:n]
        return [(i, scores[i]) for i in top_indices if scores[i] > 0]
