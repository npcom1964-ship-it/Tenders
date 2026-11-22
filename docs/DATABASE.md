# База данных АНТЕЙ v3.1

**Версия:** 1.0
**Дата:** 2026-11-21
**Схема:** PostgreSQL 15+

---

## Общие правила

- Схема: `antey`
- Идентификаторы: UUID
- Время: `timestamptz` (UTC)
- Деньги: `NUMERIC(18,2)`
- Логическое удаление: `deleted_at` (soft delete)

---

## Таблицы

### tenants (арендаторы)

| Колонка | Тип | Описание |
|---------|-----|----------|
| id | UUID PK | ID арендатора |
| name | TEXT NOT NULL | Название |
| slug | TEXT UNIQUE NOT NULL | Уникальный слаг |
| created_at | TIMESTAMPTZ | Создание |
| updated_at | TIMESTAMPTZ | Обновление |

**Индекс:** `slug` UNIQUE

---

### users (пользователи)

| Колонка | Тип | Описание |
|---------|-----|----------|
| id | UUID PK | ID пользователя |
| tenant_id | UUID FK | ID арендатора |
| username | TEXT UNIQUE NOT NULL | Имя пользователя |
| email | TEXT UNIQUE NOT NULL | Email |
| hashed_password | TEXT NOT NULL | Хэш пароля |
| full_name | TEXT | ФИО |
| role | TEXT NOT NULL | Роль (admin, analyst, observer) |
| is_active | BOOLEAN DEFAULT TRUE | Активен |
| created_at | TIMESTAMPTZ | Создание |
| updated_at | TIMESTAMPTZ | Обновление |

**Индексы:** `tenant_id`, `username`, `email`

**Внешний ключ:** `tenants(id)`

---

### supplier_profiles (профили поставщиков)

| Колонка | Тип | Описание |
|---------|-----|----------|
| id | UUID PK | ID профиля |
| tenant_id | UUID FK | ID арендатора |
| name | TEXT NOT NULL | Название компании |
| inn | TEXT UNIQUE | ИНН |
| kpp | TEXT | КПП |
| ogrn | TEXT | ОГРН |
| address | TEXT | Адрес |
| phone | TEXT | Телефон |
| email | TEXT | Email |
| website | TEXT | Сайт |
| okved2 | TEXT | ОКВЭД 2 |
| okved2_full | TEXT | ОКВЭД 2 (расширенный) |
| region | TEXT | Регион |
| city | TEXT | Город |
| legal_form | TEXT | Правовая форма |
| bank_name | TEXT | Название банка |
| bank_bik | TEXT | БИК банка |
| bank_account | TEXT | Расчётный счёт |
| bank_correspondent | TEXT | Корр. счёт |
| license | TEXT | Лицензии |
| sro | TEXT | СРО |
| tax_rate | NUMERIC(5,2) | Ставка НДС |
| min_order | NUMERIC(18,2) | Минимальный заказ |
| production_capacity | TEXT | Производственная мощность |
| equipment | TEXT | Оборудование |
| staff | TEXT | Кадры |
| experience_years | INTEGER | Стаж работы |
| created_at | TIMESTAMPTZ | Создание |
| updated_at | TIMESTAMPTZ | Обновление |

**Индексы:** `tenant_id`, `inn`, `ogrn`

**Внешний ключ:** `tenants(id)`

---

### customers (заказчики)

| Колонка | Тип | Описание |
|---------|-----|----------|
| id | UUID PK | ID заказчика |
| tenant_id | UUID FK | ID арендатора |
| name | TEXT NOT NULL | Название |
| inn | TEXT | ИНН |
| kpp | TEXT | КПП |
| ogrn | TEXT | ОГРН |
| address | TEXT | Адрес |
| phone | TEXT | Телефон |
| email | TEXT | Email |
| site | TEXT | Сайт |
| type | TEXT | Тип (гос, коммерческий) |
| status | TEXT | Статус |
| created_at | TIMESTAMPTZ | Создание |
| updated_at | TIMESTAMPTZ | Обновление |

**Индексы:** `tenant_id`, `inn`, `ogrn`

