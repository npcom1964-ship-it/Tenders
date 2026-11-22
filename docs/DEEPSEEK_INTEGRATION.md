# Интеграция DeepSeek API

## Описание

Интеграция DeepSeek API для анализа тендерной документации через LLM.

## Реализовано

### 1. Модули анализа с DeepSeek

**IntakeModule** (приём заявок):
- Анализирует НМЦК, сроки, требования
- Находит факты и риски
- Возвращает JSON с findings

**PriceModule** (цена):
- Анализирует цены (НМЦК, предельные цены)
- Проверяет соотношение цен
- Выявляет риски завышения/занижения

**LogisticsModule** (логистика):
- Анализирует географию поставки
- Проверяет сроки поставки
- Изучает способ доставки

### 2. Worker интеграция

Worker теперь:
- Вызывает анализаторы через AnalyzerManager
- Сохраняет findings в БД (table: findings)
- Создаёт записи в processing_runs
- Возвращает результаты в формате JSON

### 3. Кэширование вызовов

DeepSeek клиент автоматически:
- Кэширует результаты запросов в БД
- Проверяет кэш перед каждым запросом
- Сохраняет tokens_used и cost

## Использование

### Пример вызова

```python
from src.analyzer.manager import AnalyzerManager

manager = AnalyzerManager()

context = {
    'procurement_number': '0740300000126001277',
    'nmck': '5 000 000 ₽',
    'deadline': '30 дней',
    'location': 'Россия',
    'delivery_term': '30 дней после подписания'
}

# Проанализировать все модули
results = manager.analyze_all(context)

# Просмотреть результаты
for module_name, result in results.items():
    print(f"{module_name}: {len(result.findings)} findings")
```

### Контекст для анализа

Анализаторы принимают контекст в формате словаря:

```python
context = {
    'procurement_number': 'Номер закупки',
    'nmck': 'Начальная максимальная цена',
    'deadline': 'Срок подачи заявок',
    'requirements': 'Требования к участникам',
    'location': 'География поставки',
    'delivery_term': 'Срок поставки',
    'delivery_method': 'Способ доставки',
    'tax_rate': 'Ставка НДС'
}
```

## Тестирование

### Тест с моком (без API)

```bash
python scripts/test_analyzer_deepseek_mock.py
```

### Тест с реальным DeepSeek API

```bash
python scripts/test_deepseek_integration.py
```

## Настройка API ключа

В файле `.env`:

```env
DEEPSEEK_API_KEY=sk-your-api-key-here
DEEPSEEK_MODEL=deepseek-chat
```

## Формат результатов

### Finding объект

```python
@dataclass
class Finding:
    type: str          # 'fact', 'risk', 'contradiction'
    level: str         # 'suggested', 'verified', 'confirmed'
    module: str        # 'intake', 'price', 'logistics'
    title: str         # заголовок
    description: str   # описание
    source_quote: str  # цитата из документа
    verified: bool     # подтверждена ли
```

### JSON формат (от LLM)

```json
{
    "summary": "краткое описание",
    "findings": [
        {
            "type": "fact",
            "level": "verified",
            "title": "Найденный факт",
            "description": "Описание",
            "source_quote": "Цитата"
        }
    ]
}
```

## Структура БД

### findings

```sql
CREATE TABLE findings (
    id UUID PRIMARY KEY,
    processing_run_id UUID REFERENCES processing_runs(id),
    finding_type TEXT,      -- 'fact', 'risk', 'contradiction'
    module TEXT,            -- 'intake', 'price', 'logistics'
    level TEXT,             -- 'suggested', 'verified', 'confirmed'
    title TEXT,
    description TEXT,
    source_document_id UUID,
    source_page_number INTEGER,
    source_quote TEXT,
    verified BOOLEAN,
    created_at TIMESTAMPTZ
);
```

### llm_calls

```sql
CREATE TABLE llm_calls (
    id UUID PRIMARY KEY,
    provider TEXT,          -- 'deepseek'
    model TEXT,             -- 'deepseek-chat'
    prompt_hash TEXT UNIQUE,
    input_text TEXT,
    output_text TEXT,
    tokens_used INTEGER,
    cost FLOAT,
    duration_seconds INTEGER,
    status TEXT,            -- 'success', 'failed'
    error_message TEXT,
    created_at TIMESTAMPTZ
);
```

## Стоимость

Стоимость вызова DeepSeek API:
- ~$0.14 за 1M токенов
- Средний запрос: 500-1000 токенов
- Стоимость: ~$0.0001-0.0002 за запрос

## Следующие шаги

- [ ] Добавить больше модулей анализа
- [ ] Интегрировать с реальными документами
- [ ] Улучшить форматирование вывода
- [ ] Добавить логирование
- [ ] Оптимизировать промпты для лучшего качества
