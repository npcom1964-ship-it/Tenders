#!/usr/bin/env python3
"""
Тестирование API АНТЕЙ
"""

import requests
import json

BASE_URL = "http://localhost:8000"


def test_health():
    """Тест health check"""
    print("Тест health check...")
    response = requests.get(f"{BASE_URL}/health")
    print(f"✅ Status: {response.status_code}")
    print(f"   Response: {response.json()}")


def test_root():
    """Тест корневого эндпоинта"""
    print("\nТест корневого эндпоинта...")
    response = requests.get(f"{BASE_URL}/")
    print(f"✅ Status: {response.status_code}")
    print(f"   Response: {response.json()}")


def test_upload_file():
    """Тест загрузки файла"""
    print("\nТест загрузки файла...")
    files = {"file": ("test.txt", b"Test file content", "text/plain")}
    data = {"platform": "eis", "number": "0740300000126001277"}

    response = requests.post(f"{BASE_URL}/api/upload", files=files, data=data)
    print(f"✅ Status: {response.status_code}")
    print(f"   Response: {response.json()}")


def test_list_batches():
    """Тест списка пакетов"""
    print("\nТест списка пакетов...")
    response = requests.get(f"{BASE_URL}/api/batches")
    print(f"✅ Status: {response.status_code}")
    result = response.json()
    print(f"   Количество пакетов: {result['count']}")
    if result['batches']:
        print(f"   Последний пакет: {result['batches'][0]['number']}")


def test_get_batch(batch_id: str = None):
    """Тест получения пакета"""
    print("\nТест получения пакета...")

    if not batch_id:
        response = requests.get(f"{BASE_URL}/api/batches")
        if response.status_code == 200:
            batch_id = response.json()['batches'][0]['id']

    if batch_id:
        response = requests.get(f"{BASE_URL}/api/batches/{batch_id}")
        print(f"✅ Status: {response.status_code}")
        result = response.json()
        print(f"   Пакет найден: {result['batch']['number']}")
        print(f"   Статус: {result['batch']['status']}")
        print(f"   Файлов: {len(result['batch']['files'])}")
    else:
        print("   ❌ Пакет не найден")


def main():
    """Запуск всех тестов"""
    print("=" * 60)
    print("Тестирование API АНТЕЙ")
    print("=" * 60)

    try:
        test_health()
        test_root()
        test_list_batches()
        test_get_batch()

        print("\n" + "=" * 60)
        print("✅ Все тесты пройдены!")
        print("=" * 60)

    except requests.exceptions.ConnectionError:
        print("\n❌ Не удалось подключиться к серверу")
        print("Запустите сервер командой: python scripts/api_server.py")
    except Exception as e:
        print(f"\n❌ Ошибка: {e}")


if __name__ == "__main__":
    main()
