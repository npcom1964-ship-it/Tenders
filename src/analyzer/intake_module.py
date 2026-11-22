"""
Модуль анализа приёма заявок
"""

from typing import Dict, List, Any
from .base import AnalysisModule, Finding, AnalysisResult, BaseAnalysisModule
from src.utils.deepseek import DeepSeekClient


class IntakeModule(BaseAnalysisModule):
    """Модуль анализа приёма заявок"""

    def __init__(self):
        super().__init__()
        self.modules = ['intake']
        self.deepseek = DeepSeekClient()

    def analyze(self, context: Dict[str, Any]) -> AnalysisResult:
        """Проанализировать приём заявок через LLM"""
        try:
            # Сформировать контекст для LLM
            text = self._format_context(context)

            system_prompt = """Ты - эксперт по тендерам и закупкам. Проанализируй информацию о тендере и найди:
1. Ключевые факты (цены, сроки, требования)
2. Риски (короткие сроки, сложные требования)
3. Важные условия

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

            prompt = f"""Проанализируй тендерную документацию:

{text}

Найди все значимые факты и риски."""

            # Вызвать LLM
            response = self.deepseek.call(
                prompt=prompt,
                system_prompt=system_prompt,
                temperature=0.7,
                max_tokens=2000
            )

            # Парсировать результаты
            import json
            result = json.loads(response['output_text'])

            # Преобразовать в Finding объекты
            findings = []
            for item in result.get('findings', []):
                finding = Finding(
                    type=item['type'],
                    level=item['level'],
                    module='intake',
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
                summary=result.get('summary', 'Анализ завершён'),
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
        lines.append(f"НМЦК: {context.get('nmck', 'Не указан')}")

        if 'deadline' in context:
            lines.append(f"Срок подачи заявок: {context['deadline']}")

        if 'requirements' in context:
            lines.append(f"Требования: {context['requirements']}")

        if 'location' in context:
            lines.append(f"Локация: {context['location']}")

        return '\n'.join(lines)
