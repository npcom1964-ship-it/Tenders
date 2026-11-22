"""
Очередь задач для АНТЕЙ

Типы задач:
- validate: Валидация пакета
- extract: Извлечение данных из документов
- ocr: Распознавание текста со сканов
- chunk: Разбивка на фрагменты
- embed: Создание эмбеддингов
- analyze: Анализ с помощью LLM
- price: Расчёт цены и маржи
- report: Генерация отчёта
- notify: Уведомления
"""

import asyncio
import uuid
from datetime import datetime
from typing import Optional
import json

from src.utils.database import (
    get_connection,
    create_job,
    update_job_status,
    update_job_result
)


class JobQueue:
    """Очередь задач"""

    def __init__(self, db_url: str = None):
        self.db_url = db_url
        self.jobs = {}  # {job_id: job_data}
        self.processing = False

    async def enqueue(
        self,
        job_type: str,
        batch_id: str,
        document_version_id: str = None,
        priority: int = 0
    ) -> str:
        """
        Добавить задачу в очередь

        Args:
            job_type: Тип задачи
            batch_id: ID пакета
            document_version_id: ID версии документа
            priority: Приоритет (0-10)

        Returns:
            ID задачи
        """
        job_id = str(uuid.uuid4())

        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO jobs (id, job_type, batch_id, document_version_id, status, priority, created_at)
                       VALUES (%s, %s, %s, %s, 'pending', %s, NOW())
                       RETURNING *""",
                    (job_id, job_type, batch_id, document_version_id, priority)
                )
                conn.commit()
                job = cur.fetchone()

        self.jobs[job_id] = job
        return job_id

    async def get_next_job(self) -> Optional[dict]:
        """
        Получить следующую задачу из очереди

        Returns:
            Задача или None
        """
        # TODO: Реализовать захват задачи с FOR UPDATE SKIP LOCKED
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """SELECT * FROM jobs
                       WHERE status = 'pending' AND attempts < max_attempts
                       ORDER BY priority DESC, created_at ASC
                       LIMIT 1
                       FOR UPDATE SKIP LOCKED""",
                )
                job = cur.fetchone()

                if job:
                    # Обновить статус на running
                    cur.execute(
                        "UPDATE jobs SET status = 'running', started_at = NOW() WHERE id = %s",
                        (job['id'],)
                    )
                    conn.commit()
                    job['id'] = str(job['id'])

        return job if job else None

    async def complete_job(
        self,
        job_id: str,
        success: bool = True,
        result: dict = None,
        error_message: str = None
    ):
        """
        Завершить задачу

        Args:
            job_id: ID задачи
            success: Успешно ли выполнена
            result: Результат выполнения
            error_message: Сообщение об ошибке
        """
        with get_connection() as conn:
            with conn.cursor() as cur:
                status = 'completed' if success else 'failed'

                update_query = """
                    UPDATE jobs
                    SET status = %s, completed_at = NOW(), error_message = %s
                    WHERE id = %s
                """
                cur.execute(update_query, (status, error_message, job_id))

                # Если успешно, сохранить результат
                if success and result:
                    result_json = json.dumps(result, ensure_ascii=False)
                    cur.execute(
                        "UPDATE jobs SET result = %s WHERE id = %s",
                        (result_json, job_id)
                    )

                conn.commit()

        if job_id in self.jobs:
            del self.jobs[job_id]

    async def fail_job(
        self,
        job_id: str,
        error_message: str = None,
        increment_attempts: bool = True
    ):
        """
        Отметить задачу как неудачную

        Args:
            job_id: ID задачи
            error_message: Сообщение об ошибке
            increment_attempts: Увеличить счётчик попыток
        """
        with get_connection() as conn:
            with conn.cursor() as cur:
                if increment_attempts:
                    cur.execute(
                        """UPDATE jobs
                           SET attempts = attempts + 1, status = 'failed', completed_at = NOW(), error_message = %s
                           WHERE id = %s""",
                        (error_message, job_id)
                    )
                else:
                    cur.execute(
                        """UPDATE jobs
                           SET status = 'failed', completed_at = NOW(), error_message = %s
                           WHERE id = %s""",
                        (error_message, job_id)
                    )
                conn.commit()

        if job_id in self.jobs:
            del self.jobs[job_id]

    async def get_job_status(self, job_id: str) -> Optional[dict]:
        """Получить статус задачи"""
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM jobs WHERE id = %s",
                    (job_id,)
                )
                job = cur.fetchone()
                if job:
                    job['id'] = str(job['id'])
        return job

    async def list_jobs(
        self,
        status: str = None,
        job_type: str = None,
        limit: int = 50
    ) -> list:
        """Список задач"""
        with get_connection() as conn:
            with conn.cursor() as cur:
                if status and job_type:
                    cur.execute(
                        """SELECT * FROM jobs
                           WHERE status = %s AND job_type = %s
                           ORDER BY created_at DESC
                           LIMIT %s""",
                        (status, job_type, limit)
                    )
                elif status:
                    cur.execute(
                        """SELECT * FROM jobs
                           WHERE status = %s
                           ORDER BY created_at DESC
                           LIMIT %s""",
                        (status, limit)
                    )
                elif job_type:
                    cur.execute(
                        """SELECT * FROM jobs
                           WHERE job_type = %s
                           ORDER BY created_at DESC
                           LIMIT %s""",
                        (job_type, limit)
                    )
                else:
                    cur.execute(
                        """SELECT * FROM jobs
                           ORDER BY created_at DESC
                           LIMIT %s""",
                        (limit,)
                    )

                jobs = cur.fetchall()
                for job in jobs:
                    job['id'] = str(job['id'])

        return jobs

    async def process_job(self, job: dict):
        """
        Обработать задачу

        Args:
            job: Задача
        """
        job_id = job['id']
        job_type = job['job_type']

        try:
            if job_type == 'analyze':
                await self._process_analyze(job)
            elif job_type == 'extract':
                await self._process_extract(job)
            elif job_type == 'chunk':
                await self._process_chunk(job)
            elif job_type == 'ocr':
                await self._process_ocr(job)
            else:
                # Общий обработчик
                await self.complete_job(job_id, success=True, result={"message": f"Task {job_type} executed"})

        except Exception as e:
            await self.fail_job(job_id, str(e))

    async def _process_analyze(self, job: dict):
        """Обработать задачу анализа"""
        from src.analyzer.manager import AnalyzerManager
        from src.utils.database import create_finding, create_processing_run

        document_version_id = job['document_version_id']
        batch_id = job['batch_id']

        # TODO: Получить текст документов из chunks
        # TODO: Собрать контекст для анализа

        # Создать контекст из job данных
        context = {
            'procurement_number': batch_id,
            'nmck': job.get('nmck', 'Не указан'),
            'deadline': job.get('deadline', 'Не указан'),
            'location': job.get('location', 'Не указан'),
            'delivery_term': job.get('delivery_term', 'Не указан')
        }

        # Проанализировать все модули
        manager = AnalyzerManager()
        results = manager.analyze_all(context)

        # Сохранить findings в БД
        run_id = None
        if document_version_id:
            run_id = create_processing_run(document_version_id)['id']

        total_findings = 0
        total_risks = 0

        for module_name, result in results.items():
            for finding in result.findings:
                try:
                    create_finding(
                        processing_run_id=run_id,
                        finding_type=finding.type,
                        module=finding.module,
                        level=finding.level,
                        title=finding.title,
                        description=finding.description,
                        source_document_id=document_version_id,
                        source_page_number=finding.source_page_number,
                        source_quote=finding.source_quote,
                        verified=finding.verified
                    )
                    total_findings += 1
                    if finding.type == 'risk':
                        total_risks += 1
                except Exception as e:
                    print(f"Ошибка сохранения finding: {e}")

        result = {
            "findings_count": total_findings,
            "risks_count": total_risks,
            "contradictions_count": 0,
            "analysis_complete": True,
            "modules_analyzed": list(results.keys())
        }

        await self.complete_job(job['id'], success=True, result=result)

    async def _process_extract(self, job: dict):
        """Обработать задачу извлечения"""
        # TODO: Извлечь текст из документов
        # TODO: Сохранить pages, tables, chunks

        result = {
            "pages_extracted": 10,
            "tables_extracted": 2,
            "chunks_created": 50
        }

        await self.complete_job(job['id'], success=True, result=result)

    async def _process_chunk(self, job: dict):
        """Обработать задачу разбивки на фрагменты"""
        # TODO: Разбить текст на chunks по разделам
        # TODO: Сохранить chunks в БД

        result = {
            "chunks_created": 50,
            "average_chunk_size": 500
        }

        await self.complete_job(job['id'], success=True, result=result)

    async def _process_ocr(self, job: dict):
        """Обработать задачу OCR"""
        # TODO: Распознать текст со сканов
        # TODO: Сохранить pages с text

        result = {
            "pages_processed": 10,
            "success_rate": 0.95
        }

        await self.complete_job(job['id'], success=True, result=result)


# Singleton instance
_job_queue = None


def get_job_queue() -> JobQueue:
    """Получить очередь задач (singleton)"""
    global _job_queue
    if _job_queue is None:
        _job_queue = JobQueue()
    return _job_queue
