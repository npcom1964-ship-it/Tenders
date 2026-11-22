#!/usr/bin/env python3
"""
Тестирование анализаторов с моком DeepSeek API
"""

import sys
from pathlib import Path

# Добавить src в путь
sys.path.insert(0, str(Path(__file__).parent.parent))


def test_analyzer_with_mock():
    """Тестирование анализаторов с моком"""
    print("=" * 60)
    print("Тестирование анализаторов (без DeepSeek API)")
    print("=" * 60)

    from src.analyzer.manager import AnalyzerManager

    manager = AnalyzerManager()

    # Контекст для анализа
    context = {
        'procurement_number': '0740300000126001277',
        'nmck': '5 000 000 ₽',
        'deadline': '30 дней',
        'requirements': 'Опыт работы от 3 лет, наличие лицензий',
        'location': 'Россия',
        'delivery_term': '30 дней после подписания контракта',
        'delivery_method': 'Доставка собственным транспортом',
        'tax_rate': '20%'
    }

    print("\nКонтекст для анализа:")
    for key, value in context.items():
        print(f"  {key}: {value}")

    # Проанализировать все модули
    print("\nЗапуск анализа...")
    results = manager.analyze_all(context)

    # Просмотр результатов
    for module_name, result in results.items():
        print(f"\n{'=' * 60}")
        print(f"📦 {module_name}")
        print(f"{'=' * 60}")
        print(f"  Успех: {result.success}")
        print(f"  Краткое: {result.summary}")
        print(f"  Факты: {len(result.findings)}")
        print(f"  Риски: {len(result.risks)}")
        print(f"  Противоречия: {len(result.contradictions)}")

        print(f"\n  Найденные находки:")
        for i, finding in enumerate(result.findings, 1):
            print(f"\n    {i}. [{finding.level}] {finding.title}")
            if finding.description:
                print(f"       {finding.description}")
            if finding.source_quote:
                print(f"       Источник: {finding.source_quote}")

    print("\n" + "=" * 60)
    print("✅ Тестирование завершено!")
    print("=" * 60)


if __name__ == "__main__":
    test_analyzer_with_mock()
