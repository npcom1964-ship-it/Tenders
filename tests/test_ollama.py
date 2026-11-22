"""
Тестирование модуля Ollama
"""

from src.utils.ollama import OllamaClient


def test_ollama_connection():
    """Проверить подключение к Ollama"""
    print("Проверка подключения к Ollama...")

    client = OllamaClient()

    if not client.check_connection():
        print("❌ Ollama не запущена")
        print("Установите Ollama: https://ollama.com/")
        print("Запустите: ollama serve")
        return False

    print("✅ Ollama подключена")

    # Список моделей
    models = client.list_models()
    if models:
        print(f"Доступные модели: {', '.join(models)}")
    else:
        print("Модели не найдены")

    # Пример векторизации
    print("\nТестирование векторизации...")
    try:
        embedding = client.get_embedding("Тестовый текст", model="bge-m3")
        print(f"✅ Вектор размером: {len(embedding)}")
        print(f"   Первые 5 значений: {embedding[:5]}")
    except Exception as e:
        print(f"❌ Ошибка при векторизации: {e}")
        return False

    return True


if __name__ == "__main__":
    print("=" * 60)
    print("Тестирование Ollama")
    print("=" * 60)

    success = test_ollama_connection()

    print("\n" + "=" * 60)
    if success:
        print("✅ Все тесты пройдены")
    else:
        print("⚠️  Некоторые тесты не пройдены")
    print("=" * 60)