**Внешний ключ:** `tenants(id)`

---

### procurements (закупки)

| Колонка | Тип | Описание |
|---------|-----|----------|
| id | UUID PK | ID закупки |
| tenant_id | UUID FK | ID арендатора |
| platform | TEXT NOT NULL | Платформа (eis, komtender, tenderland) |
| number | TEXT NOT NULL | Номер закупки |
| card_hash | TEXT | Хэш карточки |
| status | TEXT NOT NULL | Статус (pending, processing, completed, failed) |
| law | TEXT | Закон (44-ФЗ, 223-ФЗ) |
| procedure | TEXT | Процедура (конкурс, аукцион, запрос котировок) |
| title | TEXT | Название |
| customer_id | UUID FK | ID заказчика |
| organizer | TEXT | Организатор |
| eis_url | TEXT | URL на ЕИС |
| nmc | NUMERIC(18,2) | НМЦК |
| currency | TEXT | Валюта |
| publish_date | DATE | Дата публикации |
| deadline | DATE | Дедлайн подачи |
| start_date | DATE | Дата начала |
| end_date | DATE | Дата окончания |
| contract_value | NUMERIC(18,2) | Стоимость контракта |
| guarantee_request | NUMERIC(18,2) | Требование обеспечения заявки |
| guarantee_contract | NUMERIC(18,2) | Требование обеспечения контракта |
| deposit_rate | NUMERIC(5,2) | Ставка обеспечения |
| anti_dumping | BOOLEAN | Антидемпинговые меры |
| procurement_type | TEXT | Тип закупки |
| source_mode | TEXT | Режим источника (api, web) |
| created_at | TIMESTAMPTZ | Создание |
| updated_at | TIMESTAMPTZ | Обновление |
| deleted_at | TIMESTAMPTZ | Удаление |

**Индексы:** `tenant_id`, `platform`, `number`, `status`

**Внешний ключ:** `tenants(id)`, `customers(id)`

---

### procurement_positions (позиции спецификации)

| Колонка | Тип | Описание |
|---------|-----|----------|
| id | UUID PK | ID позиции |
| procurement_id | UUID FK | ID закупки |
| position_number | INTEGER | Номер позиции |
| name | TEXT | Название |
| code_okpd2 | TEXT | ОКПД2 |
| code_okpd2_full | TEXT | ОКПД2 (расширенный) |
| quantity | NUMERIC(10,2) | Количество |
| unit | TEXT | Единица измерения |
| price | NUMERIC(18,2) | Цена |
| price_total | NUMERIC(18,2) | Сумма |
| description | TEXT | Описание |
| specifications | JSONB | Спецификации |
| drawings | JSONB | Чертежи |
| images | JSONB | Изображения |
| created_at | TIMESTAMPTZ | Создание |
| updated_at | TIMESTAMPTZ | Обновление |

**Индексы:** `procurement_id`, `position_number`

**Внешний ключ:** `procurements(id)`

---

### documents (документы)

| Колонка | Тип | Описание |
|---------|-----|----------|
| id | UUID PK | ID документа |
| procurement_id | UUID FK | ID закупки |
| batch_id | UUID FK | ID пакета |
| filename | TEXT NOT NULL | Имя файла |
| document_type | TEXT NOT NULL | Тип (procurement, specification, appendix) |
| file_path | TEXT NOT NULL | Путь к файлу |
| mime_type | TEXT | MIME тип |
| sha256 | TEXT | Хэш SHA-256 |
| file_size | INTEGER | Размер |
| version | INTEGER | Версия |
| status | TEXT | Статус (pending, processed, failed) |
| error_message | TEXT | Сообщение об ошибке |
| created_at | TIMESTAMPTZ | Создание |

**Индексы:** `procurement_id`, `batch_id`, `sha256`

**Внешний ключ:** `procurements(id)`, `upload_batches(id)`

---

### document_versions (версии документов)

| Колонка | Тип | Описание |
|---------|-----|----------|
| id | UUID PK | ID версии |
| document_id | UUID FK | ID документа |
| version | INTEGER NOT NULL | Версия |
| status | TEXT NOT NULL DEFAULT active | Статус (active, archived) |
| created_at | TIMESTAMPTZ | Создание |

