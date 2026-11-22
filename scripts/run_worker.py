#!/usr/bin/env python3
"""
Запуск worker процесса

Примеры запуска:
- python scripts/run_worker.py --once - обработать одну задачу и выйти
- python scripts/run_worker.py --daemon - запустить в фоне
- python scripts/run_worker.py --help - показать справку
"""

import argparse
import subprocess
import sys
from pathlib import Path

# Добавить src в путь
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))


def run_worker(args):
    """Запустить worker"""
    cmd = [sys.executable, "-m", "scripts.worker"]

    if args.once:
        cmd.append("--once")
    else:
        cmd.append("--daemon")

    if args.log_file:
        cmd.extend(["--log-file", args.log_file])

    print(f"Запуск worker: {' '.join(cmd)}")
    subprocess.run(cmd, check=True)


def main():
    parser = argparse.ArgumentParser(description="Worker для АНТЕЙ")
    parser.add_argument(
        "--once",
        action="store_true",
        help="Обработать одну задачу и выйти"
    )
    parser.add_argument(
        "--daemon",
        action="store_true",
        help="Запустить в фоне (демон)"
    )
    parser.add_argument(
        "--log-file",
        type=str,
        help="Файл логов"
    )

    args = parser.parse_args()

    if args.once:
        # Обработать одну задачу
        from src.worker.job_queue import get_job_queue

        queue = get_job_queue()
        job = asyncio.run(queue.get_next_job())

        if job:
            asyncio.run(queue.process_job(job))
            print("✅ Задача обработана")
        else:
            print("❌ Нет задач в очереди")
    elif args.daemon:
        # Запустить в фоне
        run_worker(args)
    else:
        # Запустить обычный режим
        from scripts.worker import ANTEYWorker

        worker = ANTEYWorker()
        worker.start()


if __name__ == "__main__":
    main()
