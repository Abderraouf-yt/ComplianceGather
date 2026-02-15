-- ComplianceGather: Initial Schema Migration
-- Creates the core tables for evidence collection

-- Evidence items collected from integrations
CREATE TABLE IF NOT EXISTS evidence_items (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    company_id UUID NOT NULL,
    source TEXT NOT NULL CHECK (source IN ('github', 'aws', 'linear', 'manual')),
    evidence_type TEXT NOT NULL CHECK (evidence_type IN ('pr_review', 'branch_protection', 'cloudtrail_log', 'access_review')),
    title TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'compliant' CHECK (status IN ('compliant', 'non_compliant', 'pending', 'error')),
    raw_data JSONB NOT NULL DEFAULT '{}',
    collected_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Company settings and integration credentials
CREATE TABLE IF NOT EXISTS company_settings (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    company_name TEXT NOT NULL,
    github_token TEXT,  -- encrypted at app layer
    github_org TEXT,
    aws_enabled BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Indexes for frequent queries
CREATE INDEX idx_evidence_company ON evidence_items (company_id);
CREATE INDEX idx_evidence_source ON evidence_items (source);
CREATE INDEX idx_evidence_status ON evidence_items (status);
CREATE INDEX idx_evidence_collected ON evidence_items (collected_at DESC);

-- RLS policies
ALTER TABLE evidence_items ENABLE ROW LEVEL SECURITY;
ALTER TABLE company_settings ENABLE ROW LEVEL SECURITY;
