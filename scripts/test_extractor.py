#!/usr/bin/env python3
"""
Тестирование экстракторов документов
"""

import sys
from pathlib import Path

# Добавить src в путь
sys.path.insert(0, str(Path(__file__).parent.parent))


def test_extractor():
    """Тестирование экстракторов"""
    print("=" * 60)
    print("Тестирование экстракторов АНТЕЙ")
    print("=" * 60)

    from src.extractor.manager import ExtractorManager

    manager = ExtractorManager()

    print(f"\nПоддерживаемые форматы: {manager.get_supported_formats()}")

    # Протестировать с тестовым файлом
    test_file = Path(__file__).parent.parent / "tests" / "golden_set" / "procurement_001" / "card.docx"

    if test_file.exists():
        print(f"\nТестовый файл: {test_file}")
        print(f"Файл существует: {test_file.exists()}")

        result = manager.extract(str(test_file))

        print(f"\nРезультат:")
        print(f"  Успех: {result.success}")
        print(f"  Страниц: {result.total_pages}")
        print(f"  Таблиц: {len(result.tables)}")
        print(f"  Изображений: {len(result.images)}")

        if result.pages:
            print(f"\nСтраница 1 ({len(result.pages[0].text)} символов):")
            print(f"  {result.pages[0].text[:200]}...")

        if result.tables:
            print(f"\nТаблицы:")
            for table in result.tables:
                print(f"  Таблица {table['table_number']}: {table['rows']}x{table['columns']}")

    else:
        print(f"\nТестовый файл не найден: {test_file}")
        print("Создадим тестовый DOCX файл...")

        from docx import Document
        doc = Document()
        doc.add_heading('Тестовый документ АНТЕЙ', 0)
        doc.add_paragraph('Это тестовый документ для проверки экстрактора.')
        doc.add_paragraph('Таблица с данными тендера:')

        # Добавить таблицу
        table = doc.add_table(rows=5, cols=3)
        table.style = 'Table Grid'
        hdr_cells = table.rows[0].cells
        hdr_cells[0].text = 'Название'
        hdr_cells[1].text = 'Значение'
        hdr_cells[2].text = 'Комментарий'

        data = [
            ('НМЦК', '5 000 000 ₽', 'Начальная максимальная цена'),
            ('Срок проведения', '30 дней', 'Срок подачи заявок'),
            ('Площадка', 'ЕИС', 'Площадка торгов'),
            ('Статус', 'Опубликован', 'Текущий статус'),
            ('Документ', 'Положение', 'Тип документа')
        ]

        for i, (name, value, comment) in enumerate(data):
            row = table.rows[i].cells
            row[0].text = name
            row[1].text = value
            row[2].text = comment

        doc.add_paragraph('Это вторая страница с дополнительной информацией.')
        doc.save(str(test_file))

        print(f"Тестовый файл создан: {test_file}")

        # Протестировать
        result = manager.extract(str(test_file))

        print(f"\nРезультат:")
        print(f"  Успех: {result.success}")
        print(f"  Страниц: {result.total_pages}")
        print(f"  Таблиц: {len(result.tables)}")

        if result.tables:
            print(f"\nТаблица 1:")
            for row in result.tables[0]['data']:
                print(f"  {row}")


if __name__ == "__main__":
    test_extractor()
