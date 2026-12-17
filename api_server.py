"""
SalesAI SDR — FastAPI REST Backend
====================================
Real webhook endpoints for N8N integration + REST API.
Run alongside Gradio or standalone.

Endpoints:
  POST /api/research         — Research a prospect
  POST /api/qualify          — Qualify a lead
  POST /api/email            — Generate email
  POST /api/meeting/schedule — Schedule a meeting
  POST /api/chat             — Objection handler chat
  POST /api/pipeline/full    — Run full 5-agent pipeline
  GET  /api/leads            — Get all leads
  GET  /api/leads/{id}       — Get specific lead
  POST /api/leads            — Add lead
  PATCH /api/leads/{id}/stage — Update lead stage
  GET  /api/pipeline/stats   — Pipeline stats
  GET  /api/pipeline/forecast — Revenue forecast
  POST /webhook/n8n          — N8N webhook receiver
  GET  /health               — Health check
"""

import os
import sys
import json
import hmac
import hashlib
from datetime import datetime
from typing import Optional, Dict, Any, List

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ROOT, 'Tab2_SalesAI_Agents'))
sys.path.insert(0, os.path.join(ROOT, 'Tab2_SalesAI_Agents', 'src'))

# Fix Windows encoding
if sys.platform == "win32" and hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass

import sqlite3
from fastapi import FastAPI, HTTPException, BackgroundTasks, Header, Depends, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse, HTMLResponse
from pydantic import BaseModel, Field
import uvicorn

# Import agents
from salesai_agents.base import OPENAI_API_KEY, get_last_ai_meta
from salesai_agents.prospect_research_agent import ProspectResearchAgent
from salesai_agents.lead_qualification_agent import LeadQualificationAgent
from salesai_agents.email_writer_agent import EmailWriterAgent
from salesai_agents.objection_crm_agents import ObjectionHandlerAgent
from salesai_agents.crm_manager_agent import CRMManagerAgent
from salesai_agents.meeting_coordinator_agent import MeetingCoordinatorAgent
from salesai_agents.deal_health_agent import DealHealthAgent
from salesai_agents.outreach_evaluator_agent import OutreachEvaluatorAgent
from tools.knowledge_rag import query_battlecard, get_roi_summary, search_sales_knowledge, BATTLECARDS
from tools.crm_database import (
    get_connection, db_session, generate_lead_id, get_db_backend_info,
    get_all_leads, get_pipeline_stats, upsert_lead, get_lead,
    update_lead_stage, init_database, log_activity, get_activities,
    get_pending_approvals, get_approval_history, process_approval_decision,
    create_approval_request, seed_default_hitl_queue, get_approval_by_token,
    consume_rate_limit, probe_primary_postgres, record_unsubscribe,
    is_email_unsubscribed, get_unsubscribed_emails, get_recent_activities,
    estimate_deal_amount,
)
from tools.email_sender import (
    send_cold_email, send_and_log_cold_email, send_admin_alert_email,
    send_email, simulate_email_send, get_smtp_status, verify_unsubscribe_signature
)
from tools.web_research import verify_real_lead
from workflow_node_engine import run_node_pipeline

try:
    init_database()
    if os.getenv("ENVIRONMENT", "development").strip().lower() != "production":
        seed_default_hitl_queue()
except Exception as _db_boot_exc:
    print(f"[SRE] Database startup deferred ({type(_db_boot_exc).__name__}); /health stays active for auto-recovery.")

def get_db():
    """FastAPI dependency yielding an isolated, thread-safe SQLite connection per request."""
    conn = get_connection()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

def _is_production() -> bool:
    return os.getenv("ENVIRONMENT", "development").strip().lower() == "production"


def _allow_insecure_dev() -> bool:
    """Explicit opt-in for unauthenticated local dev only; never honored in production."""
    if _is_production():
        return False
    return os.getenv("ALLOW_INSECURE_DEV", "").strip().lower() in ("1", "true", "yes", "on")


def _extract_bearer_token(authorization: Optional[str]) -> str:
    if authorization and authorization.lower().startswith("bearer "):
        return authorization[7:].strip()
    return ""


def require_api_auth(
    authorization: Optional[str] = Header(default=None),
    x_api_key: Optional[str] = Header(default=None),
) -> None:
    """Enforce API token auth on all /api/* routes (fail closed unless ALLOW_INSECURE_DEV=true in dev)."""
    expected = (os.getenv("API_AUTH_TOKEN") or os.getenv("HITL_API_TOKEN") or "").strip()
    if not expected:
        if _allow_insecure_dev():
            return
        raise HTTPException(
            status_code=503,
            detail="API authentication failed closed: configure API_AUTH_TOKEN (or ALLOW_INSECURE_DEV=true for local dev).",
        )
    candidate = (x_api_key or _extract_bearer_token(authorization) or "").strip()
    if not candidate or not hmac.compare_digest(candidate, expected):
        raise HTTPException(status_code=401, detail="Unauthorized: valid API_AUTH_TOKEN required.")


require_hitl_auth = require_api_auth


def rate_limit_expensive(request: Request) -> None:
    """Enforce persistent SQLite/PostgreSQL sliding-window rate limits on expensive AI/email/webhook routes."""
    limit = max(1, int(os.getenv("API_RATE_LIMIT_PER_MIN", "30")))
    window = max(1, int(os.getenv("API_RATE_LIMIT_WINDOW_SEC", "60")))
    client_host = request.client.host if request.client and request.client.host else "unknown"
    client_key = f"{client_host}:{request.url.path}"
    allowed, _, retry_after = consume_rate_limit(
        scope="api_expensive",
        client_key=client_key,
        limit=limit,
        window_seconds=window,
    )
    if not allowed:
        raise HTTPException(
            status_code=429,
            detail=f"Rate limit exceeded ({limit} requests/{window}s). Retry in {retry_after}s.",
            headers={"Retry-After": str(retry_after)},
        )


async def require_webhook_auth(
    request: Request,
    authorization: Optional[str] = Header(default=None),
    x_webhook_secret: Optional[str] = Header(default=None),
    x_hub_signature_256: Optional[str] = Header(default=None),
) -> None:
    """Verify shared secret or HMAC-SHA256 signature on /webhook/n8n (fail closed unless ALLOW_INSECURE_DEV=true in dev)."""
    expected = (os.getenv("WEBHOOK_HMAC_SECRET") or os.getenv("WEBHOOK_SECRET") or "").strip()
    if not expected:
        if _allow_insecure_dev():
            return
        raise HTTPException(
            status_code=503,
            detail="Webhook authentication failed closed: configure WEBHOOK_HMAC_SECRET (or ALLOW_INSECURE_DEV=true for local dev).",
        )
    candidate = (x_webhook_secret or _extract_bearer_token(authorization) or "").strip()
    if candidate and hmac.compare_digest(candidate, expected):
        return
    if x_hub_signature_256 and x_hub_signature_256.startswith("sha256="):
        body = await request.body()
        digest = "sha256=" + hmac.new(expected.encode("utf-8"), body, hashlib.sha256).hexdigest()
        if hmac.compare_digest(x_hub_signature_256.strip(), digest):
            return
    raise HTTPException(status_code=401, detail="Unauthorized webhook request.")


