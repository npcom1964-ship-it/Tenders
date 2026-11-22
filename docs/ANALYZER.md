# Анализ тендерной документации

## Описание

Модули анализа тендерной документации для выявления фактов, рисков и противоречий.

## Структура

```
src/analyzer/
├── __init__.py
├── base.py              # Базовые классы
├── intake_module.py     # Модуль анализа приёма заявок
├── price_module.py      # Модуль анализа цены
├── logistics_module.py  # Модуль анализа логистики
└── manager.py           # Менеджер модулей

scripts/
└── test_analyzer.py     # Тестирование
```

## Модули анализа

### IntakeModule

Модуль анализа приёма заявок.

**Модули:**
- `intake` - анализ приёма заявок

**Пример найденных фактов:**
- НМЦК и сроки подачи
- Требования к участникам
- Информация о закупке

**Пример рисков:**
- Короткий срок подачи заявок
- Сложные требования к участникам

### PriceModule

Модуль анализа цены.

**Модули:**
- `price` - анализ цены

**Пример найденных фактов:**
- НМЦК
- Предельная цена
- Размер НДС
- Бюджетирование

### LogisticsModule

Модуль анализа логистики.

**Модули:**
- `logistics` - анализ логистики

**Пример найденных фактов:**
- География поставки
- Сроки поставки
- Способ доставки
- Требования к транспорту

## Использование

### Базовый пример

```python
from src.analyzer.manager import AnalyzerManager

manager = AnalyzerManager()

# Контекст для анализа
context = {
    'procurement_number': '0740300000126001277',
    'nmck': '5 000 000 ₽',
    'deadline': '30 дней',
    'delivery_location': 'Россия',
    'delivery_term': '30 дней после подписания'
}

# Проанализировать все модули
results = manager.analyze_all(context)

# Просмотр результатов
for module_name, result in results.items():
    print(f"{module_name}:")
    print(f"  Факты: {len(result.findings)}")
    print(f"  Риски: {len(result.risks)}")
    print(f"  Краткое: {result.summary}")
```

### Анализ конкретного модуля

```python
# Проанализировать только intake модуль
intake_result = manager.analyze_module('IntakeModule', context)

if intake_result:
    for finding in intake_result.findings:
        print(f"Факт [{finding.level}]: {finding.title}")
        print(f"  {finding.description}")
        if finding.source_quote:
            print(f"  Источник: {finding.source_quote}")
```

### Получить список модулей

```python
manager = AnalyzerManager()

modules = manager.get_all_modules()

for module in modules:
    print(f"{module['name']}: {module['description']}")
    print(f"  Модули: {', '.join(module['modules'])}")
```

## Типы находок

### Finding

```python
@dataclass
class Finding:
    type: str          # 'fact', 'risk', 'contradiction'
    level: str         # 'suggested', 'verified', 'confirmed'
    module: str        # модуль анализа
    title: str         # заголовок находки
    description: str   # описание (опционально)
    source_document_id: str  # ID документа (опционально)
    source_page_number: int  # номер страницы (опционально)
    source_quote: str  # цитата из документа (опционально)
    verified: bool     # подтверждена ли
    metadata: dict     # дополнительные метаданные
```

### Level

- `suggested` - предлагаемая находка (подтверждена пользователем)
- `verified` - подтверждённая находка (автоматически или пользователем)
- `confirmed` - подтверждённая находка (документально)

### Type

- `fact` - факт
- `risk` - риск
- `contradiction` - противоречие

## Интеграция с DeepSeek API

В будущем модули будут использовать DeepSeek API для анализа:

```python
from src.utils.deepseek import DeepSeekClient

client = DeepSeekClient()

prompt = f"""
Проанализируй тендерную документацию:
- НМЦК: {context['nmck']}
- Срок: {context['deadline']}
- Логистика: {context['delivery_location']}

Найди факты, риски и противоречия.
"""

result = client.call(
    prompt=prompt,
    system_prompt="Ты - эксперт по тендерам. Анализируй документацию и находи важные факты."
)

# Сохранить findings в БД
```

## Тестирование

```bash
python scripts/test_analyzer.py
```

## Добавление нового модуля

```python
from src.analyzer.base import AnalysisModule, Finding, AnalysisResult, BaseAnalysisModule
from typing import Dict, Any

class NewModule(BaseAnalysisModule):
    """Новый модуль анализа"""

    def __init__(self):
        super().__init__()
        self.modules = ['new_module']

    def analyze(self, context: Dict[str, Any]) -> AnalysisResult:
        """Выполнить анализ"""

        findings = [
            Finding(
                type='fact',
                level='verified',
                module='new_module',
                title='Найденный факт',
                description='Описание факта',
                source_quote='Цитата из документа',
                verified=True
            )
        ]

        return AnalysisResult(
            findings=findings,
            risks=[],
            contradictions=[],
            summary='Анализ завершён',
            success=True
        )

    def get_name(self) -> str:
        return 'NewModule'

    def get_description(self) -> str:
        return 'Описание модуля'

    def get_modules(self) -> List[str]:
        return self.modules
```

Добавить в менеджер:

```python
from .new_module import NewModule

class AnalyzerManager:
    def __init__(self):
        self.modules = [
            IntakeModule(),
            PriceModule(),
            LogisticsModule(),
            NewModule()  # Новый модуль
        ]
```
