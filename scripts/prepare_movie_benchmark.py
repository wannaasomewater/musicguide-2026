import ast
import csv
import json
from pathlib import Path

# Если папка goldenset лежит на уровень выше musicguide-2026 (как на скрине):
GOLDENSET_DIR = Path("../goldenset")
CSV_PATH = GOLDENSET_DIR / "tmdb_5000_movies.csv"  # Убедись, что файл CSV лежит тут!
QUERIES_PATH = GOLDENSET_DIR / "queries.jsonl"

CORPUS_OUT = Path("data/corpus_films.jsonl")
QUESTIONS_OUT = Path("benchmark/questions_films.jsonl")
RELEVANCE_THRESHOLD = 2

def parse_names(json_str):
    if not json_str: return ""
    try: return " ".join(item["name"] for item in json.loads(json_str))
    except Exception:
        try: return " ".join(item["name"] for item in ast.literal_eval(json_str))
        except Exception: return ""

def main():
    if not CSV_PATH.exists():
        print(f"❌ ОШИБКА: CSV не найден по пути: {CSV_PATH.resolve()}")
        print("Скачай датасет с Kaggle или положи tmdb_5000_movies.csv в папку goldenset!")
        return

    CORPUS_OUT.parent.mkdir(parents=True, exist_ok=True)
    QUESTIONS_OUT.parent.mkdir(parents=True, exist_ok=True)

    print("⏳ Строим корпус фильмов (corpus_films.jsonl)...")
    corpus_ids = set()
    with CSV_PATH.open(encoding="utf-8") as f, CORPUS_OUT.open("w", encoding="utf-8") as out:
        for row in csv.DictReader(f):
            mid = str(row["id"])
            corpus_ids.add(mid)
            text = " ".join(filter(None, [
                row.get("overview", ""), row.get("tagline", ""),
                parse_names(row.get("genres", "")), parse_names(row.get("keywords", ""))
            ]))
            out.write(json.dumps({
                "id": mid, "title": row.get("title", ""),
                "artist": parse_names(row.get("production_companies", "")), "text": text
            }, ensure_ascii=False) + "\n")
    print(f"Корпус готов: {CORPUS_OUT} ({len(corpus_ids)} документов)")

    print("⏳ Конвертируем вопросы (questions_films.jsonl)...")
    n_q = 0
    with QUERIES_PATH.open(encoding="utf-8") as f, QUESTIONS_OUT.open("w", encoding="utf-8") as out:
        for line in f:
            if not line.strip(): continue
            q = json.loads(line)
            gold_ids = [str(m["movie_id"]) for m in q.get("relevant_movies", [])
                        if m.get("relevance", 0) >= RELEVANCE_THRESHOLD and str(m["movie_id"]) in corpus_ids]
            if not gold_ids: continue
            out.write(json.dumps({
                "id": q["query_id"], "question": q["query"],
                "gold_doc_ids": gold_ids, "reference_answer": ""
            }, ensure_ascii=False) + "\n")
            n_q += 1
    print(f"Вопросы готовы: {QUESTIONS_OUT} ({n_q} шт.)")

if __name__ == "__main__":
    main()
