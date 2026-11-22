"""
Базовый класс для экстракторов документов
"""

from typing import Dict, List, Optional
from dataclasses import dataclass


@dataclass
class PageData:
    """Данные о странице документа"""
    page_number: int
    text: str
    images: List[Dict] = None
    tables: List[Dict] = None
    metadata: Dict = None


@dataclass
class ExtractResult:
    """Результат извлечения"""
    pages: List[PageData]
    tables: List[Dict]
    images: List[Dict]
    total_pages: int
    success: bool
    error: Optional[str] = None


class DocumentExtractor:
    """Базовый класс экстрактора"""

    def extract(self, file_path: str) -> ExtractResult:
        """Извлечь данные из документа"""
        raise NotImplementedError("Subclasses must implement extract()")

    def get_supported_formats(self) -> List[str]:
        """Получить поддерживаемые форматы"""
        return getattr(self, 'supported_formats', [])

    def is_supported(self, file_path: str) -> bool:
        """Проверить поддерживается ли формат"""
        ext = file_path.lower().split('.')[-1]
        return ext in self.get_supported_formats()

    def validate_file(self, file_path: str) -> bool:
        """Проверить существование файла"""
        import os
        return os.path.exists(file_path) and os.path.isfile(file_path)
