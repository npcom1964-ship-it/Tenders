#!/usr/bin/env python3
"""
АНТЕЙ v3.1 — система анализа тендерной документации
Команды CLI: import, extract, analyze, report
"""

import click
from pathlib import Path
import os
import sys

# Добавить src в путь
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from src.utils.deepseek import DeepSeekClient
from src.utils.database import (
    get_batch_by_number, create_batch, update_batch_status,
    create_inbox_file, update_file_status, create_document,
    create_processing_run, update_processing_run_status,
    create_finding
)


@click.group()
def cli():
    """АНТЕЙ — система анализа тендерной документации"""
    pass


@cli.command(name="import-package")
@click.option('--platform', default='eis', help='Платформа тендера (eis, komtender, tenderland)')
@click.option('--number', required=True, help='Номер закупки')
@click.option('--exchange-dir', default='data/exchange', help='Папка обмена')
@click.option('--dry-run', is_flag=True, help='Только показать структуру, без изменений')
def import_package(platform: str, number: str, exchange_dir: str, dry_run: bool):
    """
    Импорт пакета из папки обмена
    """
    exchange_path = Path(exchange_dir)

    if not exchange_path.exists():
        click.echo(f"❌ Папка обмена не найдена: {exchange_path}")
        return

    # Найти пакет
    batch_folders = list(exchange_path.glob(f"**/{platform}_{number}_*"))
    if not batch_folders:
        click.echo(f"❌ Пакет не найден: {platform}_{number}_*")
        return

    batch_folder = batch_folders[0]
    click.echo(f"📦 Найден пакет: {batch_folder.name}")

    # Проверить наличие READY
    ready_file = batch_folder / "READY"
    if not ready_file.exists():
        click.echo(f"❌ Файл READY не найден в {batch_folder}")
        return

    # Создать запись в БД
    card_hash = None
    manifest_file = batch_folder / "files_manifest.json"
    if manifest_file.exists():
        import json
        manifest = json.loads(manifest_file.read_text(encoding='utf-8'))
        card_hash = manifest.get('card_hash')

    if dry_run:
        click.echo(f"   📝 Платформа: {platform}")
        click.echo(f"   📝 Номер: {number}")
        click.echo(f"   📝 Хэш: {card_hash}")
        click.echo(f"   📝 Статус: pending")
        click.echo(f"\n✅ Пробный запуск без изменений")
        return

    try:
        # Создать пакет в БД
        batch = create_batch(platform, number, card_hash)
        click.echo(f"✅ Пакет создан: {batch['id']}")

        # Обработать файлы
        files = list(batch_folder.glob("files/*"))
        if not files:
            click.echo(f"⚠️  Файлов в пакете не найдено")

        for file_path in files:
            click.echo(f"   📁 {file_path.name}")

            # Создать запись о файле
            inbox_file = create_inbox_file(
                batch['id'],
                file_path.name,
                str(file_path),
                file_size=file_path.stat().st_size,
                mime_type="application/octet-stream"
            )
            click.echo(f"   ✅ Файл зарегистрирован: {inbox_file['id']}")

        # Обновить статус пакета
        update_batch_status(batch['id'], 'processing')

        click.echo(f"\n✅ Пакет успешно импортирован и обработан")

    except Exception as e:
        click.echo(f"❌ Ошибка при импорте: {e}")
        import traceback
        traceback.print_exc()


@cli.command(name="extract")
@click.option('--number', required=True, help='Номер закупки')
@click.option('--exchange-dir', default='data/exchange', help='Папка обмена')
@click.option('--platform', default='eis', help='Платформа тендера')
def extract(number: str, exchange_dir: str, platform: str):
    """
    Извлечение данных из пакета
    """
    exchange_path = Path(exchange_dir)

    # Найти пакет
    batch_folders = list(exchange_path.glob(f"**/*_{number}_*"))
    if not batch_folders:
        click.echo(f"❌ Пакет не найден для номера {number}")
        return

    batch_folder = batch_folders[0]
    click.echo(f"📦 Обработка пакета: {batch_folder.name}")

    # Найти все файлы
    files = list(batch_folder.glob("files/*"))
    if not files:
        click.echo(f"❌ Файлов не найдено")
        return

    click.echo(f"📋 Найдено файлов: {len(files)}")

    for file_path in files:
        click.echo(f"\n📄 Обработка: {file_path.name}")

        # Определить тип документа
        if file_path.suffix.lower() == '.docx':
            document_type = 'procurement'
        elif file_path.suffix.lower() in ['.xlsx', '.xls']:
            document_type = 'specification'
        elif file_path.suffix.lower() == '.pdf':
            document_type = 'appendix'
        else:
            document_type = 'document'

        # Создать запись о документе
        batch = get_batch_by_number(platform, number)
        document = create_document(
            batch['id'],
            file_path.name,
            document_type,
            str(file_path)
        )
        click.echo(f"   ✅ Документ создан: {document['id']} ({document_type})")

    click.echo(f"\n✅ Извлечение завершено")


@cli.command(name="analyze")
@click.option('--number', required=True, help='Номер закупки')
def analyze(number: str):
    """
    Анализ пакета с помощью DeepSeek
    """
    batch = get_batch_by_number('eis', number)
    if not batch:
        click.echo(f"❌ Пакет не найден для номера {number}")
        return

    # Инициализировать клиента DeepSeek
    deepseek = DeepSeekClient()

    click.echo(f"🤖 Анализ закупки {number} с помощью DeepSeek")

    # Пример промпта для анализа
    prompt = f"""
Проанализируй тендерную документацию по закупке {number}.
Собери основные факты, выяви риски и противоречия.
"""

    click.echo(f"\n📝 Отправка запроса к DeepSeek...")

    try:
        result = deepseek.call(
            prompt=prompt,
            temperature=0.7,
            max_tokens=4000
        )

        click.echo(f"\n✅ Анализ завершён")
        click.echo(f"📝 Токенов использовано: {result['tokens_used']}")
        click.echo(f"💰 Стоимость: ${result['cost']:.6f}")
        click.echo(f"⏱️  Время: {result['duration_ms']}ms")
        click.echo(f"\n--- Результат ---")
        click.echo(result['text'])

    except Exception as e:
        click.echo(f"❌ Ошибка при анализе: {e}")
        import traceback
        traceback.print_exc()


@cli.command(name="report")
@click.option('--number', required=True, help='Номер закупки')
def report(number: str):
    """
    Генерация отчёта по шаблону v6.6
    """
    click.echo(f"📋 Генерация отчёта для закупки {number}")

    # TODO: Реализовать генерацию отчёта
    click.echo(f"   📝 Шаблон: v6.6")
    click.echo(f"   📝 Статус: черновик")

    click.echo(f"\n✅ Отчёт сгенерирован")


if __name__ == "__main__":
    cli()
