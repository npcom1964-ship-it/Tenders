# Извлечение текста из документов

## Описание

Модуль извлечения текста из документов различных форматов (DOCX, PDF, XLSX).

## Структура

```
src/extractor/
├── __init__.py
├── base.py              # Базовые классы
├── docx_extractor.py    # DOCX экстрактор
├── pdf_extractor.py     # PDF экстрактор
└── xlsx_extractor.py    # XLSX экстрактор

scripts/
└── test_extractor.py    # Тестирование
```

## Поддерживаемые форматы

- **DOCX**: Microsoft Word документы
- **PDF**: Portable Document Format
- **XLSX**: Microsoft Excel таблицы

## Использование

### Простой пример

```python
from src.extractor.manager import ExtractorManager

manager = ExtractorManager()

# Извлечь данные из файла
result = manager.extract('/path/to/document.docx')

if result.success:
    print(f"Страниц: {result.total_pages}")
    print(f"Таблиц: {len(result.tables)}")

    # Просмотр страниц
    for page in result.pages:
        print(f"Страница {page.page_number}: {len(page.text)} символов")

    # Просмотр таблиц
    for table in result.tables:
        print(f"Таблица {table['table_number']}: {table['rows']}x{table['columns']}")
else:
    print(f"Ошибка: {result.error}")
```

### Проверка формата

```python
manager = ExtractorManager()

# Проверить поддерживается ли формат
if manager.get_extractor('/path/to/file.docx'):
    print("Формат поддерживается")
else:
    print("Формат не поддерживается")
```

### Получить все поддерживаемые форматы

```python
manager = ExtractorManager()
formats = manager.get_supported_formats()
print(formats)  # ['docx', 'pdf', 'xlsx']
```

## Результат извлечения

### ExtractResult

```python
@dataclass
class ExtractResult:
    pages: List[PageData]      # Список страниц
    tables: List[Dict]         # Список таблиц
    images: List[Dict]         # Список изображений
    total_pages: int           # Общее количество страниц
    success: bool              # Успешно ли извлечение
    error: Optional[str]       # Ошибка если не успешно
```

### PageData

```python
@dataclass
class PageData:
    page_number: int           # Номер страницы
    text: str                  # Текст страницы
    images: List[Dict]         # Изображения на странице
    tables: List[Dict]         # Таблицы на странице
    metadata: Dict             # Дополнительные метаданные
```

## Формат таблицы

```python
{
    'table_number': 1,          # Номер таблицы
    'data': [                   # Данные таблицы
        ['Заголовок1', 'Заголовок2', 'Заголовок3'],
        ['Ячейка1', 'Ячейка2', 'Ячейка3'],
        ...
    ],
    'rows': 5,                  # Количество строк
    'columns': 3                # Количество столбцов
}
```

## Интеграция с worker

В worker задачу `extract` можно использовать для извлечения данных из загруженных файлов:

```python
async def _process_extract(self, job: dict):
    """Обработать задачу извлечения"""
    from src.extractor.manager import ExtractorManager

    batch_id = job['batch_id']
    document_version_id = job['document_version_id']

    # Получить файл
    # TODO: Получить file_path из document_versions

    # Извлечь данные
    manager = ExtractorManager()
    result = manager.extract(file_path)

    # Сохранить в БД
    # TODO: Сохранить pages, tables, chunks
    for page in result.pages:
        # Сохранить страницу
        pass

    await self.complete_job(job['id'], success=True, result={
        'pages_extracted': len(result.pages),
        'tables_extracted': len(result.tables),
        'chunks_created': 50
    })
```

## Тестирование

```bash
python scripts/test_extractor.py
```

## Зависимости

- `python-docx`: Обработка DOCX
- `PyMuPDF`: Обработка PDF
- `openpyxl`: Обработка XLSX