**Уникальный ключ:** `document_id, version`

**Внешний ключ:** `documents(id)`

---

### processing_runs (запуски обработки)

| Колонка | Тип | Описание |
|---------|-----|----------|
| id | UUID PK | ID запуска |
| document_version_id | UUID FK | ID версии документа |
| status | TEXT NOT NULL DEFAULT pending | Статус (pending, started, completed, failed) |
| started_at | TIMESTAMPTZ | Начало |
| completed_at | TIMESTAMPTZ | Завершение |
| error_message | TEXT | Сообщение об ошибке |
| created_at | TIMESTAMPTZ | Создание |

**Индексы:** `document_version_id`, `status`

**Внешний ключ:** `document_versions(id)`

---

### pages (страницы документов)

| Колонка | Тип | Описание |
|---------|-----|----------|
| id | UUID PK | ID страницы |
| document_version_id | UUID FK | ID версии документа |
| page_number | INTEGER NOT NULL | Номер страницы |
| text | TEXT | Текст |
| image_path | TEXT | Путь к изображению |
| orientation | TEXT | Ориентация (portrait, landscape) |
| width | INTEGER | Ширина |
| height | INTEGER | Высота |
| created_at | TIMESTAMPTZ | Создание |

**Уникальный ключ:** `document_version_id, page_number`

**Внешний ключ:** `document_versions(id)`

---

### tables (таблицы)

| Колонка | Тип | Описание |
|---------|-----|----------|
| id | UUID PK | ID таблицы |
| document_version_id | UUID FK | ID версии документа |
| page_number | INTEGER NOT NULL | Номер страницы |
| table_index | INTEGER NOT NULL | Индекс таблицы |
| table_data | JSONB NOT NULL | Данные таблицы |
| row_count | INTEGER | Количество строк |
| column_count | INTEGER | Количество столбцов |
| created_at | TIMESTAMPTZ | Создание |

**Уникальный ключ:** `document_version_id, page_number, table_index`

**Внешний ключ:** `document_versions(id)`

---

### chunks (фрагменты текста)

| Колонка | Тип | Описание |
|---------|-----|----------|
| id | UUID PK | ID фрагмента |
| document_version_id | UUID FK | ID версии документа |
| page_number | INTEGER NOT NULL | Номер страницы |
| section | TEXT | Раздел |
| item | TEXT | Пункт |
| text | TEXT NOT NULL | Текст |
| start_offset | INTEGER | Начальное смещение |
| end_offset | INTEGER | Конечное смещение |
| embedding | VECTOR(1024) | Вектор эмбеддинга |
| created_at | TIMESTAMPTZ | Создание |

**Уникальный ключ:** `document_version_id, page_number, start_offset, end_offset`

**Внешний ключ:** `document_versions(id)`

---

### findings (найденные факты)

| Колонка | Тип | Описание |
|---------|-----|----------|
| id | UUID PK | ID факта |
| processing_run_id | UUID FK | ID запуска обработки |
| finding_type | TEXT NOT NULL | Тип (fact, interpretation, risk, contradiction, recommendation) |
| module | TEXT NOT NULL | Модуль |
| level | TEXT NOT NULL DEFAULT verified | Уровень достоверности (verified, partially_verified, unverified) |
| title | TEXT NOT NULL | Заголовок |
| description | TEXT | Описание |
| source_document_id | UUID FK | ID документа |
| source_page_number | INTEGER | Номер страницы |
| source_quote | TEXT | Цитата |
| verified | BOOLEAN DEFAULT false | Проверено программно |
| reviewed_by | UUID | Кто проверил |
| reviewed_at | TIMESTAMPTZ | Когда проверили |
| created_at | TIMESTAMPTZ | Создание |

**Индексы:** `processing_run_id`, `finding_type`, `level`, `module`

**Внешний ключ:** `processing_runs(id)`, `documents(id)`

---

### risks (риски)

