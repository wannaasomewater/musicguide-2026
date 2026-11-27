
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from app.search import SearchEngine


CORPUS_PATH = PROJECT_ROOT / "data" / "corpus.jsonl"
QUESTIONS_PATH = PROJECT_ROOT / "benchmark" / "questions.jsonl"


def evaluate():
    if not CORPUS_PATH.exists():
        raise FileNotFoundError(f"Корпус не найден: {CORPUS_PATH}")

    if not QUESTIONS_PATH.exists():
        raise FileNotFoundError(f"Файл вопросов не найден: {QUESTIONS_PATH}")

    engine = SearchEngine(str(CORPUS_PATH))

    total_recall = 0.0
    total_mrr = 0.0
    count = 0

    corpus_ids = {
        str(doc["id"])
        for doc in engine.documents
        if "id" in doc
    }

    with open(QUESTIONS_PATH, "r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, 1):
            if not line.strip():
                continue

            question = json.loads(line)

            query = question["question"]
            gold_ids = {
                str(doc_id)
                for doc_id in question["gold_doc_ids"]
            }

            if not gold_ids:
                raise ValueError(
                    f"Вопрос {line_number}: отсутствуют gold_doc_ids"
                )

            missing_ids = gold_ids - corpus_ids

            if missing_ids:
                raise ValueError(
                    f"Вопрос {line_number}: документы "
                    f"{sorted(missing_ids)} отсутствуют в корпусе. "
                    f"Запрос: {query}"
                )

            results = engine.search(query, top_k=5)

            retrieved_ids = [
                str(doc["id"])
                for doc in results
            ]

            relevant_found = set(retrieved_ids) & gold_ids

            recall = len(relevant_found) / len(gold_ids)

            reciprocal_rank = 0.0

            for rank, doc_id in enumerate(retrieved_ids, 1):
                if doc_id in gold_ids:
                    reciprocal_rank = 1.0 / rank
                    break

            total_recall += recall
            total_mrr += reciprocal_rank
            count += 1

            print(f"\nВопрос: {query}")
            print(f"Найдено документов: {len(results)}")
            print(f"Recall@5: {recall:.4f}")
            print(f"Reciprocal Rank: {reciprocal_rank:.4f}")

    if count == 0:
        raise ValueError("Файл benchmark/questions.jsonl не содержит вопросов.")

    print("\n" + "=" * 45)
    print(f"Оценено вопросов: {count}")
    print(f"Recall@5: {total_recall / count:.4f}")
    print(f"MRR: {total_mrr / count:.4f}")
    print("=" * 45)


if __name__ == "__main__":
    evaluate()
