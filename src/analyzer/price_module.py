"""
Модуль анализа цены
"""

from typing import Dict, List, Any
from .base import AnalysisModule, Finding, AnalysisResult, BaseAnalysisModule
from src.utils.deepseek import DeepSeekClient


class PriceModule(BaseAnalysisModule):
    """Модуль анализа цены"""

    def __init__(self):
        super().__init__()
        self.modules = ['price']
        self.deepseek = DeepSeekClient()

    def analyze(self, context: Dict[str, Any]) -> AnalysisResult:
        """Проанализировать цену через LLM"""
        try:
            text = self._format_context(context)

            system_prompt = """Ты - эксперт по тендерам и финансам. Проанализируй информацию о ценах и найди:
1. Все цены (НМЦК, предельные цены, НДС)
2. Соотношение цен
3. Риски завышения/занижения

Верни результат в JSON формате:
{
    "summary": "краткое описание",
    "findings": [
        {
            "type": "fact" или "risk",
            "level": "suggested" или "verified",
            "title": "заголовок",
            "description": "описание",
            "source_quote": "цитата из документа"
        }
    ]
}"""

            prompt = f"""Проанализируй информацию о ценах в тендере:

{text}

Найди все цены и проанализируй их."""

            response = self.deepseek.call(
                prompt=prompt,
                system_prompt=system_prompt,
                temperature=0.7,
                max_tokens=2000
            )

            import json
            result = json.loads(response['output_text'])

            findings = []
            for item in result.get('findings', []):
                finding = Finding(
                    type=item['type'],
                    level=item['level'],
                    module='price',
                    title=item['title'],
                    description=item.get('description', ''),
                    source_quote=item.get('source_quote', ''),
                    verified=item['level'] == 'verified'
                )
                findings.append(finding)

            return AnalysisResult(
                findings=findings,
                risks=[f for f in findings if f.type == 'risk'],
                contradictions=[],
                summary=result.get('summary', 'Анализ цены завершён'),
                success=True
            )

        except Exception as e:
            return AnalysisResult(
                findings=[],
                risks=[],
                contradictions=[],
                summary=f'Ошибка анализа: {str(e)}',
                success=False,
                error=str(e)
            )

    def _format_context(self, context: Dict[str, Any]) -> str:
        """Сформировать текстовый контекст из словаря"""
        lines = []
        lines.append(f"Номер закупки: {context.get('procurement_number', 'Не указан')}")

        if 'nmck' in context:
            lines.append(f"НМЦК: {context['nmck']}")

        if 'max_price' in context:
            lines.append(f"Максимальная цена: {context['max_price']}")

        if 'tax_rate' in context:
            lines.append(f"Ставка НДС: {context['tax_rate']}%")

        if 'budget' in context:
            lines.append(f"Бюджет: {context['budget']}")

        return '\n'.join(lines)
