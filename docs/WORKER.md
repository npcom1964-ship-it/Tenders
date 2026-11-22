# Worker и очередь задач

## Описание

Система обработки задач АНТЕЙ использует очередь задач для асинхронной обработки документов.

## Структура

```
src/worker/
├── __init__.py
└── job_queue.py      # Очередь задач и обработчики

scripts/
├── worker.py          # Главный worker процесс
├── run_worker.py      # Запуск worker
└── test_worker.py     # Тестирование
```

## Типы задач

| Тип | Описание |
|-----|----------|
| `validate` | Валидация пакета |
| `extract` | Извлечение данных из документов |
| `ocr` | Распознавание текста со сканов |
| `chunk` | Разбивка на фрагменты |
| `embed` | Создание эмбеддингов |
| `analyze` | Анализ с помощью LLM |
| `price` | Расчёт цены и маржи |
| `report` | Генерация отчёта |
| `notify` | Уведомления |

## Запуск

### 1. Запустить PostgreSQL

```bash
docker-compose up -d
```

### 2. Создать таблицу jobs

```bash
python -m db.migrations 002_add_jobs_table.sql
```

### 3. Запустить worker в демоне

```bash
python scripts/run_worker.py --daemon
```

### 4. Запустить worker в режиме обработки одной задачи

```bash
python scripts/run_worker.py --once
```

### 5. Запустить worker интерактивно

```bash
python scripts/run_worker.py
```

## API эндпоинты

### Создать задачу

```bash
POST /api/jobs
Content-Type: application/x-www-form-urlencoded

job_type=analyze&batch_id=xxx
```

### Список задач

```bash
GET /api/jobs?status=pending&job_type=analyze
```

### Статус задачи

```bash
GET /api/jobs/{job_id}
```

## Тестирование

```bash
python scripts/test_worker.py
```

## Статусы задач

- `pending` - Ожидает выполнения
- `running` - Выполняется
- `completed` - Успешно завершена
- `failed` - Ошибка при выполнении

## Приоритеты

Приоритет от 0 до 10 (чем выше, тем быстрее выполняется). Задачи с более высоким приоритетом обрабатываются первыми.

## Механизм обработки

1. Worker получает задачу из очереди с помощью `FOR UPDATE SKIP LOCKED`
2. Обновляет статус на `running`
3. Выполняет обработку в зависимости от типа задачи
4. Сохраняет результат или ошибку
5. Обновляет статус на `completed` или `failed`

## Перезапуск при ошибках

Задача автоматически перезапускается до `max_attempts` раз (по умолчанию 3).
