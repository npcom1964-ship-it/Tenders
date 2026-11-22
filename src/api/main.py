"""
FastAPI приложение АНТЕЙ v3.1

Эндпоинты:
- POST /api/upload - Загрузка файла или пакета
- GET /api/batches - Список пакетов
- GET /api/batches/{id} - Информация о пакете
- GET /api/batches/{id}/files - Файлы пакета
- GET /api/batches/{id}/status - Статус пакета
- POST /api/batches/{id}/process - Запустить обработку
- GET /api/batches/{id}/results - Результаты обработки
- GET /api/jobs - Список задач в очереди
- POST /api/jobs - Добавить задачу в очередь
"""

from fastapi import FastAPI, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse, FileResponse
from pathlib import Path
import shutil
import os
import json
from typing import Optional
import uuid

from src.utils.database import (
    get_connection, create_batch, update_batch_status,
    create_inbox_file, create_document, get_batch_by_number
)
from src.worker.job_queue import get_job_queue
from src.models.batch import UploadBatch, InboxFile

# Создание приложения
app = FastAPI(
    title="АНТЕЙ v3.1",
    description="Система анализа тендерной документации",
    version="3.1.0"
)

# Конфигурация
DATA_PATH = Path(__file__).parent.parent.parent / "data"
EXCHANGE_PATH = DATA_PATH / "exchange"
STORAGE_PATH = DATA_PATH / "storage"


@app.get("/")
async def root():
    """Корневой эндпоинт"""
    return {
        "service": "АНТЕЙ v3.1",
        "version": "3.1.0",
        "status": "running",
        "endpoints": {
            "upload": "POST /api/upload",
            "batches": "GET /api/batches",
            "batch": "GET /api/batches/{id}",
            "files": "GET /api/batches/{id}/files",
            "status": "GET /api/batches/{id}/status",
            "process": "POST /api/batches/{id}/process",
            "results": "GET /api/batches/{id}/results"
        }
    }


@app.get("/api/health")
async def health_check():
    """Проверка здоровья"""
    return {"status": "ok"}


