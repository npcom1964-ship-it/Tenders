"""
Модуль для работы с Ollama и эмбеддингами

В MVP-0 эмбеддинги необязательны, поиск строится на полнотекстовом поиске PostgreSQL.
Этот модуль подключается после MVP-0, когда определится железо.
"""

import subprocess
from typing import List
import numpy as np


class OllamaClient:
    """Клиент для работы с Ollama"""

    def __init__(self, base_url: str = "http://localhost:11434"):
        self.base_url = base_url

    def check_connection(self) -> bool:
        """Проверить подключение к Ollama"""
        try:
            result = subprocess.run(
                ["curl", "-s", f"{self.base_url}/api/tags"],
                capture_output=True,
                text=True,
                timeout=5
            )
            return result.returncode == 0
        except Exception:
            return False

    def list_models(self) -> List[str]:
        """Получить список доступных моделей"""
        try:
            result = subprocess.run(
                ["curl", "-s", f"{self.base_url}/api/tags"],
                capture_output=True,
                text=True,
                timeout=5
            )
            import json
            data = json.loads(result.stdout)
            return [model["name"] for model in data.get("models", [])]
        except Exception:
            return []

    def get_embedding(self, text: str, model: str = "bge-m3") -> np.ndarray:
        """
        Получить эмбеддинг для текста

        Args:
            text: Текст для векторизации
            model: Название модели

        Returns:
            Вектор эмбеддинга (numpy array)
        """
        try:
            import json

            payload = {
                "model": model,
                "prompt": text,
                "format": "list"
            }

            import urllib.request
            import urllib.parse

            data = urllib.parse.urlencode(payload).encode('utf-8')
            req = urllib.request.Request(f"{self.base_url}/api/embeddings", data=data)

            with urllib.request.urlopen(req, timeout=30) as response:
                data = json.loads(response.read().decode('utf-8'))
                embedding = data.get("embedding", [])
                return np.array(embedding)

        except Exception as e:
            raise Exception(f"Ошибка при получении эмбеддинга: {e}")

    def get_embeddings_batch(self, texts: List[str], model: str = "bge-m3") -> List[np.ndarray]:
        """
        Получить эмбеддинги для батча текстов

        Args:
            texts: Список текстов
            model: Название модели

        Returns:
            Список векторов эмбеддингов
        """
        return [self.get_embedding(text, model) for text in texts]

    def encode_text(self, text: str, model: str = "bge-m3") -> str:
        """
        Кодировать текст в вектор (для совместимости)

        Args:
            text: Текст
            model: Название модели

        Returns:
            Строка с вектором
        """
        embedding = self.get_embedding(text, model)
        return " ".join(map(str, embedding))

    def encode_texts_batch(self, texts: List[str], model: str = "bge-m3") -> List[str]:
        """
        Кодировать батч текстов

        Args:
            texts: Список текстов
            model: Название модели

        Returns:
            Список строк с векторами
        """
        return [self.encode_text(text, model) for text in texts]


# Singleton instance
_ollama_client = None


def get_ollama_client() -> OllamaClient:
    """Получить клиент Ollama (singleton)"""
    global _ollama_client
    if _ollama_client is None:
        _ollama_client = OllamaClient()
    return _ollama_client
