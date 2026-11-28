import json
import sys
import argparse
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from app.search import SearchEngine

CORPUS_PATH = PROJECT_ROOT / "data" / "corpus.jsonl"
QUESTIONS_PATH = PROJECT_ROOT / "benchmark" / "questions.jsonl"

def evaluate(corpus_path: Path, questions_path: Path, top_k: int = 5):
    if not corpus_path.exists():
        raise FileNotFoundError(f"Корпус не найден: {corpus_path}")
    if not questions_path.exists():
        raise FileNotFoundError(f"Файл вопросов не найден: {questions_path}")

    print(f"📂 Корпус: {corpus_path}")
    print(f"📂 Вопросы: {questions_path}")
    print(f"🔍 Top-K: {top_k}\n")

    engine = SearchEngine(str(corpus_path))

    # порядковый номер документа в корпусе (1-based)
    doc_number = {str(doc["id"]): idx for idx, doc in enumerate(engine.documents, start=1) if "id" in doc}
    corpus_ids = set(doc_number.keys())

    total_recall = 0.0
    total_mrr = 0.0
    count = 0

    with open(questions_path, "r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, 1):
            if not line.strip(): continue
            question = json.loads(line)
            query = question["question"]
            gold_ids = {str(doc_id) for doc_id in question["gold_doc_ids"]}

            if not gold_ids:
                raise ValueError(f"Вопрос {line_number}: отсутствуют gold_doc_ids")

            missing_ids = gold_ids - corpus_ids
            if missing_ids:
                raise ValueError(f"Вопрос {line_number}: документы {sorted(missing_ids)} отсутствуют в корпусе. Запрос: {query}")

            results = engine.search(query, top_k=top_k)
            retrieved_ids = [str(doc["id"]) for doc in results]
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
            print(f"Gold docs (всего {len(gold_ids)}):")
            for gid in sorted(gold_ids):
                print(f"  - id={gid}  doc№={doc_number[gid]}")
            print(f"Найдено документов: {len(results)}")
            print("Документы (rank. id  doc№):")
            for rank, doc_id in enumerate(retrieved_ids, 1):
                marker = " <-- gold" if doc_id in gold_ids else ""
                print(f"  {rank}. id={doc_id}  doc№={doc_number.get(doc_id, '?')}{marker}")
            print(f"Recall@{top_k}: {recall:.4f}")
            print(f"Reciprocal Rank: {reciprocal_rank:.4f}")

    if count == 0:
        raise ValueError("Файл вопросов не содержит валидных записей.")

    print("\n" + "=" * 45)
    print(f"Оценено вопросов: {count}")
    print(f"Recall@{top_k}: {total_recall / count:.4f}")
    print(f"MRR: {total_mrr / count:.4f}")
    print("=" * 45)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--corpus", type=str, default=str(CORPUS_PATH))
    parser.add_argument("--questions", type=str, default=str(QUESTIONS_PATH))
    parser.add_argument("--top-k", type=int, default=5)
    args = parser.parse_args()

    evaluate(corpus_path=Path(args.corpus), questions_path=Path(args.questions), top_k=args.top_k)
