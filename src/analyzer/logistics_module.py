"""
Модуль анализа логистики
"""

from typing import Dict, List, Any
from .base import AnalysisModule, Finding, AnalysisResult, BaseAnalysisModule
from src.utils.deepseek import DeepSeekClient


class LogisticsModule(BaseAnalysisModule):
    """Модуль анализа логистики"""

    def __init__(self):
        super().__init__()
        self.modules = ['logistics']
        self.deepseek = DeepSeekClient()

    def analyze(self, context: Dict[str, Any]) -> AnalysisResult:
        """Проанализировать логистику через LLM"""
        try:
            text = self._format_context(context)

            system_prompt = """Ты - эксперт по логистике и поставкам. Проанализируй информацию о логистике и найди:
1. Географию поставки
2. Сроки поставки
3. Способ доставки
4. Требования к транспорту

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

            prompt = f"""Проанализируй информацию о логистике в тендере:

{text}

Найди все детали о поставках и доставке."""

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
                    module='logistics',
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
                summary=result.get('summary', 'Анализ логистики завершён'),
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

        if 'location' in context:
            lines.append(f"География поставки: {context['location']}")

        if 'delivery_term' in context:
            lines.append(f"Срок поставки: {context['delivery_term']}")

        if 'delivery_method' in context:
            lines.append(f"Способ доставки: {context['delivery_method']}")

        if 'transport_requirements' in context:
            lines.append(f"Требования к транспорту: {context['transport_requirements']}")

        return '\n'.join(lines)
