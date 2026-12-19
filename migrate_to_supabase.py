"""
Migrate Local SQLite CRM Data -> Supabase PostgreSQL
====================================================
Idempotently creates the SalesFlow CRM schema in Supabase PostgreSQL
(via DATABASE_URL or SUPABASE_DB_URL) and migrates all local rows from salesai.db.

Usage:
    set DATABASE_URL=postgresql://postgres:<password>@db.<project>.supabase.co:5432/postgres
    python migrate_to_supabase.py
"""

import os
import sys
import sqlite3
from dotenv import load_dotenv

ROOT = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(ROOT, ".env"), override=False)
sys.path.insert(0, os.path.join(ROOT, "Tab2_SalesAI_Agents"))
sys.path.insert(0, os.path.join(ROOT, "Tab2_SalesAI_Agents", "src"))

from tools import crm_database as crm


def migrate() -> int:
    dsn = (os.getenv("DATABASE_URL") or os.getenv("SUPABASE_DB_URL") or "").strip()
    if not dsn.startswith(("postgres://", "postgresql://")):
        print("ERROR: Set DATABASE_URL=postgresql://... (from Supabase Project Settings -> Database) first.")
        return 1

    if not os.path.exists(crm.DEFAULT_DB_PATH):
        print(f"Local SQLite database not found at {crm.DEFAULT_DB_PATH}; initializing empty Supabase schema...")
        crm.init_database(force=True)
        print("OK: Supabase schema initialized.")
        return 0

    try:
        import psycopg2  # type: ignore
    except ImportError:
        print("ERROR: psycopg2-binary is not installed. Run: pip install psycopg2-binary")
        return 1

    # Initialize Supabase schema first
    crm.init_database(force=True)
    sqlite_conn = sqlite3.connect(crm.DEFAULT_DB_PATH)
    sqlite_conn.row_factory = sqlite3.Row
    pg_conn = psycopg2.connect(dsn, connect_timeout=15)
    pg_cur = pg_conn.cursor()

    try:
        # 1. Migrate leads (primary key: lead_id)
        leads = [dict(r) for r in sqlite_conn.execute("SELECT * FROM leads").fetchall()]
        migrated_leads = 0
        for row in leads:
            pg_cur.execute(
                """
                INSERT INTO leads (
                    lead_id, full_name, role, email, phone, company, industry, website,
                    budget, source, notes, pipeline_stage, lead_temperature, composite_score,
                    deal_probability, estimated_deal_size, assigned_to, created_at, updated_at
                ) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
                ON CONFLICT (lead_id) DO NOTHING
                """,
                (
                    row.get("lead_id"), row.get("full_name"), row.get("role"), row.get("email"),
                    row.get("phone"), row.get("company"), row.get("industry"), row.get("website"),
                    row.get("budget"), row.get("source"), row.get("notes"), row.get("pipeline_stage"),
                    row.get("lead_temperature"), row.get("composite_score", 0),
                    row.get("deal_probability", 0), row.get("estimated_deal_size"),
                    row.get("assigned_to"), row.get("created_at"), row.get("updated_at"),
                ),
            )
            migrated_leads += pg_cur.rowcount
        pg_conn.commit()
        print(f"[leads] local={len(leads)}, newly_inserted={migrated_leads}")

        # 2. Migrate HITL approvals (unique approval_token)
        approvals = [dict(r) for r in sqlite_conn.execute("SELECT * FROM hitl_approvals").fetchall()]
        migrated_hitl = 0
        for row in approvals:
            pg_cur.execute(
                """
                INSERT INTO hitl_approvals (
                    approval_token, lead_id, item_type, title, lead_name, lead_company,
                    lead_email, deal_amount, ai_draft, risk_level, ai_confidence_score,
                    status, human_feedback, reviewed_by, requested_at, decided_at
                ) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
                ON CONFLICT (approval_token) DO NOTHING
                """,
                (
                    row.get("approval_token"), row.get("lead_id"), row.get("item_type"),
                    row.get("title"), row.get("lead_name"), row.get("lead_company"),
                    row.get("lead_email"), row.get("deal_amount"), row.get("ai_draft"),
                    row.get("risk_level"), row.get("ai_confidence_score"), row.get("status"),
                    row.get("human_feedback"), row.get("reviewed_by"),
                    row.get("requested_at"), row.get("decided_at"),
                ),
            )
            migrated_hitl += pg_cur.rowcount
        pg_conn.commit()
        print(f"[hitl_approvals] local={len(approvals)}, newly_inserted={migrated_hitl}")

        # 3. Append-only child tables (skip if target already populated)
        pg_cur.execute("SELECT lead_id FROM leads")
        valid_lead_ids = {r[0] for r in pg_cur.fetchall()}
        child_specs = [
            ("research_results", ["lead_id", "intelligence", "researched_at"]),
            ("qualification_results", ["lead_id", "bant_scores", "qualification", "qualified_at"]),
            ("emails", ["lead_id", "email_type", "subject_a", "subject_b", "body_html", "plain_text",
                        "linkedin_msg", "cta", "reply_rate_est", "sent", "sent_at", "opened", "replied", "written_at"]),
            ("activities", ["lead_id", "activity_type", "description", "outcome", "performed_by", "created_at"]),
            ("meetings", ["lead_id", "title", "scheduled_at", "duration_minutes", "meeting_link", "status", "notes", "created_at"]),
            ("objections", ["lead_id", "objection_text", "objection_type", "rebuttal_used", "outcome", "logged_at"]),
        ]
        allowed_schema = {tbl: frozenset(col_list) for tbl, col_list in child_specs}
        for table, cols in child_specs:
            if table not in allowed_schema or any(c not in allowed_schema[table] for c in cols):
                raise ValueError(f"Disallowed table or column identifier in migration spec: {table}")
            col_sql = ", ".join(cols)
            pg_cur.execute(f"SELECT COUNT(*) FROM {table}")
            existing_cnt = pg_cur.fetchone()[0]
            rows = [tuple(r) for r in sqlite_conn.execute(f"SELECT {col_sql} FROM {table}").fetchall() if r[0] in valid_lead_ids]
            if existing_cnt > 0 or not rows:
                print(f"[{table}] skipped (existing_pg={existing_cnt}, local={len(rows)})")
                continue
            placeholders = ", ".join(["%s"] * len(cols))
            sql = f"INSERT INTO {table} ({col_sql}) VALUES ({placeholders})"
            for r in rows:
                pg_cur.execute(sql, r)
            pg_conn.commit()
            print(f"[{table}] migrated {len(rows)} rows")

        print("Migration to Supabase PostgreSQL completed successfully.")
        return 0
    finally:
        sqlite_conn.close()
        pg_conn.close()


if __name__ == "__main__":
    raise SystemExit(migrate())
