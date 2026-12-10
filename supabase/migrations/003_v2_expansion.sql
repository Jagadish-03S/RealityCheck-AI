-- =============================================================================
-- RealityCheck AI 2.0 - Advanced Forensics & Trust Intelligence Schema
-- =============================================================================

-- 1. provenance_records
CREATE TABLE IF NOT EXISTS public.provenance_records (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES public.profiles(id) ON DELETE CASCADE,
    file_id UUID NOT NULL REFERENCES public.uploaded_files(id) ON DELETE CASCADE,
    provenance_state TEXT NOT NULL CHECK (
        provenance_state IN (
            'Verified provenance',
            'Invalid or unverifiable provenance',
            'No provenance information found'
        )
    ),
    creator_info JSONB DEFAULT '{}'::jsonb,
    editing_history JSONB DEFAULT '[]'::jsonb,
    manifest_summary JSONB DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 2. source_matches
CREATE TABLE IF NOT EXISTS public.source_matches (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES public.profiles(id) ON DELETE CASCADE,
    file_id UUID NOT NULL REFERENCES public.uploaded_files(id) ON DELETE CASCADE,
    perceptual_hash TEXT NOT NULL,
    match_type TEXT NOT NULL CHECK (match_type IN ('internal_duplicate', 'external_search')),
    matched_url TEXT,
    matched_title TEXT,
    earliest_observed_date TEXT,
    similarity_score DOUBLE PRECISION,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 3. investigation_cases
CREATE TABLE IF NOT EXISTS public.investigation_cases (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES public.profiles(id) ON DELETE CASCADE,
    case_number TEXT NOT NULL UNIQUE,
    title TEXT NOT NULL,
    description TEXT,
    status TEXT NOT NULL DEFAULT 'New' CHECK (
        status IN ('New', 'Under Investigation', 'Evidence Collected', 'Reviewed', 'Closed')
    ),
    tags TEXT[] DEFAULT '{}',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 4. case_evidence
CREATE TABLE IF NOT EXISTS public.case_evidence (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    case_id UUID NOT NULL REFERENCES public.investigation_cases(id) ON DELETE CASCADE,
    user_id UUID NOT NULL REFERENCES public.profiles(id) ON DELETE CASCADE,
    evidence_type TEXT NOT NULL CHECK (evidence_type IN ('file', 'url', 'text', 'analysis')),
    file_id UUID REFERENCES public.uploaded_files(id) ON DELETE SET NULL,
    analysis_job_id UUID REFERENCES public.analysis_jobs(id) ON DELETE SET NULL,
    reference_value TEXT,
    notes TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 5. evidence_audit_logs (append-only)
CREATE TABLE IF NOT EXISTS public.evidence_audit_logs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES public.profiles(id) ON DELETE CASCADE,
    evidence_id UUID,
    action TEXT NOT NULL,
    file_sha256 TEXT,
    report_id UUID REFERENCES public.forensic_reports(id) ON DELETE SET NULL,
    details JSONB DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 6. evidence_relationships (for Interactive Evidence Graph)
CREATE TABLE IF NOT EXISTS public.evidence_relationships (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES public.profiles(id) ON DELETE CASCADE,
    case_id UUID REFERENCES public.investigation_cases(id) ON DELETE CASCADE,
    source_node_id TEXT NOT NULL,
    target_node_id TEXT NOT NULL,
    relationship_type TEXT NOT NULL,
    metadata JSONB DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 7. investigation_notes
CREATE TABLE IF NOT EXISTS public.investigation_notes (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    case_id UUID NOT NULL REFERENCES public.investigation_cases(id) ON DELETE CASCADE,
    user_id UUID NOT NULL REFERENCES public.profiles(id) ON DELETE CASCADE,
    content TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 8. model_registry & model_evaluations
CREATE TABLE IF NOT EXISTS public.model_registry (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    model_name TEXT NOT NULL UNIQUE,
    modality TEXT NOT NULL CHECK (modality IN ('image', 'video', 'audio', 'text')),
    source_url TEXT,
    license TEXT,
    version TEXT,
    limitations TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS public.model_evaluations (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    model_id UUID NOT NULL REFERENCES public.model_registry(id) ON DELETE CASCADE,
    dataset_name TEXT NOT NULL,
    accuracy DOUBLE PRECISION,
    precision_score DOUBLE PRECISION,
    recall_score DOUBLE PRECISION,
    f1_score DOUBLE PRECISION,
    false_positive_rate DOUBLE PRECISION,
    false_negative_rate DOUBLE PRECISION,
    notes TEXT,
    evaluated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 9. threat_intelligence_records
CREATE TABLE IF NOT EXISTS public.threat_intelligence_records (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES public.profiles(id) ON DELETE CASCADE,
    target_url TEXT NOT NULL,
    domain TEXT NOT NULL,
    risk_indicators JSONB DEFAULT '[]'::jsonb,
    tls_info JSONB DEFAULT '{}'::jsonb,
    redirect_chain JSONB DEFAULT '[]'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Indexes
CREATE INDEX IF NOT EXISTS idx_provenance_file_id ON public.provenance_records(file_id);
CREATE INDEX IF NOT EXISTS idx_source_matches_file_id ON public.source_matches(file_id);
CREATE INDEX IF NOT EXISTS idx_cases_user_id ON public.investigation_cases(user_id);
CREATE INDEX IF NOT EXISTS idx_case_evidence_case_id ON public.case_evidence(case_id);
CREATE INDEX IF NOT EXISTS idx_audit_logs_user_id ON public.evidence_audit_logs(user_id);
CREATE INDEX IF NOT EXISTS idx_relationships_case_id ON public.evidence_relationships(case_id);

-- Row Level Security
ALTER TABLE public.provenance_records ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.source_matches ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.investigation_cases ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.case_evidence ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.evidence_audit_logs ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.evidence_relationships ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.investigation_notes ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.threat_intelligence_records ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Users manage own provenance_records" ON public.provenance_records
    FOR ALL USING (auth.uid() = user_id) WITH CHECK (auth.uid() = user_id);

CREATE POLICY "Users manage own source_matches" ON public.source_matches
    FOR ALL USING (auth.uid() = user_id) WITH CHECK (auth.uid() = user_id);

CREATE POLICY "Users manage own investigation_cases" ON public.investigation_cases
    FOR ALL USING (auth.uid() = user_id) WITH CHECK (auth.uid() = user_id);

CREATE POLICY "Users manage own case_evidence" ON public.case_evidence
    FOR ALL USING (auth.uid() = user_id) WITH CHECK (auth.uid() = user_id);

CREATE POLICY "Users view and insert own evidence_audit_logs" ON public.evidence_audit_logs
    FOR SELECT USING (auth.uid() = user_id);

CREATE POLICY "Users insert own evidence_audit_logs" ON public.evidence_audit_logs
    FOR INSERT WITH CHECK (auth.uid() = user_id);

CREATE POLICY "Users manage own evidence_relationships" ON public.evidence_relationships
    FOR ALL USING (auth.uid() = user_id) WITH CHECK (auth.uid() = user_id);

CREATE POLICY "Users manage own investigation_notes" ON public.investigation_notes
    FOR ALL USING (auth.uid() = user_id) WITH CHECK (auth.uid() = user_id);

CREATE POLICY "Users manage own threat_intelligence_records" ON public.threat_intelligence_records
    FOR ALL USING (auth.uid() = user_id) WITH CHECK (auth.uid() = user_id);
