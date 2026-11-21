# АНТЕЙ — система анализа тендерной документации

Версия: v3.1 MVP-0
Цель: пробный запуск анализа документов из папки обмена вручную

## Структура проекта

```
antey/
├── db/migrations/       # SQL миграции
├── src/
│   ├── api/            # FastAPI приложение
│   ├── worker/         # Worker для обработки
│   ├── models/         # Pydantic модели
│   └── utils/          # Утилиты
├── data/
│   ├── exchange/       # Папка обмена (вход)
│   ├── storage/        # Хранилище файлов
│   ├── processed/      # Принятые пакеты
│   ├── failed/         # Отклонённые пакеты
│   └── outbox/         # Выходные данные
├── docs/               # Документация
├── tests/              # Тесты
└── scripts/            # Скрипты командной строки
```

## Команды MVP-0

```bash
# Импорт пакета из папки обмена
antey import-package

# Извлечение данных из пакета
antey extract --number <номер> --platform eis

# Анализ с помощью DeepSeek
antey analyze --number <номер>

# Генерация отчёта
antey report --number <номер>
```

## Начало работы

1. Настроить `.env` с параметрами БД и DeepSeek API
2. Запустить PostgreSQL через Docker
3. Применить миграции
4. Положить пакет в папку `data/exchange/`
5. Запустить команду `antey import-package`

## Требования

- Python 3.12+
- PostgreSQL 15+
- DeepSeek API ключ
- Docker (для PostgreSQL)

## Лицензия

MIT