def _build_allowed_origins() -> List[str]:
    """Resolve explicit CORS origins; disallow wildcard '*' in production and by default."""
    is_prod = _is_production()
    allow_insecure = _allow_insecure_dev()
    raw = os.getenv("ALLOWED_ORIGINS", "").strip()
    if not raw:
        origins = [] if is_prod else [
            "http://localhost:7860",
            "http://127.0.0.1:7860",
            "http://localhost:8000",
            "http://127.0.0.1:8000",
        ]
    else:
        origins = [o.strip().rstrip("/") for o in raw.split(",") if o.strip()]
    if "*" in origins:
        origins = [o for o in origins if o != "*"]
        if allow_insecure and not is_prod:
            origins.append("*")
    for _cloud_env in ("RENDER_EXTERNAL_URL", "FIREBASE_HOSTING_URL", "PUBLIC_APP_URL", "RAILWAY_PUBLIC_DOMAIN", "SPACE_HOST"):
        _cloud_origin = os.getenv(_cloud_env, "").strip().rstrip("/")
        if _cloud_origin and not _cloud_origin.startswith(("http://", "https://")):
            _cloud_origin = f"https://{_cloud_origin}"
        if _cloud_origin and _cloud_origin not in origins:
            origins.append(_cloud_origin)
    return origins


