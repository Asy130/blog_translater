# app/translator.py
import time
from pathlib import Path
import httpx
import re

CACHE_DIR = Path("/app/cache")
CACHE_DIR.mkdir(exist_ok=True)

def translate_md(text: str, md_file) -> str:
    cache_file = CACHE_DIR / f"{md_file.name}.translated"
    if cache_file.exists():
        print(f"[CACHE] Using cached: {md_file.name}")
        return cache_file.read_text(encoding="utf-8")

    print(f"[OLLAMA] Translating: {md_file.name}")
    chunks = [text[i:i+1800] for i in range(0, len(text), 1800)]
    translated_parts = []

    for i, chunk in enumerate(chunks):
        print(f"[OLLAMA] Part {i+1}/{len(chunks)}...")
        translated = ollama_translate(chunk)
        translated_parts.append(translated)
        time.sleep(0.5)

    full_translated = "\n\n".join(translated_parts)
    cache_file.write_text(full_translated, encoding="utf-8")
    print(f"[CACHE] Saved: {md_file.name}")
    return full_translated

def ollama_translate(chunk: str) -> str:
    # ЖЁСТКИЙ ПРОМПТ: ТОЛЬКО ПЕРЕВОД, НИ СЛОВА ЛИШНЕГО
    prompt = f"""Переведи на русский язык. 
Сохрани ВСЁ: заголовки, списки, таблицы, код в ```, ссылки [text](url), цитаты >.
НЕ ПЕРЕВОДИ: код, URL, Apollo.io, ICP, verified emails, outreach, названия.
НЕ ДОБАВЛЯЙ НИЧЕГО: анализ, выводы, "о чём", "заключение", "case study", "в этом случае".

Оригинал:
{chunk}

Перевод:"""

    try:
        response = httpx.post(
            "http://ollama:11434/api/generate",
            json={
                "model": "llama3.2",
                "prompt": prompt,
                "stream": False
            },
            timeout=180.0
        )
        response.raise_for_status()
        result = response.json()["response"].strip()

        # УБИРАЕМ "Перевод:" и всё до него
        if "Перевод:" in result:
            result = result.split("Перевод:", 1)[1].strip()

        # УБИРАЕМ ЛИШНИЕ СТРОКИ (анализ)
        lines = result.splitlines()
        clean_lines = []
        for line in lines:
            line = line.strip()
            if not line:
                clean_lines.append("")
                continue

            # УДАЛЯЕМ строки-анализ
            bad_starts = [
                "о чём", "в этом", "заключение", "case study", "правильные", "действия",
                "навыки", "важно", "учитывать", "это интересно", "в итоге", "итог",
                "а что говорит", "что мы видим", "вывод"
            ]
            if any(line.lower().startswith(bad) for bad in bad_starts):
                continue

            clean_lines.append(line)

        return "\n".join(clean_lines)

    except Exception as e:
        print(f"[OLLAMA ERROR] {e}")
        return chunk