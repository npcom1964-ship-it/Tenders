"""
Извлечение текста из PDF файлов
"""

from typing import Dict, List, Optional
from pathlib import Path

from .base import DocumentExtractor, PageData, ExtractResult


class PDFExtractor(DocumentExtractor):
    """Экстрактор для PDF файлов"""

    def __init__(self):
        self.supported_formats = ['pdf']

    def extract(self, file_path: str) -> ExtractResult:
        """Извлечь текст из PDF файла"""
        try:
            import fitz  # PyMuPDF

            doc = fitz.open(file_path)
            pages = []
            tables = []
            images = []

            for page_num, page in enumerate(doc):
                # Извлечь текст
                text = page.get_text()

                # Извлечь таблицы (упрощённо)
                table_rects = page.find_tables()
                if table_rects:
                    for table in table_rects:
                        table_data = []
                        for row in table.extract():
                            if row:
                                table_data.append(row)
                        if table_data:
                            tables.append({
                                'page_number': page_num + 1,
                                'table_number': len(tables) + 1,
                                'data': table_data
                            })

                # Извлечь изображения
                image_list = page.get_images(full=True)
                for img_info in image_list:
                    xref = img_info[0]
                    base_image = doc.extract_image(xref)
                    images.append({
                        'page_number': page_num + 1,
                        'image_xref': xref,
                        'format': base_image['ext'],
                        'width': base_image['width'],
                        'height': base_image['height']
                    })

                pages.append(PageData(
                    page_number=page_num + 1,
                    text=text,
                    images=images if page_num == 0 else [],
                    tables=tables if page_num == 0 else []
                ))

            doc.close()

            return ExtractResult(
                pages=pages,
                tables=tables,
                images=images,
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
