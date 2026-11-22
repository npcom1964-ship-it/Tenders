#!/usr/bin/env python3
"""
Тестирование анализаторов
"""

import sys
from pathlib import Path

# Добавить src в путь
sys.path.insert(0, str(Path(__file__).parent.parent))


def test_analyzer():
    """Тестирование анализаторов"""
    print("=" * 60)
    print("Тестирование анализаторов АНТЕЙ")
    print("=" * 60)

    from src.analyzer.manager import AnalyzerManager

    manager = AnalyzerManager()

    # Получить все модули
    print("\nМодули анализа:")
    for module_info in manager.get_all_modules():
        print(f"  - {module_info['name']}: {module_info['description']}")
        print(f"    Модули: {', '.join(module_info['modules'])}")

    # Контекст для анализа
    context = {
        'procurement_number': '0740300000126001277',
        'nmck': '5 000 000 ₽',
        'deadline': '30 дней',
        'delivery_location': 'Россия',
        'delivery_term': '30 дней после подписания'
    }

    # Проанализировать все модули
    print("\nАнализ всех модулей:")
    results = manager.analyze_all(context)

    for module_name, result in results.items():
        print(f"\n  📦 {module_name}:")
        print(f"     Успех: {result.success}")
        print(f"     Краткое: {result.summary}")

        print(f"     Факты ({len(result.findings)}):")
        for finding in result.findings:
            print(f"       - [{finding.level}] {finding.title}")

        if result.risks:
            print(f"     Риски ({len(result.risks)}):")
            for risk in result.risks:
                print(f"       - [{risk.level}] {risk.title}")

        if result.contradictions:
            print(f"     Противоречия ({len(result.contradictions)}):")
            for contradiction in result.contradictions:
                print(f"       - [{contradiction.level}] {contradiction.title}")

    # Проанализировать конкретный модуль
    print("\n\nАнализ конкретного модуля (IntakeModule):")
    intake_result = manager.analyze_module('IntakeModule', context)

    if intake_result:
        print(f"  Успех: {intake_result.success}")
        print(f"  Краткое: {intake_result.summary}")
        print(f"  Факты:")
        for finding in intake_result.findings:
            print(f"    - {finding.title}: {finding.description}")

    print("\n" + "=" * 60)
    print("✅ Тестирование завершено!")
    print("=" * 60)


if __name__ == "__main__":
    test_analyzer()
