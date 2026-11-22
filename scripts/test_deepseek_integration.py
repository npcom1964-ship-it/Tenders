#!/usr/bin/env python3
"""
Тестирование интеграции DeepSeek API с модулями анализа
"""

import sys
from pathlib import Path

# Добавить src в путь
sys.path.insert(0, str(Path(__file__).parent.parent))


async def test_deepseek_analyzer():
    """Тестирование анализаторов с DeepSeek API"""
    print("=" * 60)
    print("Тестирование DeepSeek интеграции")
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
    print("\nЗапуск анализа через DeepSeek API...")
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


async def test_single_module():
    """Тестирование одного модуля"""
    print("\n\n" + "=" * 60)
    print("Тестирование IntakeModule отдельно")
    print("=" * 60)

    from src.analyzer.manager import AnalyzerManager

    manager = AnalyzerManager()

    context = {
        'procurement_number': '0740300000126001277',
        'nmck': '5 000 000 ₽',
        'deadline': '30 дней',
        'requirements': 'Опыт работы от 3 лет, наличие лицензий'
    }

    result = manager.analyze_module('IntakeModule', context)

    if result:
        print(f"Успех: {result.success}")
        print(f"Краткое: {result.summary}")
        print(f"Факты: {len(result.findings)}")

        for finding in result.findings:
            print(f"\n  [{finding.level}] {finding.title}")
            print(f"    {finding.description}")
            print(f"    {finding.source_quote}")


if __name__ == "__main__":
    import asyncio

    try:
        asyncio.run(test_deepseek_analyzer())
        asyncio.run(test_single_module())
    except Exception as e:
        print(f"\n❌ Ошибка: {e}")
        import traceback
        traceback.print_exc()
