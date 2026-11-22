-- Добавить таблицу jobs для очереди задач

CREATE TABLE IF NOT EXISTS jobs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    job_type TEXT NOT NULL CHECK (job_type IN ('validate', 'extract', 'ocr', 'chunk', 'embed', 'analyze', 'price', 'report', 'notify')),
    batch_id UUID REFERENCES upload_batches(id) ON DELETE CASCADE,
    document_version_id UUID REFERENCES document_versions(id) ON DELETE SET NULL,
    status TEXT NOT NULL DEFAULT 'pending' CHECK (status IN ('pending', 'running', 'completed', 'failed')),
    priority INTEGER NOT NULL DEFAULT 0 CHECK (priority >= 0 AND priority <= 10),
    attempts INTEGER NOT NULL DEFAULT 0 CHECK (attempts >= 0),
    max_attempts INTEGER NOT NULL DEFAULT 3 CHECK (max_attempts > 0),
    result JSONB,
    error_message TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    started_at TIMESTAMPTZ,
    completed_at TIMESTAMPTZ
);

-- Индексы для ускорения запросов
CREATE INDEX idx_jobs_status ON jobs(status);
CREATE INDEX idx_jobs_batch_id ON jobs(batch_id);
CREATE INDEX idx_jobs_document_version_id ON jobs(document_version_id);
CREATE INDEX idx_jobs_priority_created ON jobs(priority DESC, created_at ASC);
CREATE INDEX idx_jobs_type_status ON jobs(job_type, status);

-- Комментарии
COMMENT ON TABLE jobs IS 'Очередь задач для обработки документов';
COMMENT ON COLUMN jobs.job_type IS 'Тип задачи: validate, extract, ocr, chunk, embed, analyze, price, report, notify';
COMMENT ON COLUMN jobs.status IS 'Статус задачи: pending, running, completed, failed';
COMMENT ON COLUMN jobs.priority IS 'Приоритет (0-10, чем выше тем быстрее)';
COMMENT ON COLUMN jobs.attempts IS 'Количество попыток выполнения';
COMMENT ON COLUMN jobs.max_attempts IS 'Максимальное количество попыток';
