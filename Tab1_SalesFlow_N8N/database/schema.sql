-- SalesFlow AI PostgreSQL starter schema
-- Derived from table/column references in the workflow JSON exports.
-- Review and apply only in a sandbox. This file has not been executed against a database.

CREATE TABLE IF NOT EXISTS sales_reps (
    id BIGSERIAL PRIMARY KEY,
    rep_id TEXT NOT NULL UNIQUE,
    full_name TEXT NOT NULL,
    email TEXT NOT NULL,
    phone TEXT,
    linkedin_url TEXT,
    tier_level TEXT,
    industry_specialties TEXT,
    performance_score NUMERIC(5,2),
    is_active BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE IF NOT EXISTS leads (
    id BIGSERIAL PRIMARY KEY,
    lead_id TEXT NOT NULL UNIQUE,
    full_name TEXT NOT NULL,
    email TEXT NOT NULL,
    phone TEXT,
    company TEXT,
    industry TEXT,
    budget TEXT,
    source TEXT,
    initial_score INTEGER,
    composite_score NUMERIC(5,2),
    bant_score INTEGER,
    lead_temperature TEXT,
    priority_tier TEXT,
    recommended_product TEXT,
    estimated_deal_size TEXT,
    follow_up_urgency TEXT,
    qualification_status TEXT,
    disqualification_reason TEXT,
    deal_probability_percent NUMERIC(5,2),
    next_action TEXT,
    assigned_rep TEXT REFERENCES sales_reps(rep_id),
    status TEXT NOT NULL DEFAULT 'NEW',
    proposal_url TEXT,
    meeting_confirmed BOOLEAN NOT NULL DEFAULT FALSE,
    meeting_start_at TIMESTAMPTZ,
    meeting_end_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    qualified_at TIMESTAMPTZ,
    assigned_at TIMESTAMPTZ,
    proposal_sent_at TIMESTAMPTZ,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS email_logs (
    id BIGSERIAL PRIMARY KEY,
    lead_id TEXT NOT NULL REFERENCES leads(lead_id) ON DELETE CASCADE,
    opened BOOLEAN NOT NULL DEFAULT FALSE,
    opened_at TIMESTAMPTZ
);

CREATE TABLE IF NOT EXISTS appointments (
    id BIGSERIAL PRIMARY KEY,
    lead_id TEXT NOT NULL REFERENCES leads(lead_id) ON DELETE CASCADE,
    google_event_id TEXT,
    start_at TIMESTAMPTZ,
    end_at TIMESTAMPTZ,
    status TEXT NOT NULL DEFAULT 'BOOKED',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS follow_ups (
    id BIGSERIAL PRIMARY KEY,
    lead_id TEXT NOT NULL REFERENCES leads(lead_id) ON DELETE CASCADE,
    followup_number INTEGER NOT NULL,
    type TEXT NOT NULL,
    sent_by TEXT,
    sent_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    status TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_leads_qualification_status ON leads(qualification_status, status);
CREATE INDEX IF NOT EXISTS idx_leads_assigned_rep ON leads(assigned_rep, status);
CREATE INDEX IF NOT EXISTS idx_follow_ups_lead_sent_at ON follow_ups(lead_id, sent_at);
CREATE INDEX IF NOT EXISTS idx_email_logs_lead_opened ON email_logs(lead_id, opened);
CREATE INDEX IF NOT EXISTS idx_appointments_lead ON appointments(lead_id);
