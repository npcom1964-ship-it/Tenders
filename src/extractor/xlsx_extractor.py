"""
Извлечение данных из XLSX файлов
"""

from typing import Dict, List, Optional
from pathlib import Path

from .base import DocumentExtractor, PageData, ExtractResult


class XLSXExtractor(DocumentExtractor):
    """Экстрактор для XLSX файлов"""

    def __init__(self):
        self.supported_formats = ['xlsx']

    def extract(self, file_path: str) -> ExtractResult:
        """Извлечь данные из XLSX файла"""
        try:
            import openpyxl

            wb = openpyxl.load_workbook(file_path, data_only=True)

            pages = []
            tables = []

            for sheet_name in wb.sheetnames:
                sheet = wb[sheet_name]

                # Извлечь данные листа как таблицу
                table_data = []
                for row in sheet.iter_rows(values_only=True):
                    if row:  # Пропустить пустые строки
                        table_data.append(row)

                if table_data:
                    tables.append({
                        'sheet_name': sheet_name,
                        'data': table_data,
                        'rows': len(table_data),
                        'columns': len(table_data[0]) if table_data else 0
                    })

                # Добавить как страницу
                pages.append(PageData(
                    page_number=len(pages) + 1,
                    text='\n'.join([str(cell) for row in table_data for cell in row]),
                    tables=tables if len(pages) == 1 else [],
                    metadata={'sheet_name': sheet_name}
                ))

            wb.close()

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
