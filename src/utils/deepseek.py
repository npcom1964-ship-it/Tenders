import os
import hashlib
import time
from typing import Optional, Dict, Any
import requests
from dotenv import load_dotenv
from psycopg.rows import dict_row

load_dotenv()


class DeepSeekClient:
    """Клиент для работы с DeepSeek API"""

    def __init__(self):
        self.api_key = os.getenv("DEEPSEEK_API_KEY")
        self.model = os.getenv("DEEPSEEK_MODEL", "deepseek-chat")
        self.base_url = "https://api.deepseek.com/v1"

    def _calculate_prompt_hash(self, prompt: str, input_text: str) -> str:
        """Вычислить хэш промпта для кэширования"""
        hash_input = f"{prompt}|{input_text}|{self.model}"
        return hashlib.sha256(hash_input.encode()).hexdigest()[:32]

    def call(
        self,
        prompt: str,
        input_text: str = None,
        system_prompt: str = None,
        temperature: float = 0.7,
        max_tokens: int = 4000
    ) -> Dict[str, Any]:
        """
        Вызвать DeepSeek API

        Args:
            prompt: Основной промпт
            input_text: Дополнительный текст на входе
            system_prompt: Системный промпт
            temperature: Температура генерации
            max_tokens: Максимальное количество токенов

        Returns:
            Словарь с результатом: {text, tokens_used, cost, duration}
        """
        if not self.api_key:
            raise ValueError("DEEPSEEK_API_KEY не установлен")

        prompt_hash = self._calculate_prompt_hash(prompt, input_text)

        # Проверить кэш
        cached = self._get_cached_call(prompt_hash)
        if cached:
            return cached

        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        if input_text:
            messages.append({"role": "user", "content": f"\n\nДополнительные данные:\n{input_text}"})

        start_time = time.time()
        try:
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": self.model,
                    "messages": messages,
                    "temperature": temperature,
                    "max_tokens": max_tokens
                },
                timeout=60
            )
            response.raise_for_status()
            data = response.json()

            duration = int((time.time() - start_time) * 1000)
            tokens_used = data.get("usage", {}).get("total_tokens", 0)

            # Расчёт стоимости (примерный, для deepseek-chat)
            cost = tokens_used * 0.00014 / 1000  # ~$0.14 за 1M токенов

            result = {
                "text": data["choices"][0]["message"]["content"],
                "tokens_used": tokens_used,
                "cost": cost,
                "duration_ms": duration,
                "prompt_hash": prompt_hash
            }

            # Сохранить в кэш
            self._save_cached_call(prompt_hash, result)

            return result

        except requests.exceptions.RequestException as e:
            duration = int((time.time() - start_time) * 1000)
            raise Exception(f"Ошибка DeepSeek API: {str(e)} (длительность: {duration}ms)")

    def _get_cached_call(self, prompt_hash: str) -> Optional[Dict]:
        """Получить кэшированный результат из БД"""
        try:
            import psycopg
            from dotenv import load_dotenv

            load_dotenv()

            DATABASE_URL = (
                f"postgresql://{os.getenv('POSTGRES_USER')}:{os.getenv('POSTGRES_PASSWORD')}"
                f"@{os.getenv('POSTGRES_HOST')}:{os.getenv('POSTGRES_PORT')}/{os.getenv('POSTGRES_DB')}"
            )

            with psycopg.connect(DATABASE_URL, row_factory=dict_row) as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        "SELECT output_text, tokens_used, cost FROM llm_calls WHERE prompt_hash = %s AND status = 'success' LIMIT 1",
                        (prompt_hash,)
                    )
                    row = cur.fetchone()
                    if row:
                        return {
                            "text": row["output_text"],
                            "tokens_used": row["tokens_used"],
                            "cost": row["cost"],
                            "duration_ms": 0,
                            "prompt_hash": prompt_hash
                        }
        except Exception as e:
            print(f"Предупреждение: не удалось проверить кэш: {e}")

        return None

    def _save_cached_call(self, prompt_hash: str, result: Dict):
        """Сохранить результат в кэш"""
        try:
            import psycopg
            from dotenv import load_dotenv

            load_dotenv()

            DATABASE_URL = (
                f"postgresql://{os.getenv('POSTGRES_USER')}:{os.getenv('POSTGRES_PASSWORD')}"
                f"@{os.getenv('POSTGRES_HOST')}:{os.getenv('POSTGRES_PORT')}/{os.getenv('POSTGRES_DB')}"
            )

            with psycopg.connect(DATABASE_URL, row_factory=dict_row) as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        """INSERT INTO llm_calls (provider, model, prompt_hash, input_text, output_text, tokens_used, cost, duration_seconds, status, created_at)
                           VALUES (%s, %s, %s, %s, %s, %s, %s, %s, 'success', NOW())
                           ON CONFLICT (prompt_hash) DO NOTHING""",
                        (
                            "deepseek", self.model, prompt_hash, None, result["text"],
                            result["tokens_used"], result["cost"], result["duration_ms"] / 1000
                        )
                    )
                    conn.commit()
        except Exception as e:
            print(f"Предупреждение: не удалось сохранить в кэш: {e}")
