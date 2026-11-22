"""
Извлечение текста из DOCX файлов
"""

from typing import Dict, List, Optional
from pathlib import Path
from docx import Document

from .base import DocumentExtractor, PageData, ExtractResult


class DOCXExtractor(DocumentExtractor):
    """Экстрактор для DOCX файлов"""

    def __init__(self):
        self.supported_formats = ['docx']

    def extract(self, file_path: str) -> ExtractResult:
        """Извлечь текст из DOCX файла"""
        try:
            doc = Document(file_path)

            pages = []
            current_page_text = []

            for para in doc.paragraphs:
                text = para.text.strip()
                if text:
                    current_page_text.append(text)

                    # Разбивка на страницы по заголовкам (пример)
                    if para.style.name.startswith('Heading'):
                        if current_page_text:
                            pages.append(PageData(
                                page_number=len(pages) + 1,
                                text='\n'.join(current_page_text)
                            ))
                            current_page_text = []

            # Добавить последнюю страницу
            if current_page_text:
                pages.append(PageData(
                    page_number=len(pages) + 1,
                    text='\n'.join(current_page_text)
                ))

            # Извлечь таблицы
            tables = []
            for i, table in enumerate(doc.tables):
                table_data = []
                for row in table.rows:
                    row_data = [cell.text.strip() for cell in row.cells]
                    table_data.append(row_data)
                tables.append({
                    'table_number': i + 1,
                    'data': table_data,
                    'rows': len(table_data),
                    'columns': len(table_data[0]) if table_data else 0
                })

            return ExtractResult(
                pages=pages,
                tables=tables,
                images=[],
                total_pages=len(pages),
                success=True
            )

        except Exception as e:
            return ExtractResult(
                pages=[],
                tables=[],
                images=[],
                total_pages=0,
                success=False,
                error=str(e)
            )