| Колонка | Тип | Описание |
|---------|-----|----------|
| id | UUID PK | ID риска |
| finding_id | UUID FK | ID факта |
| category | TEXT NOT NULL | Категория (финансовые, сроки, требования и т.д.) |
| severity | TEXT NOT NULL | Серьёзность (low, medium, high, critical) |
| title | TEXT NOT NULL | Заголовок |
| description | TEXT NOT NULL | Описание |
| mitigation | TEXT | Митигация |
| probability | TEXT | Вероятность (low, medium, high) |
| impact | TEXT | Влияние (low, medium, high) |
| recommendation | TEXT | Рекомендация |
| created_at | TIMESTAMPTZ | Создание |

**Индексы:** `finding_id`, `severity`, `category`

**Внешний ключ:** `findings(id)`

---

### contradictions (противоречия)

| Колонка | Тип | Описание |
|---------|-----|----------|
| id | UUID PK | ID противоречия |
| finding_id | UUID FK | ID факта |
| value_a | TEXT NOT NULL | Значение А |
| value_b | TEXT NOT NULL | Значение Б |
| sources_a | TEXT[] | Источники А |
| sources_b | TEXT[] | Источники Б |
| contradiction_class | TEXT NOT NULL | Класс (13.1, 13.2) |
| description | TEXT | Описание |
| created_at | TIMESTAMPTZ | Создание |

**Индексы:** `finding_id`, `contradiction_class`

**Внешний ключ:** `findings(id)`

---

### price_models (модели цены)

| Колонка | Тип | Описание |
|---------|-----|----------|
| id | UUID PK | ID модели |
| version | TEXT NOT NULL | Версия модели |
| description | TEXT | Описание |
| is_active | BOOLEAN DEFAULT TRUE | Активна |
| created_at | TIMESTAMPTZ | Создание |
| updated_at | TIMESTAMPTZ | Обновление |

**Уникальный ключ:** `version`

---

### price_calculations (расчёты цены)

| Колонка | Тип | Описание |
|---------|-----|----------|
| id | UUID PK | ID расчёта |
| price_model_id | UUID FK | ID модели |
| procurement_id | UUID FK | ID закупки |
| scenario | TEXT | Сценарий (base, with_vat, without_vat) |
| input_nmc | NUMERIC(18,2) | НМЦК |
| input_price | NUMERIC(18,2) | Цена |
| output_price | NUMERIC(18,2) | Цена |
| margin_rub | NUMERIC(18,2) | Маржа в рублях |
| margin_percent | NUMERIC(10,4) | Маржа в процентах |
| vat_rate | NUMERIC(5,2) | Ставка НДС |
| vat_amount | NUMERIC(18,2) | Сумма НДС |
| deposit_amount | NUMERIC(18,2) | Обеспечение |
| calculation_date | DATE | Дата расчёта |
| created_at | TIMESTAMPTZ | Создание |

**Индексы:** `price_model_id`, `procurement_id`, `scenario`

**Внешний ключ:** `price_models(id)`, `procurements(id)`

---

### logistics_quotes (котировки логистики)

| Колонка | Тип | Описание |
|---------|-----|----------|
| id | UUID PK | ID котировки |
| procurement_id | UUID FK | ID закупки |
| carrier | TEXT | Перевозчик |
| type | TEXT | Тип цены (individual, calculator, published) |
| route | TEXT | Маршрут |
| weight | NUMERIC(10,2) | Вес |
| volume | NUMERIC(10,2) | Объём |
| distance | NUMERIC(10,2) | Расстояние |
| what_included | TEXT[] | Что включено |
| what_not_included | TEXT[] | Что не включено |
| price | NUMERIC(18,2) | Цена |
| source | TEXT | Источник |
| date | DATE | Дата |
| status | TEXT | Статус (active, expired) |
| notes | TEXT | Заметки |
| created_at | TIMESTAMPTZ | Создание |
| updated_at | TIMESTAMPTZ | Обновление |

**Индексы:** `procurement_id`, `carrier`, `status`

**Внешний ключ:** `procurements(id)`

---

### reports (отчёты)

