import os
import psycopg
from psycopg.rows import dict_row
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = (
    f"postgresql://{os.getenv('POSTGRES_USER')}:{os.getenv('POSTGRES_PASSWORD')}"
    f"@{os.getenv('POSTGRES_HOST')}:{os.getenv('POSTGRES_PORT')}/{os.getenv('POSTGRES_DB')}"
)


def get_connection():
    """Получить соединение с БД"""
    return psycopg.connect(DATABASE_URL, row_factory=dict_row)


def execute_migration(migration_file: str) -> bool:
    """Выполнить SQL миграцию"""
    with open(migration_file, 'r', encoding='utf-8') as f:
        sql = f.read()

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(sql)
            conn.commit()
    return True


def get_batch_by_number(platform: str, number: str):
    """Получить пакет по номеру закупки"""
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT * FROM upload_batches WHERE platform = %s AND number = %s",
                (platform, number)
            )
            return cur.fetchone()


def create_batch(platform: str, number: str, card_hash: str = None) -> dict:
    """Создать новый пакет"""
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """INSERT INTO upload_batches (platform, number, card_hash, status, created_at, updated_at)
                   VALUES (%s, %s, %s, 'pending', NOW(), NOW())
                   RETURNING *""",
                (platform, number, card_hash)
            )
            conn.commit()
            return cur.fetchone()


def update_batch_status(batch_id: str, status: str, error_message: str = None):
    """Обновить статус пакета"""
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """UPDATE upload_batches
                   SET status = %s, updated_at = NOW(), error_message = %s
                   WHERE id = %s""",
                (status, error_message, batch_id)
            )
            conn.commit()


def create_inbox_file(batch_id: str, filename: str, file_path: str, file_size: int = None,
                      mime_type: str = None, sha256: str = None) -> dict:
    """Создать запись о файле во входящей папке"""
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """INSERT INTO inbox_files (batch_id, filename, file_path, file_size, mime_type, sha256, status, created_at)
                   VALUES (%s, %s, %s, %s, %s, %s, 'pending', NOW())
                   RETURNING *""",
                (batch_id, filename, file_path, file_size, mime_type, sha256)
            )
            conn.commit()
            return cur.fetchone()


def create_job(job_type: str, batch_id: str, document_version_id: str = None,
               status: str = 'pending', priority: int = 0) -> dict:
    """Создать задачу в очереди"""
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """INSERT INTO jobs (job_type, batch_id, document_version_id, status, priority, created_at)
                   VALUES (%s, %s, %s, %s, %s, NOW())
                   RETURNING *""",
                (job_type, batch_id, document_version_id, status, priority)
            )
            conn.commit()
            result = cur.fetchone()
            result['id'] = str(result['id'])
            return result


def update_file_status(file_id: str, status: str, error_message: str = None):
    """Обновить статус файла"""
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """UPDATE inbox_files
                   SET status = %s, error_message = %s
                   WHERE id = %s""",
                (status, error_message, file_id)
            )
            conn.commit()


def create_document(batch_id: str, filename: str, document_type: str, file_path: str,
                    mime_type: str = None, sha256: str = None) -> dict:
    """Создать запись о документе"""
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """INSERT INTO documents (batch_id, filename, document_type, file_path, mime_type, sha256, created_at)
                   VALUES (%s, %s, %s, %s, %s, %s, NOW())
                   RETURNING *""",
                (batch_id, filename, document_type, file_path, mime_type, sha256)
            )
            conn.commit()
            return cur.fetchone()


def create_processing_run(document_version_id: str) -> dict:
    """Создать запуск обработки"""
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """INSERT INTO processing_runs (document_version_id, status, created_at)
                   VALUES (%s, 'pending', NOW())
                   RETURNING *""",
                (document_version_id,)
            )
            conn.commit()
            return cur.fetchone()


def update_processing_run_status(run_id: str, status: str, error_message: str = None):
    """Обновить статус запуска обработки"""
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """UPDATE processing_runs
                   SET status = %s, error_message = %s
                   WHERE id = %s""",
                (status, error_message, run_id)
            )
            conn.commit()


def create_finding(processing_run_id: str, finding_type: str, module: str, level: str,
                  title: str, description: str = None, source_document_id: str = None,
                  source_page_number: int = None, source_quote: str = None) -> dict:
    """Создать найденный факт"""
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """INSERT INTO findings (processing_run_id, finding_type, module, level, title, description, source_document_id, source_page_number, source_quote, verified, created_at)
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, false, NOW())
                   RETURNING *""",
                (processing_run_id, finding_type, module, level, title, description,
                 source_document_id, source_page_number, source_quote)
            )
            conn.commit()
            return cur.fetchone()


def create_llm_call(provider: str, model: str, prompt_hash: str, prompt_version: str = None,
                    input_text: str = None, output_text: str = None, tokens_used: int = None,
                    cost: float = None, duration_seconds: int = None, status: str = "success",
                    error_message: str = None) -> dict:
    """Записать вызов LLM"""
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """INSERT INTO llm_calls (provider, model, prompt_hash, prompt_version, input_text, output_text, tokens_used, cost, duration_seconds, status, error_message, created_at)
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, NOW())
                   RETURNING *""",
                (provider, model, prompt_hash, prompt_version, input_text, output_text,
                 tokens_used, cost, duration_seconds, status, error_message)
            )
            conn.commit()
            return cur.fetchone()


def update_job_status(job_id: str, status: str, error_message: str = None):
    """Обновить статус задачи"""
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """UPDATE jobs
                   SET status = %s, error_message = %s
                   WHERE id = %s""",
                (status, error_message, job_id)
            )
            conn.commit()


def update_job_result(job_id: str, result: dict):
    """Обновить результат задачи"""
    import json
    with get_connection() as conn:
        with conn.cursor() as cur:
            result_json = json.dumps(result, ensure_ascii=False)
            cur.execute(
                """UPDATE jobs
                   SET result = %s
                   WHERE id = %s""",
                (result_json, job_id)
            )
            conn.commit()
