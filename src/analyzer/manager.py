"""
Менеджер анализаторов
"""

from typing import Dict, List, Optional, Any
from .base import AnalysisModule, AnalysisResult
from .intake_module import IntakeModule
from .price_module import PriceModule
from .logistics_module import LogisticsModule


class AnalyzerManager:
    """Менеджер для работы с модулями анализа"""

    def __init__(self):
        self.modules = [
            IntakeModule(),
            PriceModule(),
            LogisticsModule()
        ]

    def get_module(self, module_name: str) -> Optional[AnalysisModule]:
        """Получить модуль по имени"""
        for module in self.modules:
            if module_name in module.get_modules():
                return module
        return None

    def analyze_all(self, context: Dict[str, Any]) -> Dict[str, AnalysisResult]:
        """Проанализировать все модули"""
        results = {}

        for module in self.modules:
            result = module.analyze(context)
            results[module.get_name()] = result

        return results

    def analyze_module(self, module_name: str, context: Dict[str, Any]) -> Optional[AnalysisResult]:
        """Проанализировать конкретный модуль"""
        module = self.get_module(module_name)

        if not module:
            return None

        return module.analyze(context)

    def get_all_modules(self) -> List[Dict[str, str]]:
        """Получить список всех модулей"""
        return [
            {
                'name': module.get_name(),
                'description': module.get_description(),
                'modules': module.get_modules()
            }
            for module in self.modules
        ]