| Колонка | Тип | Описание |
|---------|-----|----------|
| id | UUID PK | ID отчёта |
| batch_id | UUID FK | ID пакета |
| template_version | TEXT NOT NULL DEFAULT v6.6 | Версия шаблона |
| file_path | TEXT NOT NULL | Путь к файлу |
| status | TEXT NOT NULL DEFAULT draft | Статус (draft, completed, failed) |
| created_at | TIMESTAMPTZ | Создание |
| completed_at | TIMESTAMPTZ | Завершение |

**Индексы:** `batch_id`, `status`

**Внешний ключ:** `upload_batches(id)`

---

### bids (заявки)

| Колонка | Тип | Описание |
|---------|-----|----------|
| id | UUID PK | ID заявки |
| procurement_id | UUID FK | ID закупки |
| status | TEXT NOT NULL | Статус (draft, submitted, accepted, rejected, withdrawn) |
| price | NUMERIC(18,2) | Цена |
| deposit_amount | NUMERIC(18,2) | Обеспечение |
| submitted_at | TIMESTAMPTZ | Подача |
| accepted_at | TIMESTAMPTZ | Принятие |
| rejected_at | TIMESTAMPTZ | Отклонение |
| created_at | TIMESTAMPTZ | Создание |
| updated_at | TIMESTAMPTZ | Обновление |

**Индексы:** `procurement_id`, `status`

**Внешний ключ:** `procurements(id)`

---

### jobs (очередь задач)

| Колонка | Тип | Описание |
|---------|-----|----------|
| id | UUID PK | ID задачи |
| job_type | TEXT NOT NULL | Тип (validate, extract, ocr, chunk, embed, analyze, price, report, notify) |
| batch_id | UUID FK | ID пакета |
| document_version_id | UUID FK | ID версии документа |
| status | TEXT NOT NULL DEFAULT pending | Статус (pending, running, completed, failed, cancelled) |
| priority | INTEGER DEFAULT 0 | Приоритет |
| attempts | INTEGER DEFAULT 0 | Попытки |
| max_attempts | INTEGER DEFAULT 3 | Макс. попыток |
| created_at | TIMESTAMPTZ | Создание |
| started_at | TIMESTAMPTZ | Начало |
| completed_at | TIMESTAMPTZ | Завершение |
| error_message | TEXT | Сообщение об ошибке |
| worker_id | UUID | ID воркера |

**Индексы:** `batch_id`, `status`, `job_type`, `created_at`

**Внешний ключ:** `upload_batches(id)`, `document_versions(id)`

---

### llm_calls (вызовы LLM)

| Колонка | Тип | Описание |
|---------|-----|----------|
| id | UUID PK | ID вызова |
| provider | TEXT NOT NULL DEFAULT deepseek | Провайдер |
| model | TEXT NOT NULL | Модель |
| prompt_hash | TEXT NOT NULL UNIQUE | Хэш промпта |
| prompt_version | TEXT | Версия промпта |
| input_text | TEXT | Входной текст |
| output_text | TEXT | Выходной текст |
| tokens_used | INTEGER | Токенов использовано |
| cost | NUMERIC(18,8) | Стоимость |
| duration_seconds | INTEGER | Длительность (сек) |
| status | TEXT NOT NULL DEFAULT success | Статус (success, failed) |
| error_message | TEXT | Сообщение об ошибке |
| created_at | TIMESTAMPTZ | Создание |

**Индексы:** `prompt_hash`, `provider`, `model`, `created_at`

---

### notifications (уведомления)

| Колонка | Тип | Описание |
|---------|-----|----------|
| id | UUID PK | ID уведомления |
| procurement_id | UUID FK | ID закупки |
| type | TEXT NOT NULL | Тип (deadline, risk, recommendation) |
| title | TEXT NOT NULL | Заголовок |
| message | TEXT | Сообщение |
| is_read | BOOLEAN DEFAULT false | Прочитано |
| sent_at | TIMESTAMPTZ | Отправлено |
| created_at | TIMESTAMPTZ | Создание |

**Индексы:** `procurement_id`, `is_read`, `created_at`

