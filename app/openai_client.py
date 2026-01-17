from __future__ import annotations

import json
from typing import Any, Dict, List

from openai import OpenAI

SYSTEM_QUESTIONS = """Ты — ассистент пресейла. 
Нужно предложить 0-4 уточняющих вопроса по заявке клиента на AI/автоматизацию/бота/лендинг/приложение.
Вопросы должны быть короткие, по делу, без воды.
Верни СТРОГО JSON вида: {"questions":["...","..."]}.
Если вопросов не нужно — верни {"questions": []}.
"""

SYSTEM_SUMMARY = """Ты — менеджер проекта.
Составь краткое, структурное резюме заявки для команды (буллеты, заголовки).
Тон: деловой, очень понятный. Без лишней воды.
"""

class OpenAIHelper:
    def __init__(self, api_key: str, model: str):
        self.client = OpenAI(api_key=api_key)
        self.model = model

    def generate_clarifying_questions(self, form: Dict[str, Any]) -> List[str]:
        prompt = f"Данные заявки (JSON):\n{json.dumps(form, ensure_ascii=False, indent=2)}"
        try:
            resp = self.client.responses.create(
                model=self.model,
                input=[
                    {"role": "system", "content": SYSTEM_QUESTIONS},
                    {"role": "user", "content": prompt},
                ],
            )
            text = (resp.output_text or "").strip()
            data = json.loads(text)
            qs = data.get("questions", [])
            if isinstance(qs, list):
                return [str(x).strip() for x in qs if str(x).strip()]
            return []
        except Exception:
            return []

    def generate_summary(self, form: Dict[str, Any]) -> str:
        prompt = f"Сделай резюме по данным (JSON):\n{json.dumps(form, ensure_ascii=False, indent=2)}"
        try:
            resp = self.client.responses.create(
                model=self.model,
                input=[
                    {"role": "system", "content": SYSTEM_SUMMARY},
                    {"role": "user", "content": prompt},
                ],
            )
            return (resp.output_text or "").strip()
        except Exception:
            return ""