@app.post("/api/upload")
async def upload_file(
    file: UploadFile = File(...),
    platform: str = "eis",
    number: str = "unknown",
    dry_run: bool = False
):
    """
    Загрузка файла в пакет

    - **file**: Загружаемый файл
    - **platform**: Платформа (eis, komtender, tenderland)
    - **number**: Номер закупки
    - **dry_run**: Только создать запись, без сохранения файла
    """
    try:
        # Создать уникальный ID пакета
        batch_id = str(uuid.uuid4())

        # Создать пакет в БД
        batch = create_batch(platform, number, None)
        batch_id = batch['id']

        # Создать запись о файле
        filename = file.filename
        file_size = 0

        if not dry_run:
            # Сохранить файл
            upload_dir = STORAGE_PATH / "inbox" / batch_id
            upload_dir.mkdir(parents=True, exist_ok=True)

            file_path = upload_dir / filename

            # Сохранить содержимое файла
            content = await file.read()
            file_size = len(content)
            file_path.write_bytes(content)

        # Создать запись в БД
        inbox_file = create_inbox_file(
            batch_id,
            filename,
            f"storage/inbox/{batch_id}/{filename}" if not dry_run else None,
            file_size,
            file.content_type
        )

        return {
            "success": True,
            "batch_id": batch_id,
            "file_id": inbox_file['id'],
            "filename": filename,
            "file_size": file_size,
            "message": "Файл успешно загружен"
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/upload/batch")
async def upload_batch(
    platform: str,
    number: str,
    dry_run: bool = False
):
    """
    Создать новый пакет (имитация импорта из папки обмена)

    - **platform**: Платформа
    - **number**: Номер закупки
    - **dry_run**: Только показать структуру
    """
    try:
        # Проверить существование пакета
        batch = get_batch_by_number(platform, number)
        if batch:
            return {
                "success": True,
                "message": "Пакет уже существует",
                "batch_id": batch['id']
            }

        # Создать пакет
        batch = create_batch(platform, number, None)
        batch_id = batch['id']

        return {
            "success": True,
            "message": "Пакет успешно создан",
            "batch_id": batch_id
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/batches")
async def list_batches(status: Optional[str] = None):
    """Список всех пакетов"""
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                if status:
                    cur.execute(
                        "SELECT * FROM upload_batches WHERE status = %s ORDER BY created_at DESC",
                        (status,)
                    )
                else:
                    cur.execute(
                        "SELECT * FROM upload_batches ORDER BY created_at DESC"
                    )

                batches = cur.fetchall()

        return {
            "success": True,
            "count": len(batches),
            "batches": batches
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/batches/{batch_id}")
async def get_batch(batch_id: str):
    """Информация о пакете"""
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM upload_batches WHERE id = %s",
                    (batch_id,)
                )
                batch = cur.fetchone()

                if not batch:
                    raise HTTPException(status_code=404, detail="Пакет не найден")

                # Получить файлы пакета
                cur.execute(
                    "SELECT * FROM inbox_files WHERE batch_id = %s ORDER BY created_at",
                    (batch_id,)
                )
                files = cur.fetchall()

                batch['files'] = files

        return {
            "success": True,
            "batch": batch
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/batches/{batch_id}/files")
async def get_batch_files(batch_id: str):
    """Список файлов пакета"""
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM inbox_files WHERE batch_id = %s ORDER BY created_at",
                    (batch_id,)
                )
                files = cur.fetchall()

        return {
            "success": True,
            "count": len(files),
            "files": files
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/batches/{batch_id}/status")
async def get_batch_status(batch_id: str):
    """Статус пакета"""
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT id, platform, number, status, created_at, updated_at FROM upload_batches WHERE id = %s",
                    (batch_id,)
                )
                batch = cur.fetchone()

                if not batch:
                    raise HTTPException(status_code=404, detail="Пакет не найден")

        return {
            "success": True,
            "batch": batch
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/batches/{batch_id}/process")
async def process_batch(batch_id: str, background_tasks: BackgroundTasks):
    """Запустить обработку пакета"""
    try:
        # Добавить задачи в очередь
        queue = get_job_queue()

        # Создать задачи для извлечения и анализа
        await queue.enqueue('extract', batch_id)
        await queue.enqueue('analyze', batch_id)

        return {
            "success": True,
            "message": "Обработка запущена",
            "batch_id": batch_id,
            "tasks": ["extract", "analyze"]
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/jobs")
async def list_jobs(status: Optional[str] = None, job_type: Optional[str] = None):
    """Список задач в очереди"""
    try:
        queue = get_job_queue()
        jobs = await queue.list_jobs(status=status, job_type=job_type)

        return {
            "success": True,
            "count": len(jobs),
            "jobs": jobs
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/jobs")
async def create_job(
    job_type: str,
    batch_id: str,
    document_version_id: str = None
):
    """Создать задачу в очереди"""
    try:
        queue = get_job_queue()
        job_id = await queue.enqueue(job_type, batch_id, document_version_id)

        return {
            "success": True,
            "message": "Задача создана",
            "job_id": job_id
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/jobs/{job_id}")
async def get_job(job_id: str):
    """Получить задачу"""
    try:
        queue = get_job_queue()
        job = await queue.get_job_status(job_id)

        if not job:
            raise HTTPException(status_code=404, detail="Задача не найдена")

        return {
            "success": True,
            "job": job
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/batches/{batch_id}/results")
async def get_batch_results(batch_id: str):
    """Результаты обработки пакета"""
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                # Получить результаты
                cur.execute(
                    "SELECT * FROM findings WHERE processing_run_id IN (SELECT id FROM processing_runs WHERE document_version_id IN (SELECT id FROM document_versions WHERE document_id IN (SELECT id FROM documents WHERE batch_id = %s))) ORDER BY created_at DESC",
                    (batch_id,)
                )
                findings = cur.fetchall()

        return {
            "success": True,
            "count": len(findings),
            "findings": findings
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
