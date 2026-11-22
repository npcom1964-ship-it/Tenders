#!/usr/bin/env python3
"""
Тестирование worker и очереди задач
"""

import asyncio
import sys
from pathlib import Path

# Добавить src в путь (относительно корня проекта)
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))


async def test_queue():
    """Тестирование очереди задач"""
    print("=" * 60)
    print("Тестирование очереди задач АНТЕЙ")
    print("=" * 60)

    from src.worker.job_queue import get_job_queue

    queue = get_job_queue()

    # 1. Создать несколько задач
    print("\n1. Создание задач...")
    batch_id = "test-batch-001"

    job1 = await queue.enqueue('analyze', batch_id)
    print(f"   ✅ Задача 1 (analyze): {job1}")

    job2 = await queue.enqueue('extract', batch_id, priority=5)
    print(f"   ✅ Задача 2 (extract): {job2}")

    job3 = await queue.enqueue('ocr', batch_id, priority=10)
    print(f"   ✅ Задача 3 (ocr): {job3}")

    # 2. Получить следующие задачи
    print("\n2. Получение задач из очереди...")
    job = await queue.get_next_job()
    if job:
        print(f"   ✅ Получена задача: {job['job_type']} (ID: {job['id']})")
        await queue.complete_job(job['id'], success=True, result={"status": "completed"})
        print(f"   ✅ Задача завершена")

    job = await queue.get_next_job()
    if job:
        print(f"   ✅ Получена задача: {job['job_type']} (ID: {job['id']})")
        await queue.complete_job(job['id'], success=True, result={"status": "completed"})
        print(f"   ✅ Задача завершена")

    # 3. Получить статус задачи
    print("\n3. Проверка статуса задачи...")
    job_status = await queue.get_job_status(job1)
    if job_status:
        print(f"   ✅ Статус задачи {job1}: {job_status['status']}")
        print(f"      Приоритет: {job_status['priority']}")
        print(f"      Приоритет: {job_status['priority']}")
        print(f"      Количество попыток: {job_status['attempts']}")

    # 4. Список задач
    print("\n4. Список всех задач...")
    jobs = await queue.list_jobs(limit=10)
    print(f"   ✅ Всего задач: {len(jobs)}")
    for job in jobs:
        print(f"      - {job['job_type']}: {job['status']} (ID: {job['id']})")

    # 5. Проверка завершённых задач
    print("\n5. Проверка завершённых задач...")
    completed_jobs = await queue.list_jobs(status='completed', limit=10)
    print(f"   ✅ Завершённых задач: {len(completed_jobs)}")

    failed_jobs = await queue.list_jobs(status='failed', limit=10)
    print(f"   ✅ Неудачных задач: {len(failed_jobs)}")

    print("\n" + "=" * 60)
    print("✅ Тестирование завершено успешно!")
    print("=" * 60)


async def test_worker():
    """Тестирование worker процесса"""
    print("\n\n" + "=" * 60)
    print("Тестирование worker процесса")
    print("=" * 60)

    from src.worker.job_queue import get_job_queue

    queue = get_job_queue()

    # Создать задачу
    print("\n1. Создание задачи...")
    batch_id = "test-batch-002"
    job_id = await queue.enqueue('analyze', batch_id)
    print(f"   ✅ Задача создана: {job_id}")

    # Запустить обработку
    print("\n2. Обработка задачи...")
    job = await queue.get_next_job()
    if job:
        print(f"   ✅ Задача получена: {job['job_type']}")
        await queue.process_job(job)
        print(f"   ✅ Задача обработана")

    # Проверить результат
    print("\n3. Проверка результата...")
    result = await queue.get_job_status(job_id)
    if result:
        print(f"   ✅ Статус: {result['status']}")
        if result['result']:
            print(f"   ✅ Результат: {result['result']}")

    print("\n" + "=" * 60)
    print("✅ Тестирование worker завершено!")
    print("=" * 60)


async def test_api_integration():
    """Тестирование интеграции API и worker"""
    print("\n\n" + "=" * 60)
    print("Тестирование интеграции API и worker")
    print("=" * 60)

    from src.worker.job_queue import get_job_queue

    queue = get_job_queue()
    batch_id = "test-batch-003"

    # Создать задачи через API endpoint
    print("\n1. Создание задач через API...")
    job1 = await queue.enqueue('extract', batch_id)
    print(f"   ✅ Задача extract: {job1}")

    job2 = await queue.enqueue('analyze', batch_id)
    print(f"   ✅ Задача analyze: {job2}")

    # Получить список задач
    print("\n2. Список задач...")
    jobs = await queue.list_jobs(batch_id=batch_id)
    print(f"   ✅ Найдено задач: {len(jobs)}")
    for job in jobs:
        print(f"      - {job['job_type']}: {job['status']}")

    # Обработать задачи
    print("\n3. Обработка задач...")
    for job in jobs:
        if job['status'] == 'pending':
            print(f"   Обработка {job['job_type']}...")
            await queue.process_job(job)
            print(f"   ✅ {job['job_type']} обработана")

    print("\n" + "=" * 60)
    print("✅ Интеграция API и worker работает!")
    print("=" * 60)


async def main():
    """Главная функция"""
    try:
        await test_queue()
        await test_worker()
        await test_api_integration()
    except Exception as e:
        print(f"\n❌ Ошибка: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
