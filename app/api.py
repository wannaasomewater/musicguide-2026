from fastapi import FastAPI
from pydantic import BaseModel
from app.search import SearchEngine
from app.llm import generate_answer
import os

app = FastAPI(title="MusicGuide API")
engine = SearchEngine(os.path.join("data", "corpus.jsonl"))

class QueryRequest(BaseModel):
    text: str

@app.post("/ask")
def ask_question(request: QueryRequest):
    docs = engine.search(request.text)
    answer = generate_answer(request.text, docs)
    return {"answer": answer, "sources": docs}