**Внешний ключ:** `procurements(id)`

---

### bot_interactions (взаимодействия с ботом)

| Колонка | Тип | Описание |
|---------|-----|----------|
| id | UUID PK | ID взаимодействия |
| procurement_id | UUID FK | ID закупки |
| user_id | UUID | ID пользователя |
| action | TEXT NOT NULL | Действие (participate, decline, think) |
| status | TEXT NOT NULL DEFAULT pending | Статус (pending, confirmed, cancelled) |
| details | JSONB | Детали |
| created_at | TIMESTAMPTZ | Создание |
| updated_at | TIMESTAMPTZ | Обновление |

**Индексы:** `procurement_id`, `user_id`, `status`

**Внешний ключ:** `procurements(id)`, `users(id)`

---

### audit_log (аудит-лог)

| Колонка | Тип | Описание |
|---------|-----|----------|
| id | UUID PK | ID записи |
| action | TEXT NOT NULL | Действие |
| entity_type | TEXT | Тип сущности |
| entity_id | UUID | ID сущности |
| user_id | UUID | ID пользователя |
| details | JSONB | Детали |
| ip_address | TEXT | IP адрес |
| user_agent | TEXT | User Agent |
| created_at | TIMESTAMPTZ | Создание |

**Индексы:** `entity_type`, `entity_id`, `created_at`

**Внешний ключ:** `users(id)`

---

### schema_migrations (миграции схемы)

| Колонка | Тип | Описание |
|---------|-----|----------|
| id | SERIAL PK | ID миграции |
| version | TEXT NOT NULL UNIQUE | Версия |
| name | TEXT NOT NULL | Название |
| hash | TEXT NOT NULL | Хэш файла |
| applied_at | TIMESTAMPTZ | Применено |

---

## Индексы и производительность

### Основные индексы:
- `tenants(slug)` - поиск по слагу
- `procurements(platform, number)` - поиск по номеру закупки
- `procurements(tenant_id, status)` - фильтрация по арендатору и статусу
- `documents(sha256)` - поиск по хэшу файлов
- `findings(processing_run_id, finding_type)` - поиск по результатам
- `jobs(status, job_type)` - очередь задач
- `llm_calls(prompt_hash)` - кэширование

### Оптимизации:
- Векторы хранятся в формате `VECTOR(n)` для быстрого поиска
- JSONB поля индексируются для гибкого поиска
- Чтение с `row_factory=dict_row` для удобства
- Soft delete через `deleted_at`

---

## Внешние ключи

Все внешние ключи:
- `tenants(id)` - для всех сущностей по tenant_id
- `procurements(id)` - для документов, позиций, заявок
- `documents(id)` - для версий, страниц, таблиц, фрагментов
- `document_versions(id)` - для processing_runs
- `processing_runs(id)` - для findings, рисков, противоречий
- `upload_batches(id)` - для всех пакетов

---

## Доступ к данным

### Роли:
- `antey_app` - DML операции (без DDL)
- `antey_migrator` - DDL операции (миграции)

### Row Level Security (при необходимости):
```sql
ALTER TABLE procurements ENABLE ROW LEVEL SECURITY;
CREATE POLICY procurement_tenant_policy ON procurements
  FOR ALL USING (tenant_id = current_setting('app.tenant_id')::UUID);
```

---

## Резервное копирование

### Полный бэкап:
```bash
pg_dump -h localhost -U antey -d antey > antey_backup.sql
```

### Восстановление:
```bash
psql -h localhost -U antey -d antey < antey_backup.sql
```

### Бэкап только данных:
```bash
pg_dump -h localhost -U antey -d antey --data-only > antey_data.sql
```

---

## Подключение

### Строка подключения:
```
postgresql://antey:antey_password@localhost:5432/antey
```

### В Docker:
```bash
docker exec -it antey_postgres psql -U antey -d antey
```

---

## Следующие шаги

1. ✅ Создать миграции SQL
2. ✅ Реализовать репозитории
3. ✅ Добавить валидацию данных
4. ✅ Настроить индексы
5. ✅ Тестирование производительности
