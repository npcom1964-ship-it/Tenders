from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class UploadBatch(BaseModel):
    """Пакет загрузки из папки обмена"""
    id: Optional[str] = None
    platform: str
    number: str
    card_hash: Optional[str] = None
    status: str = "pending"
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class InboxFile(BaseModel):
    """Файл во входящей папке"""
    id: Optional[str] = None
    batch_id: Optional[str] = None
    filename: str
    file_path: str
    file_size: Optional[int] = None
    mime_type: Optional[str] = None
    sha256: Optional[str] = None
    status: str = "pending"
    error_message: Optional[str] = None
    created_at: Optional[datetime] = None


class ProcessingRun(BaseModel):
    """Запуск обработки документа"""
    id: Optional[str] = None
    document_version_id: Optional[str] = None
    status: str = "pending"
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    error_message: Optional[str] = None


class Finding(BaseModel):
    """Найденный факт/риск/противоречие"""
    id: Optional[str] = None
    processing_run_id: Optional[str] = None
    finding_type: str  # fact, interpretation, risk, contradiction, recommendation
    module: str
    level: str = "verified"  # verified, partially_verified, unverified
    title: str
    description: Optional[str] = None
    source_document_id: Optional[str] = None
    source_page_number: Optional[int] = None
    source_quote: Optional[str] = None
    verified: bool = False
    reviewed_by: Optional[str] = None
    reviewed_at: Optional[datetime] = None