# ── App Setup ─────────────────────────────────────────────────
app = FastAPI(
    title="SalesAI SDR API",
    description="Multi-Agent B2B Sales Automation API — IIT Jammu Capstone '26",
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

_allowed_origins = _build_allowed_origins()
_allow_wildcard = ("*" in _allowed_origins) and _allow_insecure_dev() and not _is_production()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"] if _allow_wildcard else _allowed_origins,
    allow_credentials=False if _allow_wildcard else True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Static Showcase & Capstone Web Portals ────────────────────
@app.get("/showcase", response_class=FileResponse)
def get_showcase():
    return FileResponse(os.path.join(ROOT, "SHOWCASE.html"))

@app.get("/portal", response_class=FileResponse)
def get_portal():
    return FileResponse(os.path.join(ROOT, "EVALUATION_PORTAL.html"))

@app.get("/report", response_class=FileResponse)
def get_report():
    return FileResponse(os.path.join(ROOT, "CAPSTONE_PROJECT_FINAL_REPORT.html"))

@app.get("/resume", response_class=FileResponse)
def get_resume():
    return FileResponse(os.path.join(ROOT, "VINAY_BHARDWAJ_RESUME.html"))

@app.get("/explainer", response_class=FileResponse)
def get_explainer():
    return FileResponse(os.path.join(ROOT, "STUDENT_EXPLAINER.html"))

@app.get("/", response_class=FileResponse)
@app.get("/stitch", response_class=FileResponse)
def get_stitch_ui():
    """Serve the live Google Stitch Graphite & Emerald Revenue Workbench."""
    return FileResponse(os.path.join(ROOT, "STITCH_PORTAL.html"))

# ── Agent Pool ────────────────────────────────────────────────
_agents: Dict = {}

def agents():
    global _agents
    if not _agents:
        _agents = {
            "research":  ProspectResearchAgent(),
            "qualify":   LeadQualificationAgent(),
            "email":     EmailWriterAgent(),
            "evaluator": OutreachEvaluatorAgent(),
            "objection": ObjectionHandlerAgent(),
            "crm":       CRMManagerAgent(),
            "meeting":   MeetingCoordinatorAgent(),
            "health":    DealHealthAgent(),
        }
    return _agents


# ── Pydantic Models ───────────────────────────────────────────

class VerifyLeadRequest(BaseModel):
    full_name: str = ""
    company: str
    email: str
    phone: str = ""
    website: str = ""
    industry: str = ""


class ResearchRequest(BaseModel):
    company_name: str
    contact_name: str
    contact_role: str = ""
    industry: str = ""
    website: str = ""

class QualifyRequest(BaseModel):
    lead_id: Optional[str] = None
    full_name: str
    company: str
    role: str = ""
    industry: str = ""
    budget: str = ""
    source: str = ""
    notes: str = ""
    email: str = ""
    phone: str = ""

class EmailRequest(BaseModel):
    lead_id: Optional[str] = None
    full_name: str
    company: str
    role: str = ""
    industry: str = ""
    email: str = ""
    email_type: str = "cold"
    sender_name: str = "Vinay Bhardwaj"
    sender_title: str = "Account Executive, SalesFlow CRM"
    send_email: bool = False
    intelligence: Optional[Dict] = None
    qualification: Optional[Dict] = None

class MeetingRequest(BaseModel):
    lead_id: Optional[str] = None
    full_name: str
    company: str
    role: str = ""
    email: str = ""
    meeting_type: str = "discovery"
    preferred_date: Optional[str] = None
    timezone: str = "IST"
    intelligence: Optional[Dict] = None
    qualification: Optional[Dict] = None

class ChatRequest(BaseModel):
    message: str
    mode: str = "chat"
    lead_company: str = ""
    lead_name: str = ""
    lead_id: Optional[str] = None

class PipelineRequest(BaseModel):
    lead_id: Optional[str] = None
    full_name: str
    company: str
    role: str = ""
    industry: str = ""
    email: str = ""
    phone: str = ""
    website: str = ""
    budget: str = ""
    source: str = ""
    notes: str = ""
    send_email: bool = False
    strict_http: bool = False

class AddLeadRequest(BaseModel):
    full_name: str
    company: str
    role: str = ""
    email: str = ""
    phone: str = ""
    industry: str = ""
    website: str = ""
    budget: str = ""
    source: str = "API"
    notes: str = ""

class StageUpdateRequest(BaseModel):
    stage: str
    temperature: Optional[str] = None
    score: Optional[int] = None

class N8NWebhookPayload(BaseModel):
    model_config = {"extra": "allow"}
    action: str = "WF-01"
    workflow_id: Optional[str] = None
    data: Dict[str, Any] = {}
    lead: Optional[Dict[str, Any]] = None
    source: str = "n8n"

class ObjectionRequest(BaseModel):
    objection_text: str
    objection_type: Optional[str] = None
    lead_id: Optional[str] = None
    lead_company: str = ""
    industry: str = ""

class HITLDecisionRequest(BaseModel):
    token: str
    reviewed_by: Optional[str] = "Vinay Bhardwaj (Sales Operations Director)"
    feedback: Optional[str] = ""
    edited_text: Optional[str] = None

class HITLCreateRequest(BaseModel):
    item_type: str = "proposal"
    title: str
    ai_draft: str
    lead_id: Optional[str] = None
    lead_name: str = ""
    lead_company: str = ""
    lead_email: str = ""
    deal_amount: str = "$45,000"
    risk_level: str = "Medium"
    ai_confidence_score: int = 88


# ── Health Check ──────────────────────────────────────────────

@app.get("/health")
def health_check():
    """API health check and Cloud SRE readiness probe (never crashes if primary DB is warming up)."""
    db_info = probe_primary_postgres(force=False)
    total_leads = 0
    try:
        conn = get_connection()
        try:
            total_leads = conn.cursor().execute("SELECT COUNT(*) FROM leads").fetchone()[0]
        finally:
            conn.close()
    except Exception:
        pass
    smtp = get_smtp_status()
    is_reconnecting = db_info.get("status") == "reconnecting"
    return {
        "status": "degraded" if is_reconnecting else "healthy",
        "timestamp": datetime.now().isoformat(),
        "agent_runtime": "OpenAI Agents SDK",
        "agent_model": os.getenv("OPENAI_AGENT_MODEL", os.getenv("GROQ_MODEL", os.getenv("GEMINI_MODEL", "gemini-2.5-flash"))),
        "ai_provider": os.getenv("AI_PROVIDER", "groq"),
        "openai_api_key_configured": bool(OPENAI_API_KEY),
        "abstract_api_configured": bool((os.getenv("ABSTRACT_API_KEY") or os.getenv("ABSTRACT_EMAIL_API_KEY") or "").strip()),
        "agents": ["research", "qualify", "email", "evaluator", "objection", "crm", "meeting", "health"],
        "database": db_info["target"],
        "database_backend": db_info["backend"],
        "database_status": db_info.get("status", "unknown"),
        "database_fallback_active": is_reconnecting,
        "retry_in_sec": db_info.get("retry_in_sec", 0),
        "database_error": db_info.get("pg_error", ""),
        "sqlite_wal_mode": not db_info["is_postgres"],
        "total_leads": total_leads,
        "email_transport": smtp.get("transport", "sandbox"),
        "smtp": smtp.get("status"),
        "version": "2.2.0"
    }


@app.get("/unsubscribe", response_class=HTMLResponse)
def unsubscribe_page(email: str = "", sig: str = ""):
    """Signed opt-out landing page for outreach compliance links (persists DNC record)."""
    import html as html_lib
    if not verify_unsubscribe_signature(email, sig):
        raise HTTPException(status_code=403, detail="Invalid or missing unsubscribe signature.")
    clean_email = email.strip()
    try:
        record_unsubscribe(clean_email, reason="signed_unsubscribe_link")
    except Exception:
        pass
    safe_email = html_lib.escape(clean_email)
    return HTMLResponse(
        f"<html><body style='font-family:sans-serif;max-width:520px;margin:60px auto;padding:24px;border:1px solid #e2e8f0;border-radius:10px;'>"
        f"<h2>Unsubscribed</h2><p><strong>{safe_email}</strong> has been permanently opted out of SalesFlow AI outreach.</p>"
        f"</body></html>"
    )


# ── Real Lead Verification & Research Endpoints ───────────────

@app.post("/api/lead/verify", dependencies=[Depends(require_api_auth), Depends(rate_limit_expensive)])
def verify_lead_endpoint(req: VerifyLeadRequest):
    """Verify a lead live on the internet (syntax, 200+ disposable blocklist, Abstract API, phone, DNS/MX, website, Wikipedia, news)."""
    try:
        return verify_real_lead(
            full_name=req.full_name,
            company=req.company,
            email=req.email,
            website=req.website,
            industry=req.industry,
            phone=req.phone,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/lead/verify-and-process", dependencies=[Depends(require_api_auth), Depends(rate_limit_expensive)])
def verify_and_process_lead(req: PipelineRequest, strict: bool = False):
    """Verify a lead live online, reject fakes cleanly, then run AI BANT, DB persistence, and optional real outreach/admin emails."""
    try:
        lead = req.model_dump()
        if not lead.get("lead_id"):
            lead["lead_id"] = generate_lead_id()

        verification = verify_real_lead(
            full_name=lead.get("full_name", ""),
            company=lead.get("company", ""),
            email=lead.get("email", ""),
            website=lead.get("website", ""),
            industry=lead.get("industry", ""),
            phone=lead.get("phone", ""),
        )
        if not lead.get("website") and verification.get("website_checked"):
            lead["website"] = verification["website_checked"]
        if not lead.get("phone") and verification.get("phone"):
            lead["phone"] = verification["phone"]

        if not verification.get("is_real_lead"):
            rejected_payload = {
                "status": "rejected_unverified",
                "http_code": 422,
                "lead_id": lead["lead_id"],
                "verification": verification,
                "composite_score": 0,
                "lead_temperature": "Unverified",
                "qualification_status": "UNVERIFIED_OR_FAKE",
                "saved_to_db": False,
                "ai_provider": "none",
                "fallback_mode": False,
                "error": "; ".join(verification.get("warnings") or ["Lead failed domain/email/phone verification."]),
                "warnings": verification.get("warnings", []),
                "summary": {
                    "lead_id": lead["lead_id"],
                    "company": lead.get("company", ""),
                    "verified_status": verification.get("verified_status"),
                    "verification_score": verification.get("verification_score", 0),
                    "bant_score": 0,
                    "temperature": "Unverified",
                    "qualification_status": "UNVERIFIED_OR_FAKE",
                    "warnings": verification.get("warnings", []),
                    "saved_to_db": False,
                },
            }
            if strict or req.strict_http:
                return JSONResponse(status_code=422, content=rejected_payload)
            return rejected_payload

        agent_pool = agents()
        intel = verification.get("enrichment", {})
        merged_intel = {
            "live_enrichment": intel,
            "verification": {
                "verified_status": verification["verified_status"],
                "verification_score": verification["verification_score"],
                "mx_records_found": verification["mx_records_found"],
                "website_live": verification["website_live"],
                "phone_valid": verification.get("phone_valid"),
            },
        }

        qual_result = agent_pool["qualify"].run({"lead": lead, "intelligence": merged_intel})
        qual_meta = get_last_ai_meta()
        qual = qual_result.get("qualification", {}) or {}
        score = int(qual.get("composite_score", 0) or 0)
        temp = qual.get("lead_temperature", "Cold")
        qual_status = qual.get("qualification_status", "UNKNOWN")

        lead.update({
            "composite_score": score,
            "lead_temperature": temp,
            "pipeline_stage": "Qualified" if score >= 60 else "New Lead",
            "deal_probability": qual.get("deal_probability", 0),
            "estimated_deal_size": qual.get("estimated_deal_size", ""),
            "source": lead.get("source") or "live-lead-verifier",
        })
        crm_result = agent_pool["crm"].run({"action": "log_lead", "data": lead})
        saved_lead_id = crm_result.get("lead_id") or lead["lead_id"]
        log_activity(
            saved_lead_id,
            "verified_and_scored",
            f"Verified ({verification['verified_status']}, {verification['verification_score']}/100) | BANT {score}/100 ({temp}) via {qual_meta.get('provider')}",
        )

        # Optional real outreach email + admin alert dispatch
        email_result = None
        admin_alert_result = None
        should_send = bool(req.send_email or os.getenv("AUTO_SEND_OUTREACH", "").lower() == "true")
        if should_send and "email" in agent_pool:
            try:
                generated = agent_pool["email"].run({
                    "lead": {**lead, "lead_id": saved_lead_id},
                    "intelligence": merged_intel,
                    "qualification": qual,
                    "email_type": "cold",
                    "sender_name": "Vinay Bhardwaj",
                    "sender_title": "Account Executive, SalesFlow AI",
                })
                email_payload = generated.get("email", {}) or {}
                email_result = send_and_log_cold_email(
                    {**lead, "lead_id": saved_lead_id},
                    email_payload,
                    sender_name="Vinay Bhardwaj",
                    lead_id=saved_lead_id,
                )
            except Exception as email_exc:
                email_result = {"success": False, "error": str(email_exc)}

        if should_send or os.getenv("ADMIN_EMAIL", "").strip():
            admin_alert_result = send_admin_alert_email(lead, verification, qual)

        db_info = get_db_backend_info()
        return {
            "status": "success",
            "http_code": 200,
            "lead_id": saved_lead_id,
            "verification": verification,
            "research": {"status": "success", "intelligence": merged_intel},
            "qualification": qual_result,
            "crm": crm_result,
            "email_dispatch": email_result,
            "admin_alert": admin_alert_result,
            "database_backend": db_info["backend"],
            "composite_score": score,
            "lead_temperature": temp,
            "qualification_status": qual_status,
            "ai_provider": qual_meta.get("provider", "unknown"),
            "fallback_mode": bool(qual_meta.get("fallback_mode")),
            "saved_to_db": True,
            "summary": {
                "lead_id": saved_lead_id,
                "company": lead["company"],
                "verified_status": verification["verified_status"],
                "verification_score": verification["verification_score"],
                "mx_records_found": verification["mx_records_found"],
                "website_live": verification["website_live"],
                "phone_valid": verification.get("phone_valid"),
                "bant_score": score,
                "temperature": temp,
                "qualification_status": qual_status,
                "deal_size": qual.get("estimated_deal_size", "Unknown"),
                "win_probability": qual.get("deal_probability", 0),
                "ai_provider": qual_meta.get("provider", "unknown"),
                "fallback_mode": bool(qual_meta.get("fallback_mode")),
                "email_dispatched": bool(email_result and email_result.get("success") and not email_result.get("simulated")),
                "saved_to_db": True,
            },
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/digest/send-admin", dependencies=[Depends(require_api_auth), Depends(rate_limit_expensive)])
def send_daily_digest_to_admin():
    """Send daily CRM pipeline summary digest to ADMIN_EMAIL (invoked by n8n WF-03 Schedule Trigger)."""
    import html as html_lib
    admin_to = os.getenv("ADMIN_EMAIL", "").strip()
    if not admin_to:
        return {"success": False, "skipped": True, "reason": "ADMIN_EMAIL is not configured"}
    stats = get_pipeline_stats()
    leads = get_all_leads(limit=10)
    db_info = get_db_backend_info()
    rows_html = "".join(
        f"<li><strong>{html_lib.escape(str(l.get('company') or ''))}</strong> — "
        f"{html_lib.escape(str(l.get('full_name') or ''))} "
        f"({html_lib.escape(str(l.get('lead_temperature') or ''))}, "
        f"BANT {html_lib.escape(str(l.get('composite_score', 0)))}/100)</li>"
        for l in leads[:5]
    ) or "<li>No leads recorded yet.</li>"
    html_body = (
        f"<h2>SalesFlow AI — Daily Pipeline Digest</h2>"
        f"<p><strong>Database:</strong> {html_lib.escape(str(db_info['backend']))}<br>"
        f"<strong>Total Leads:</strong> {int(stats.get('total_leads', 0) or 0)} · "
        f"<strong>Hot:</strong> {int(stats.get('hot_leads', 0) or 0)} · "
        f"<strong>Warm:</strong> {int(stats.get('warm_leads', 0) or 0)} · "
        f"<strong>Avg BANT:</strong> {html_lib.escape(str(stats.get('avg_score', 0)))}</p>"
        f"<h3>Recent Leads</h3><ul>{rows_html}</ul>"
    )
    res = send_email(
        to_email=admin_to,
        subject=f"[SalesFlow Digest] {stats.get('total_leads', 0)} Active Leads ({stats.get('hot_leads', 0)} Hot)",
        html_body=html_body,
        plain_text=f"Total leads: {stats.get('total_leads', 0)}, Hot: {stats.get('hot_leads', 0)}, Avg BANT: {stats.get('avg_score', 0)}",
    )
    return {"digest": res, "stats": stats}


# ── Research Endpoints ────────────────────────────────────────

@app.post("/api/research", dependencies=[Depends(require_api_auth), Depends(rate_limit_expensive)])
def research_prospect(req: ResearchRequest):
    """Research a prospect using real web data + AI."""
    try:
        result = agents()["research"].run({
            "company_name": req.company_name,
            "contact_name": req.contact_name,
            "contact_role": req.contact_role,
            "industry": req.industry,
            "website": req.website
        })
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ── Qualification Endpoints ───────────────────────────────────

@app.post("/api/qualify", dependencies=[Depends(require_api_auth), Depends(rate_limit_expensive)])
def qualify_lead(req: QualifyRequest):
    """Qualify a lead using BANT + ICP framework. Auto-saves to CRM."""
    try:
        lead_data = req.model_dump()
        if not lead_data.get("lead_id"):
            lead_data["lead_id"] = generate_lead_id()

        result = agents()["qualify"].run({"lead": lead_data, "intelligence": {}})
        qual = result.get("qualification", {})

        # Auto-save to CRM
        lead_data.update({
            "composite_score": qual.get("composite_score", 0),
            "lead_temperature": qual.get("lead_temperature", "Cold"),
            "pipeline_stage": "Qualified" if qual.get("composite_score", 0) >= 60 else "New Lead",
            "deal_probability": qual.get("deal_probability", 0),
            "estimated_deal_size": qual.get("estimated_deal_size", "")
        })
        upsert_lead(lead_data)
        log_activity(lead_data["lead_id"], "qualified", f"BANT score: {qual.get('composite_score', 0)}/100")

        result["lead_id"] = lead_data["lead_id"]
        result["saved_to_crm"] = True
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ── Email Endpoints ───────────────────────────────────────────

@app.post("/api/email", dependencies=[Depends(require_api_auth), Depends(rate_limit_expensive)])
def generate_email(req: EmailRequest):
    """Generate and optionally send a personalized email."""
    try:
        lead_data = {
            "lead_id": req.lead_id or generate_lead_id(),
            "full_name": req.full_name, "company": req.company,
            "role": req.role, "industry": req.industry, "email": req.email
        }

        result = agents()["email"].run({
            "lead": lead_data,
            "intelligence": req.intelligence or {},
            "qualification": req.qualification or {},
            "email_type": req.email_type,
            "sender_name": req.sender_name,
            "sender_title": req.sender_title
        })

        email_data = result.get("email", {})

        # Optionally send
        send_result = None
        if req.send_email and req.email:
            send_result = send_and_log_cold_email(lead_data, email_data, req.sender_name, lead_id=req.lead_id)
        elif req.send_email:
            send_result = simulate_email_send(lead_data, email_data)

        result["send_result"] = send_result
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ── Loop Engineering (10x Optimization) Endpoints ─────────────

class LoopOutreachRequest(BaseModel):
    lead: Dict[str, Any]
    intelligence: Optional[Dict[str, Any]] = None
    qualification: Optional[Dict[str, Any]] = None
    max_iterations: Optional[int] = 3

@app.post("/api/loop/outreach", dependencies=[Depends(require_api_auth), Depends(rate_limit_expensive)])
def loop_outreach_optimization(req: LoopOutreachRequest):
    """Execute recursive feedback loop (Plan -> Act -> Evaluate -> Refine) for 10x copy."""
    try:
        from salesai_agents.loop_engineering import loop_engine
        return loop_engine.optimize_outreach_loop(
            lead=req.lead,
            intelligence=req.intelligence,
            qualification=req.qualification,
            max_iterations=req.max_iterations or 3
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/loop/qualify", dependencies=[Depends(require_api_auth), Depends(rate_limit_expensive)])
def loop_qualification_consensus(req: LoopOutreachRequest):
    """Execute 3-pass self-correcting BANT consensus loop."""
    try:
        from salesai_agents.loop_engineering import loop_engine
        return loop_engine.optimize_qualification_loop(
            lead=req.lead,
            intelligence=req.intelligence
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/loop/benchmark", dependencies=[Depends(require_api_auth)])
def loop_revops_benchmark():
    """Retrieve 10x RevOps parametric simulation benchmark results."""
    try:
        from salesai_agents.loop_engineering import loop_engine
        return loop_engine.simulate_10x_revops_loop()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ── Meeting Endpoints ─────────────────────────────────────────

@app.post("/api/meeting/schedule", dependencies=[Depends(require_api_auth), Depends(rate_limit_expensive)])
def schedule_meeting(req: MeetingRequest):
    """Schedule a meeting + generate agenda + ICS file."""
    try:
        lead_data = {
            "lead_id": req.lead_id or generate_lead_id(),
            "full_name": req.full_name, "company": req.company,
            "role": req.role, "email": req.email
        }

        result = agents()["meeting"].run({
            "action": "schedule",
            "lead": lead_data,
            "intelligence": req.intelligence or {},
            "qualification": req.qualification or {},
            "meeting_type": req.meeting_type,
            "preferred_date": req.preferred_date,
            "timezone": req.timezone
        })

        # Also generate agenda
        agenda_result = agents()["meeting"].run({
            "action": "agenda",
            "lead": lead_data,
            "intelligence": req.intelligence or {},
            "qualification": req.qualification or {},
            "meeting_type": req.meeting_type
        })
        result["agenda"] = agenda_result.get("agenda", {})
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/meeting/brief", dependencies=[Depends(require_api_auth), Depends(rate_limit_expensive)])
def get_pre_meeting_brief(req: MeetingRequest):
    """Get pre-meeting research brief for the sales rep."""
    try:
        lead_data = {"lead_id": req.lead_id, "full_name": req.full_name, "company": req.company, "role": req.role}
        return agents()["meeting"].run({
            "action": "brief",
            "lead": lead_data,
            "intelligence": req.intelligence or {},
            "qualification": req.qualification or {}
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/meeting/followup", dependencies=[Depends(require_api_auth), Depends(rate_limit_expensive)])
def generate_meeting_followup(req: MeetingRequest, meeting_notes: str = ""):
    """Generate post-meeting follow-up email."""
    try:
        lead_data = {"lead_id": req.lead_id, "full_name": req.full_name, "company": req.company}
        return agents()["meeting"].run({
            "action": "followup",
            "lead": lead_data,
            "meeting_notes": meeting_notes
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ── Chat/Objection Endpoints ──────────────────────────────────

@app.post("/api/chat", dependencies=[Depends(require_api_auth), Depends(rate_limit_expensive)])
def chat_with_agent(req: ChatRequest):
    """Conversational objection handling + sales coaching."""
    try:
        result = agents()["objection"].run({
            "message": req.message,
            "lead_context": {
                "lead_id": req.lead_id,
                "company": req.lead_company,
                "first_name": req.lead_name.split()[0] if req.lead_name else "",
            },
            "session_id": req.lead_id or req.lead_company or "api-chat",
            "mode": req.mode
        })
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/objection/handle", dependencies=[Depends(require_api_auth), Depends(rate_limit_expensive)])
def handle_objection(req: ObjectionRequest):
    """Get full objection handling playbook."""
    try:
        result = agents()["objection"].run({
            "message": req.objection_text,
            "lead_context": {"company": req.lead_company, "industry": req.industry},
            "mode": "handle_objection"
        })
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ── Full Pipeline Endpoint ────────────────────────────────────

@app.post("/api/pipeline/full", dependencies=[Depends(require_api_auth), Depends(rate_limit_expensive)])
def run_full_pipeline(req: PipelineRequest):
    """
    Run the complete multi-agent SDR pipeline:
    Research → Qualify → Email → Evaluate → [HITL Gate] → Meeting → CRM
    """
    try:
        lead = req.model_dump()
        if not lead.get("lead_id"):
            lead["lead_id"] = generate_lead_id()

        agent_pool = agents()
        results = {"lead_id": lead["lead_id"], "pipeline_start": datetime.now().isoformat()}

        # 1. Research
        research = agent_pool["research"].run({
            "company_name": lead["company"],
            "contact_name": lead["full_name"],
            "contact_role": lead.get("role", ""),
            "industry": lead.get("industry", ""),
            "website": lead.get("website", "")
        })
        results["research"] = research
        intel = research.get("intelligence", {})

        # 2. Qualify
        qual_result = agent_pool["qualify"].run({"lead": lead, "intelligence": intel})
        results["qualification"] = qual_result
        qual = qual_result.get("qualification", {})

        # Update lead with qual data
        lead.update({
            "composite_score": qual.get("composite_score", 0),
            "lead_temperature": qual.get("lead_temperature", "Cold"),
            "pipeline_stage": "Qualified",
            "deal_probability": qual.get("deal_probability", 0),
            "estimated_deal_size": qual.get("estimated_deal_size", "")
        })

        # 3. Email
        email_result = agent_pool["email"].run({
            "lead": lead, "intelligence": intel, "qualification": qual,
            "email_type": "cold",
            "sender_name": "Vinay Bhardwaj",
            "sender_title": "Account Executive, SalesFlow CRM"
        })
        results["email"] = email_result
        email_payload = email_result.get("email", {})

        # 3b. Outreach Reflection Audit (8-Point Rubric)
        evaluator = agent_pool.get("evaluator") or OutreachEvaluatorAgent()
        eval_result = evaluator.run({
            "email_body": email_payload.get("email_body", email_payload.get("plain_text_version", "")),
            "subject_line": email_payload.get("subject_line_a", ""),
            "lead": lead,
            "intelligence": intel,
        })
        results["evaluation"] = eval_result

        # 4. Meeting
        meeting_result = agent_pool["meeting"].run({
            "action": "schedule", "lead": lead,
            "intelligence": intel, "qualification": qual,
            "meeting_type": "discovery"
        })
        results["meeting"] = meeting_result

        # 5. CRM
        crm_result = agent_pool["crm"].run({"action": "log_lead", "data": lead})
        results["crm"] = crm_result
        saved_lead_id = crm_result.get("lead_id") or lead["lead_id"]

        # 6. Human-in-the-Loop (HITL) Gate for Hot / High-Score leads
        hitl_item = None
        composite_score = int(qual.get("composite_score", 0) or 0)
        if qual.get("lead_temperature") == "Hot" or composite_score >= 70:
            hitl_item = create_approval_request(
                item_type="cold_email",
                title=f"Outreach Approval — {lead['company']} ({email_payload.get('subject_line_a', 'Cold Outreach')})",
                ai_draft=email_payload.get("plain_text_version") or email_payload.get("email_body", ""),
                lead_id=saved_lead_id,
                lead_name=lead.get("full_name", ""),
                lead_company=lead.get("company", ""),
                lead_email=lead.get("email", ""),
                deal_amount=qual.get("estimated_deal_size") or "$45,000",
                risk_level="Medium",
                ai_confidence_score=int(eval_result.get("total_score", 85) or 85),
            )
            results["hitl_approval"] = hitl_item

        results["pipeline_end"] = datetime.now().isoformat()
        results["status"] = "success"

        # Build summary
        results["summary"] = {
            "lead_id": saved_lead_id,
            "company": lead["company"],
            "bant_score": composite_score,
            "temperature": qual.get("lead_temperature", "Unknown"),
            "qualification_status": qual.get("qualification_status", "UNKNOWN"),
            "deal_size": qual.get("estimated_deal_size", "Unknown"),
            "win_probability": qual.get("deal_probability", 0),
            "email_subject": email_payload.get("subject_line_a", "N/A"),
            "estimated_reply_rate": (
                f"{eval_result.get('predicted_metrics', {}).get('predicted_reply_rate_pct')}%"
                if eval_result.get("predicted_metrics")
                else email_payload.get("estimated_reply_rate", "N/A")
            ),
            "outreach_audit_score": eval_result.get("total_score"),
            "outreach_verdict": eval_result.get("verdict"),
            "hitl_approval_token": hitl_item.get("approval_token") if hitl_item else None,
            "booking_link": meeting_result.get("booking_link", "N/A"),
            "suggested_meeting_time": meeting_result.get("suggested_times", [{}])[0].get("formatted", "N/A") if meeting_result.get("suggested_times") else "N/A",
            "crm_id": crm_result.get("lead_id", "N/A"),
            "saved_to_db": True
        }

        return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ── CRM Endpoints ─────────────────────────────────────────────

@app.get("/api/leads", dependencies=[Depends(require_api_auth)])
def list_leads(stage: Optional[str] = None, temperature: Optional[str] = None, limit: int = 50):
    """Get all leads with optional filters and Do-Not-Contact opt-out flags."""
    try:
        leads = get_all_leads(stage=stage, temperature=temperature, limit=limit)
        dnc_set = get_unsubscribed_emails()
        for ld in leads:
            em = (ld.get("email") or "").strip().lower()
            ld["unsubscribed"] = bool(em and em in dnc_set)
        return {"leads": leads, "count": len(leads), "timestamp": datetime.now().isoformat()}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/leads/{lead_id}", dependencies=[Depends(require_api_auth)])
def get_lead_detail(lead_id: str):
    """Get full lead profile with activities, emails, meetings."""
    result = agents()["crm"].run({"action": "get_lead", "data": {"lead_id": lead_id}})
    if result.get("status") == "error":
        raise HTTPException(status_code=404, detail=result.get("message"))
    return result

@app.post("/api/leads", dependencies=[Depends(require_api_auth)])
def create_lead(req: AddLeadRequest):
    """Add a new lead to CRM."""
    try:
        lead_data = req.model_dump()
        lead_data["lead_id"] = generate_lead_id()
        result = agents()["crm"].run({"action": "log_lead", "data": lead_data})
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.patch("/api/leads/{lead_id}/stage", dependencies=[Depends(require_api_auth)])
def update_lead_stage_endpoint(lead_id: str, req: StageUpdateRequest):
    """Update a lead's pipeline stage."""
    result = agents()["crm"].run({
        "action": "update_stage",
        "data": {"lead_id": lead_id, "stage": req.stage, "temperature": req.temperature, "score": req.score}
    })
    if result.get("status") == "error":
        raise HTTPException(status_code=404, detail=result.get("message"))
    return result

@app.get("/api/pipeline/stats", dependencies=[Depends(require_api_auth)])
def pipeline_stats():
    """Get pipeline summary stats."""
    try:
        stats = get_pipeline_stats()
        return {"stats": stats, "timestamp": datetime.now().isoformat()}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/pipeline/report", dependencies=[Depends(require_api_auth), Depends(rate_limit_expensive)])
def pipeline_report():
    """Get full AI-generated pipeline report."""
    try:
        return agents()["crm"].run({"action": "get_pipeline"})
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/deal-health", dependencies=[Depends(require_api_auth), Depends(rate_limit_expensive)])
def get_pipeline_deal_health():
    """Autonomous RevOps pipeline audit and deal-slippage assessment."""
    try:
        return agents()["health"].run_pipeline_audit()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/battlecards", dependencies=[Depends(require_api_auth)])
def list_battlecards():
    """Get all competitor battlecards and competitive differentiators."""
    return {"competitors": list(BATTLECARDS.keys()), "battlecards": BATTLECARDS}

@app.get("/api/battlecards/{competitor}", dependencies=[Depends(require_api_auth)])
def get_battlecard_endpoint(competitor: str):
    """Get specific competitor battlecard."""
    card = query_battlecard(competitor)
    if not card:
        raise HTTPException(status_code=404, detail=f"No battlecard found for '{competitor}'. Available: {list(BATTLECARDS.keys())}")
    return card

@app.get("/api/roi-calculator", dependencies=[Depends(require_api_auth)])
def get_roi_calculator(team_size: int = 5, current_crm: str = "HubSpot"):
    """Get customized ROI metrics and projected annual savings."""
    return get_roi_summary(team_size=team_size, current_crm=current_crm)

@app.get("/api/pipeline/forecast", dependencies=[Depends(require_api_auth)])
def revenue_forecast():
    """Get revenue forecast."""
    try:
        return agents()["crm"].run({"action": "forecast"})
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/knowledge/search", dependencies=[Depends(require_api_auth)])
def search_knowledge_endpoint(q: str = ""):
    """Search the RAG Sales Knowledge Base (case studies, battlecards, playbooks)."""
    query = (q or "").strip()
    if not query:
        return {"query": "", "results": [], "count": 0}
    res = search_sales_knowledge(query)
    if isinstance(res, dict):
        return {"query": query, **res}
    return {"query": query, "results": res, "count": len(res) if hasattr(res, "__len__") else 0}


@app.get("/api/audit", dependencies=[Depends(require_api_auth)])
def audit_trail(limit: int = 50):
    """Return recent persisted CRM activities, opt-out count, and DB backend status."""
    try:
        activities = get_recent_activities(limit=limit)
        dnc_set = get_unsubscribed_emails()
        return {
            "activities": activities,
            "count": len(activities),
            "unsubscribed_count": len(dnc_set),
            "database": get_db_backend_info(),
            "timestamp": datetime.now().isoformat(),
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/metrics", dependencies=[Depends(require_api_auth)])
def platform_metrics():
    """Aggregate live pipeline KPIs, real dollar value buckets, HITL queue metrics, email relay health, and DB SRE state."""
    try:
        stats = get_pipeline_stats()
        all_leads = get_all_leads(limit=1000)
        pending = get_pending_approvals()
        history = get_approval_history()
        dnc_set = get_unsubscribed_emails()
        smtp = get_smtp_status()
        db_info = get_db_backend_info()

        total_val = 0.0
        low_val = moderate_val = high_val = 0.0
        low_cnt = moderate_cnt = high_cnt = 0
        for ld in all_leads:
            amt = estimate_deal_amount(ld.get("estimated_deal_size")) or estimate_deal_amount(ld.get("budget")) or 25000.0
            total_val += amt
            score = int(ld.get("composite_score") or 0)
            if score >= 75:
                low_cnt += 1
                low_val += amt
            elif score >= 45:
                moderate_cnt += 1
                moderate_val += amt
            else:
                high_cnt += 1
                high_val += amt

        approved_cnt = sum(1 for h in history if "approved" in str(h.get("status", "")).lower())
        rejected_cnt = sum(1 for h in history if "rejected" in str(h.get("status", "")).lower())
        total_decided = approved_cnt + rejected_cnt
        return {
            "pipeline": stats,
            "pipeline_value_usd": round(total_val),
            "deal_health_buckets": {
                "low_risk": {"count": low_cnt, "value_usd": round(low_val)},
                "moderate_risk": {"count": moderate_cnt, "value_usd": round(moderate_val)},
                "high_risk": {"count": high_cnt, "value_usd": round(high_val)},
            },
            "hitl": {
                "pending_count": len(pending),
                "total_decisions": total_decided,
                "approved_count": approved_cnt,
                "rejected_count": rejected_cnt,
                "approval_rate_pct": round((approved_cnt / total_decided) * 100, 1) if total_decided else 0.0,
            },
            "compliance": {"unsubscribed_count": len(dnc_set)},
            "email_transport": smtp,
            "database": db_info,
            "timestamp": datetime.now().isoformat(),
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/workflows", dependencies=[Depends(require_api_auth)])
def list_workflows():
    """List Tab 1 n8n workflows metadata with live JSON node counts for Stitch UI & integrations."""
    specs = [
        ("WF-01", "Lead Capture & Registration", "POST /webhook/capture-lead", "01_lead_capture_registration.json", "Instant intake, schema normalization, CRM commit & welcome dispatch."),
        ("WF-02", "Lead Scoring & BANT Qualification", "POST /webhook/qualify-lead", "02_ai_lead_scoring_qualification.json", "100-point algorithmic BANT evaluation & win probability routing."),
        ("WF-03", "Sales Rep Assignment & CRM Update", "POST /webhook/assign-rep", "03_sales_rep_assignment_crm.json", "Territory load balancing & instant PostgreSQL owner mutation."),
        ("WF-04", "Automated Follow-ups & Scheduler", "Cron Every 8h", "04_automated_followup_meeting_scheduler.json", "5-touch cadence sequencing & Argon multi-timezone calendar sync."),
        ("WF-05", "Proposal Generation & HITL Approval", "POST /webhook/generate-proposal", "05_proposal_generation_human_approval.json", "Commercial SLA drafting routed through cryptographic HITL gate."),
        ("WF-06", "Sales Dashboard & Weekly Analytics", "Cron Mon 08:00", "06_sales_dashboard_analytics_report.json", "Executive pipeline digest, slippage alerts & ARR forecast."),
    ]
    wf_dir = os.path.join(ROOT, "Tab1_SalesFlow_N8N", "workflows")
    workflows = []
    total_nodes = 0
    for wid, name, ep, fname, desc in specs:
        fpath = os.path.join(wf_dir, fname)
        nodes_meta = []
        if os.path.isfile(fpath):
            try:
                raw = json.load(open(fpath, "r", encoding="utf-8"))
                nodes_meta = [
                    {"name": n.get("name", "Node"), "type": str(n.get("type", "")).split(".")[-1]}
                    for n in (raw.get("nodes") or [])
                ]
            except Exception:
                nodes_meta = []
        ncount = len(nodes_meta)
        total_nodes += ncount
        workflows.append({
            "id": wid,
            "name": name,
            "endpoint": ep,
            "file": fname,
            "description": desc,
            "node_count": ncount,
            "nodes": nodes_meta[:8],
        })
    return {"workflows": workflows, "count": len(workflows), "total_nodes": total_nodes}


@app.post("/api/workflows/run", dependencies=[Depends(require_api_auth), Depends(rate_limit_expensive)])
def execute_workflow_api(payload: N8NWebhookPayload):
    """Execute a local deterministic/AI workflow pipeline (WF-01..WF-06) with rate limiting & auth."""
    wf_id = (payload.workflow_id or payload.action or "WF-01").strip().upper()
    if wf_id not in {"WF-01", "WF-02", "WF-03", "WF-04", "WF-05", "WF-06"}:
        raise HTTPException(status_code=400, detail=f"Unsupported workflow_id '{wf_id}'. Expected WF-01..WF-06.")
    lead_data = dict(payload.data or payload.lead or {})
    if not lead_data:
        extra = {k: v for k, v in payload.__dict__.items() if k not in ("action", "workflow_id", "data", "lead", "source")}
        lead_data = extra
    try:
        res = run_node_pipeline(wf_id, lead_data, is_live_webhook=False, send_live_smtp=False)
        return {"status": "processed", "workflow": wf_id, **res}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/db/probe", dependencies=[Depends(require_api_auth)])
def probe_database_endpoint():
    """Force a primary PostgreSQL SRE health probe and reconcile buffered fallback rows if back online."""
    return {"database": probe_primary_postgres(force=True), "timestamp": datetime.now().isoformat()}


# ── Human-in-the-Loop (HITL) Supervisory Endpoints ─────────────

@app.get("/api/hitl/pending", dependencies=[Depends(require_api_auth)])
def list_pending_approvals():
    """List all AI-generated assets pending human review and sign-off, enriched with DNC opt-out status."""
    approvals = get_pending_approvals()
    dnc_set = get_unsubscribed_emails()
    for item in approvals:
        em = (item.get("lead_email") or "").strip().lower()
        item["unsubscribed"] = bool(em and em in dnc_set)
    return {"pending_count": len(approvals), "approvals": approvals}

@app.get("/api/hitl/history", dependencies=[Depends(require_api_auth)])
def list_approval_history():
    """List full audit trail of human supervisory approvals and rejections."""
    history = get_approval_history()
    return {"total_decisions": len(history), "history": history}

@app.get("/api/hitl/{token_or_id}", dependencies=[Depends(require_api_auth)])
def get_approval_item(token_or_id: str):
    """Retrieve details of a single approval request."""
    item = get_approval_by_token(token_or_id)
    if not item and token_or_id.isdigit():
        from tools.crm_database import get_approval_by_id
        item = get_approval_by_id(int(token_or_id))
    if not item:
        raise HTTPException(status_code=404, detail=f"Approval request '{token_or_id}' not found.")
    return item

@app.post("/api/hitl/approve", dependencies=[Depends(require_hitl_auth)])
def approve_request(req: HITLDecisionRequest):
    """Approve an AI draft and trigger real action (SMTP email / CRM stage progression)."""
    res = process_approval_decision(
        token_or_id=req.token,
        decision="approve",
        feedback=req.feedback or "Approved by manager",
        reviewed_by=req.reviewed_by or "Sales Director",
        edited_text=req.edited_text
    )
    if not res.get("success"):
        raise HTTPException(status_code=400, detail=res.get("error", "Approval failed"))
    return res

@app.post("/api/hitl/reject", dependencies=[Depends(require_hitl_auth)])
def reject_request(req: HITLDecisionRequest):
    """Reject an AI draft and record corrective human feedback for the SDR agent."""
    res = process_approval_decision(
        token_or_id=req.token,
        decision="reject",
        feedback=req.feedback or "Rejected by manager — requires rework",
        reviewed_by=req.reviewed_by or "Sales Director"
    )
    if not res.get("success"):
        raise HTTPException(status_code=400, detail=res.get("error", "Rejection failed"))
    return res

@app.post("/api/hitl/edit", dependencies=[Depends(require_hitl_auth)])
def edit_and_approve_request(req: HITLDecisionRequest):
    """Save human manager edits and approve with custom terms."""
    if not req.edited_text:
        raise HTTPException(status_code=400, detail="Edited text is required for edit-and-approve.")
    res = process_approval_decision(
        token_or_id=req.token,
        decision="edit",
        feedback=req.feedback or "Approved with human edits",
        reviewed_by=req.reviewed_by or "Sales Director",
        edited_text=req.edited_text
    )
    if not res.get("success"):
        raise HTTPException(status_code=400, detail=res.get("error", "Edit approval failed"))
    return res

@app.post("/api/hitl/seed", dependencies=[Depends(require_hitl_auth)])
def seed_hitl_queue():
    """Seed test approval items into the HITL queue for live evaluator demonstrations (disabled in production)."""
    if _is_production():
        raise HTTPException(status_code=403, detail="HITL queue seeding is disabled in production.")
    seed_default_hitl_queue()
    return {"status": "seeded", "pending": get_pending_approvals()}


# ── N8N Webhook ───────────────────────────────────────────────

@app.post("/webhook/n8n", dependencies=[Depends(require_webhook_auth), Depends(rate_limit_expensive)])
async def n8n_webhook(payload: N8NWebhookPayload, background_tasks: BackgroundTasks):
    """
    Universal N8N webhook receiver.
    Routes to appropriate agent based on action.
    
    Actions:
        research    — Research a prospect
        qualify     — Qualify a lead
        email       — Generate email
        pipeline    — Run full pipeline
        add_lead    — Add lead to CRM
        update_stage — Update lead stage
    """
    action = payload.workflow_id or payload.action or "WF-01"
    data = payload.data or payload.lead or {}
    if not data:
        # Pull extra attributes sent in root of JSON
        extra_fields = {k: v for k, v in payload.__dict__.items() if k not in ("action", "workflow_id", "data", "lead", "source")}
        if extra_fields:
            data = extra_fields

    try:
        # Check if this is a direct workflow execution request (WF-01 to WF-06)
        wf_target = None
        act_upper = action.upper().strip()
        if act_upper in ["WF-01", "WF-02", "WF-03", "WF-04", "WF-05", "WF-06"]:
            wf_target = act_upper
        elif "capture" in action.lower():
            wf_target = "WF-01"
        elif "proposal" in action.lower():
            wf_target = "WF-05"
        elif "dashboard" in action.lower() or "analytics" in action.lower():
            wf_target = "WF-06"

        if wf_target:
            node_res = run_node_pipeline(wf_target, data, is_live_webhook=True, send_live_smtp=True)
            return {
                "status": "processed",
                "workflow": wf_target,
                "action": action,
                "nodes_executed": node_res["total_nodes"],
                "summary": node_res["summary"],
                "telemetry": json.loads(node_res["telemetry_json"])
            }

        if action == "research":
            result = agents()["research"].run(data)
        elif action == "qualify":
            lead_info = data.get("lead", data)
            result = agents()["qualify"].run({"lead": lead_info, "intelligence": data.get("intelligence", {})})
            if lead_info.get("email") or lead_info.get("full_name"):
                qual = result.get("qualification", {})
                score = int(qual.get("composite_score") if qual.get("composite_score") is not None else (result.get("score") or result.get("composite_score") or 0))
                temp = qual.get("lead_temperature") or ("Hot" if score >= 75 else ("Warm" if score >= 50 else "Cold"))
                lead_id = upsert_lead({
                    **lead_info,
                    "composite_score": score,
                    "lead_temperature": temp,
                    "pipeline_stage": "Qualified" if score >= 60 else "New Lead",
                })
                log_activity(lead_id, "bant_scored", f"BANT Qualification via N8N Webhook: {score}/100", "qualified" if score >= 60 else "nurture", "N8N Webhook Bridge")
                result["lead_id"] = lead_id
                result["score"] = score
                result["lead_temperature"] = temp
                result["pipeline_stage"] = "Qualified" if score >= 60 else "New Lead"
                result["assigned_rep"] = "Sarah Jenkins (Senior AE)" if score >= 70 else "Marcus Cole (SDR)"
        elif action == "email":
            result = agents()["email"].run({
                "lead": data, "intelligence": data.get("intelligence", {}),
                "qualification": data.get("qualification", {}),
                "email_type": data.get("email_type", "cold"),
                "sender_name": data.get("sender_name", "Vinay Bhardwaj"),
                "sender_title": data.get("sender_title", "Account Executive, SalesFlow CRM")
            })
        elif action == "pipeline":
            result = {"message": "Use POST /api/pipeline/full for full pipeline", "status": "redirect"}
        elif action == "add_lead":
            lead_info = data.get("lead", data)
            lead_id = upsert_lead(lead_info)
            log_activity(lead_id, "lead_created", f"Lead {lead_info.get('full_name')} registered via Webhook", "success", "N8N Webhook Bridge")
            result = {"status": "success", "lead_id": lead_id, "action": "lead_added"}
        elif action == "update_stage":
            success = update_lead_stage(data.get("lead_id"), data.get("stage"), data.get("temperature"), data.get("score"))
            result = {"status": "success" if success else "error", "action": "stage_updated"}
        elif action == "schedule_meeting":
            result = agents()["meeting"].run({"action": "schedule", "lead": data, **data})
        else:
            result = {"status": "error", "message": f"Unknown action: {action}"}

        return {
            "status": "processed",
            "action": action,
            "source": payload.source,
            "timestamp": datetime.now().isoformat(),
            "result": result
        }
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"status": "error", "action": action, "error": str(e), "timestamp": datetime.now().isoformat()}
        )


# ── Run ───────────────────────────────────────────────────────

if __name__ == "__main__":
    print("🚀 Starting SalesAI SDR FastAPI Backend...")
    print("   Docs:     http://localhost:8000/docs")
    print("   N8N Hook: http://localhost:8000/webhook/n8n")
    print("   Health:   http://localhost:8000/health")
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=False)
