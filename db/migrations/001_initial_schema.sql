-- Initial schema for ANTEY v3.1

-- Tenants
CREATE TABLE IF NOT EXISTS tenants (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name TEXT NOT NULL,
    slug TEXT UNIQUE NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Upload batches
{
    error_message TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    PRIMARY KEY (id) NOT NULL,
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    platform TEXT NOT NULL,
    number TEXT NOT NULL,
    card_hash TEXT,
    status TEXT NOT NULL DEFAULT 'pending', -- pending, processing, completed, failed
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(platform, number)
);

-- Inbox files
CREATE TABLE IF NOT EXISTS inbox_files (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    batch_id UUID REFERENCES upload_batches(id) ON DELETE CASCADE,
    filename TEXT NOT NULL,
    file_path TEXT NOT NULL,
    file_size INTEGER,
    mime_type TEXT,
    sha256 TEXT,
    status TEXT NOT NULL DEFAULT 'pending', -- pending, processed, failed
    error_message TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Documents
CREATE TABLE IF NOT EXISTS documents (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    batch_id UUID REFERENCES upload_batches(id) ON DELETE CASCADE,
    filename TEXT NOT NULL,
    document_type TEXT NOT NULL, -- procurement, specification, appendix, etc.
    file_path TEXT NOT NULL,
    mime_type TEXT,
    sha256 TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Document versions
CREATE TABLE IF NOT EXISTS document_versions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    document_id UUID REFERENCES documents(id) ON DELETE CASCADE,
    version INTEGER NOT NULL DEFAULT 1,
    status TEXT NOT NULL DEFAULT 'active', -- active, archived
    created_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(document_id, version)
);

-- Processing runs
CREATE TABLE IF NOT EXISTS processing_runs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    document_version_id UUID REFERENCES document_versions(id) ON DELETE CASCADE,
    status TEXT NOT NULL DEFAULT 'pending', -- pending, started, completed, failed
    started_at TIMESTAMPTZ,
    completed_at TIMESTAMPTZ,
    error_message TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Pages
CREATE TABLE IF NOT EXISTS pages (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    document_version_id UUID REFERENCES document_versions(id) ON DELETE CASCADE,
    page_number INTEGER NOT NULL,
    text TEXT,
    image_path TEXT,
    orientation TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(document_version_id, page_number)
);

-- Tables
CREATE TABLE IF NOT EXISTS tables (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    document_version_id UUID REFERENCES document_versions(id) ON DELETE CASCADE,
    page_number INTEGER NOT NULL,
    table_data JSONB NOT NULL,
    table_index INTEGER NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(document_version_id, page_number, table_index)
);

-- Chunks (text segments)
CREATE TABLE IF NOT EXISTS chunks (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    document_version_id UUID REFERENCES document_versions(id) ON DELETE CASCADE,
    page_number INTEGER NOT NULL,
    section TEXT,
    item TEXT,
    text TEXT NOT NULL,
    start_offset INTEGER,
    end_offset INTEGER,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(document_version_id, page_number, start_offset, end_offset)
);

-- Findings
CREATE TABLE IF NOT EXISTS findings (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    processing_run_id UUID REFERENCES processing_runs(id) ON DELETE CASCADE,
    finding_type TEXT NOT NULL, -- fact, interpretation, risk, contradiction, recommendation
    module TEXT NOT NULL,
    level TEXT NOT NULL DEFAULT 'verified', -- verified, partially_verified, unverified
    title TEXT NOT NULL,
    description TEXT,
    source_document_id UUID REFERENCES documents(id),
    source_page_number INTEGER,
    source_quote TEXT,
    verified BOOLEAN DEFAULT false,
    reviewed_by UUID,
    reviewed_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Risks
CREATE TABLE IF NOT EXISTS risks (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    finding_id UUID REFERENCES findings(id) ON DELETE CASCADE,
    category TEXT NOT NULL,
    severity TEXT NOT NULL, -- low, medium, high, critical
    description TEXT NOT NULL,
    mitigation TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Contradictions
CREATE TABLE IF NOT EXISTS contradictions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    finding_id UUID REFERENCES findings(id) ON DELETE CASCADE,
    value_a TEXT NOT NULL,
    value_b TEXT NOT NULL,
    sources_a TEXT[],
    sources_b TEXT[],
    contradiction_class TEXT NOT NULL, -- 13.1, 13.2
    description TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Reports
CREATE TABLE IF NOT EXISTS reports (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    batch_id UUID REFERENCES upload_batches(id) ON DELETE CASCADE,
    template_version TEXT NOT NULL DEFAULT 'v6.6',
    file_path TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'draft', -- draft, completed, failed
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Job queue
CREATE TABLE IF NOT EXISTS jobs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    job_type TEXT NOT NULL, -- validate, extract, ocr, chunk, analyze, price, report
    batch_id UUID REFERENCES upload_batches(id) ON DELETE CASCADE,
    status TEXT NOT NULL DEFAULT 'pending', -- pending, running, completed, failed, cancelled
    priority INTEGER DEFAULT 0,
    attempts INTEGER DEFAULT 0,
    max_attempts INTEGER DEFAULT 3,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    started_at TIMESTAMPTZ,
    completed_at TIMESTAMPTZ,
    error_message TEXT,
    worker_id UUID
);

-- LLM calls
CREATE TABLE IF NOT EXISTS llm_calls (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    provider TEXT NOT NULL DEFAULT 'deepseek',
    model TEXT NOT NULL,
    prompt_hash TEXT NOT NULL,
    prompt_version TEXT,
    input_text TEXT,
    output_text TEXT,
    tokens_used INTEGER,
    cost REAL,
    duration_seconds INTEGER,
    status TEXT NOT NULL DEFAULT 'success', -- success, failed
    error_message TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Audit log
CREATE TABLE IF NOT EXISTS audit_log (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    action TEXT NOT NULL,
    entity_type TEXT,
    entity_id UUID,
    user_id UUID,
    details JSONB,
    ip_address TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Indexes
CREATE INDEX IF NOT EXISTS idx_batches_platform_number ON upload_batches(platform, number);
CREATE INDEX IF NOT EXISTS idx_batches_status ON upload_batches(status);
CREATE INDEX IF NOT EXISTS idx_files_batch_id ON inbox_files(batch_id);
CREATE INDEX IF NOT EXISTS idx_files_status ON inbox_files(status);
CREATE INDEX IF NOT EXISTS idx_documents_batch_id ON documents(batch_id);
CREATE INDEX IF NOT EXISTS idx_versions_document_id ON document_versions(document_id);
CREATE INDEX IF NOT EXISTS idx_processing_runs_batch_id ON processing_runs(batch_id);
CREATE INDEX IF NOT EXISTS idx_pages_document_id ON pages(document_version_id);
CREATE INDEX IF NOT EXISTS idx_chunks_document_id ON chunks(document_version_id);
CREATE INDEX IF NOT EXISTS idx_findings_processing_run ON findings(processing_run_id);
CREATE INDEX IF NOT EXISTS idx_findings_type ON findings(finding_type);
CREATE INDEX IF NOT EXISTS idx_findings_level ON findings(level);
CREATE INDEX IF NOT EXISTS idx_risks_finding_id ON risks(finding_id);
CREATE INDEX IF NOT EXISTS idx_risks_severity ON risks(severity);
CREATE INDEX IF NOT EXISTS idx_jobs_batch_id ON jobs(batch_id);
CREATE INDEX IF NOT EXISTS idx_jobs_status ON jobs(status);
CREATE INDEX IF NOT EXISTS idx_llm_calls_hash ON llm_calls(prompt_hash);
