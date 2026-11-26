import sys
import os

# Добавляем корневую папку проекта в пути поиска Python
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import json
from app.search import SearchEngine

def evaluate():
    engine = SearchEngine(os.path.join("data", "corpus.jsonl"))
    total_recall = 0
    total_mrr = 0
    count = 0

    with open('benchmark/questions.jsonl', 'r', encoding='utf-8') as f:
        for line in f:
            if not line.strip(): continue
            q = json.loads(line)
            query = q['question']
            gold_ids = set(q['gold_doc_ids'])
            
            results = engine.search(query, top_k=5)
            retrieved_ids = [doc['id'] for doc in results]
            
            intersection = set(retrieved_ids) & gold_ids
            recall = len(intersection) / len(gold_ids) if gold_ids else 0
            total_recall += recall
            
            mrr = 0
            for rank, doc_id in enumerate(retrieved_ids, 1):
                if doc_id in gold_ids:
                    mrr = 1 / rank
                    break
            total_mrr += mrr
            count += 1

    print(f"Evaluated {count} queries.")
    print(f"Recall@5: {total_recall / count:.4f}")
    print(f"MRR: {total_mrr / count:.4f}")

if __name__ == "__main__":
    evaluate()
