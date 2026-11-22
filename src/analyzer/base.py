"""
Базовый класс для анализаторов
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Any
from dataclasses import dataclass


@dataclass
class Finding:
    """Найденный факт"""
    type: str  # 'fact', 'risk', 'contradiction'
    level: str  # 'suggested', 'verified', 'confirmed'
    module: str  # модуль анализа
    title: str
    description: str = None
    source_document_id: str = None
    source_page_number: int = None
    source_quote: str = None
    verified: bool = False
    metadata: Dict = None


@dataclass
class AnalysisResult:
    """Результат анализа"""
    findings: List[Finding]
    risks: List[Finding]
    contradictions: List[Finding]
    summary: str
    success: bool
    error: Optional[str] = None


class AnalysisModule(ABC):
    """Базовый класс модуля анализа"""

    @abstractmethod
    def analyze(self, context: Dict[str, Any]) -> AnalysisResult:
        """Выполнить анализ"""
        pass

    @abstractmethod
    def get_name(self) -> str:
        """Получить имя модуля"""
        pass

    @abstractmethod
    def get_description(self) -> str:
        """Получить описание модуля"""
        pass

    @abstractmethod
    def get_modules(self) -> List[str]:
        """Получить список модулей"""
        pass


class BaseAnalysisModule(AnalysisModule):
    """Базовый модуль анализа"""

    def __init__(self):
        self.modules = []

    def get_name(self) -> str:
        return self.__class__.__name__

    def get_description(self) -> str:
        return f"Модуль {self.get_name()} для анализа"

    def get_modules(self) -> List[str]:
        return self.modules

    def add_module(self, module_name: str):
        """Добавить модуль анализа"""
        if module_name not in self.modules:
            self.modules.append(module_name)


class BaseAnalysisModule(AnalysisModule):
    """Базовый модуль анализа"""

    def __init__(self):
        self.modules = []

    def get_name(self) -> str:
        return self.__class__.__name__

    def get_description(self) -> str:
        return f"Модуль {self.get_name()} для анализа"

    def get_modules(self) -> List[str]:
        return self.modules

    def add_module(self, module_name: str):
        """Добавить модуль анализа"""
        if module_name not in self.modules:
            self.modules.append(module_name)
