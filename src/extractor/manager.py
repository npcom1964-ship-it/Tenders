"""
Менеджер экстракторов
"""

from typing import Optional, List
from pathlib import Path

from .base import DocumentExtractor, ExtractResult
from .docx_extractor import DOCXExtractor
from .pdf_extractor import PDFExtractor
from .xlsx_extractor import XLSXExtractor


class ExtractorManager:
    """Менеджер для работы с экстракторами"""

    def __init__(self):
        self.extractors = [
            DOCXExtractor(),
            PDFExtractor(),
            XLSXExtractor()
        ]

    def get_extractor(self, file_path: str) -> Optional[DocumentExtractor]:
        """Получить подходящий экстрактор для файла"""
        for extractor in self.extractors:
            if extractor.is_supported(file_path):
                return extractor
        return None

    def extract(self, file_path: str) -> ExtractResult:
        """Извлечь данные из файла"""
        extractor = self.get_extractor(file_path)

        if not extractor:
            return ExtractResult(
                pages=[],
                tables=[],
                images=[],
                total_pages=0,
                success=False,
                error=f"Unsupported file format: {Path(file_path).suffix}"
            )

        if not extractor.validate_file(file_path):
            return ExtractResult(
                pages=[],
                tables=[],
                images=[],
                total_pages=0,
                success=False,
                error=f"File not found: {file_path}"
            )

        return extractor.extract(file_path)

    def get_supported_formats(self) -> List[str]:
        """Получить все поддерживаемые форматы"""
        formats = set()
        for extractor in self.extractors:
            formats.update(extractor.get_supported_formats())
        return sorted(list(formats))
