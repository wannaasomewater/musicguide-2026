import requests

def generate_answer(query: str, context_docs: list[dict]) -> str:
    if not context_docs:
        return "В корпусе не найдено релевантных документов для ответа на ваш вопрос."

    context = "\n\n".join([
        f"Документ {i+1} (Источник: {doc.get('artist', 'Unknown')} - {doc.get('title', 'Unknown')}):\n{doc.get('text', '')[:500]}..."
        for i, doc in enumerate(context_docs)
    ])

    prompt = f"""Ты — полезный ассистент. Ответь на запрос пользователя, используя ТОЛЬКО фрагменты ниже.
Если в тексте есть точный ответ — дай его. Если это описание сюжета, назови фильмы или песни, которые лучше всего подходят под описание.
Обязательно укажи названия источников, на которые ты опираешься.
Запрос: {query}
Фрагменты:
{context}
"""

    try:
        # Увеличиваем таймаут до 60 секунд
        response = requests.post('http://127.0.0.1:11434/api/generate', json={
            "model": "llama3",
            "prompt": prompt,
            "stream": False
        }, timeout=60)

        if response.status_code == 200:
            return response.json().get('response', '')
        else:
            return f"[Ошибка Ollama] Код {response.status_code}: {response.text}"

    except Exception as e:
        # Если ошибка - выводим её на экран
        return f"[LLM OFF] Не удалось подключиться к Ollama.\nОшибка: {e}\n\nНайдены документы:\n" + "\n".join([f"- {d.get('title')} ({d.get('artist')})" for d in context_docs])
