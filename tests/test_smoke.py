import pytest
from app.preprocessing import preprocess_text
from app.bm25 import BM25
import app

def test_version_exists():
    assert app.__version__ == "0.1.0"

def test_preprocessing():
    tokens = preprocess_text("Привет, мир! Hello world!")
    assert len(tokens) > 0
    assert "привет" in tokens or "мир" in tokens

def test_bm25():
    corpus = [["apple", "banana"], ["apple", "orange"]]
    bm25 = BM25(corpus)
    scores = bm25.get_scores(["apple"])
    assert len(scores) == 2
    assert scores[0] > 0
