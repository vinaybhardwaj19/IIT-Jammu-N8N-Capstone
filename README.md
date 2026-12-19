# SalesFlow AI & SalesAI SDR — Multi-Agent B2B Sales Automation

**IIT Jammu Summer School 2026 | Capstone Submission | Vinay Bhardwaj**

Live Production Deployment: **https://salesflow-iit-jammu.onrender.com/**
- Primary UI (`/` and `/stitch`): **Google Stitch Graphite & Emerald Revenue Workbench** (~151 KB lean HTML/Tailwind client wired to live FastAPI routes)
- Classic Dashboard (`/classic`): Gradio 6 multi-tab workbench
- API Reference (`/docs`): FastAPI OpenAPI / Swagger UI
- Health Probe (`/health`): Public SRE readiness endpoint (redacts DB hostnames & lead counts)

---

## Capstone Tracks Covered

### 1. Assignment 4 — n8n AI CRM & Sales Automation (`Tab1_SalesFlow_N8N/`)
- **6 Core Workflows (`WF-01` – `WF-06`):** **72 functional nodes** total (exceeds the 20–25 node assignment target and expanded from the initial 50-node baseline):
  | Workflow | File | Nodes | Trigger / Purpose |
  |---|---|---:|---|
  | `WF-01` | `01_lead_capture_registration.json` | 12 | Lead capture, validation, deduplication & CRM commit |
  | `WF-02` | `02_ai_lead_scoring_qualification.json` | 11 | BANT scoring & win probability routing |
  | `WF-03` | `03_sales_rep_assignment_crm.json` | 11 | Territory routing & CRM stage update |
  | `WF-04` | `04_automated_followup_meeting_scheduler.json` | 13 | Automated follow-ups & meeting scheduling |
  | `WF-05` | `05_proposal_generation_human_approval.json` | 14 | Proposal drafting & Human-in-the-Loop (HITL) approval gate |
  | `WF-06` | `06_sales_dashboard_analytics_report.json` | 11 | Pipeline dashboard & weekly analytics report |
- **3 Cloud-Ready Workflows:** `Tab1_SalesFlow_N8N/cloud_workflows/` (header-auth hardened webhook callers)
- **12 Extended Industry Workflows:** `industry_level_workflows/` (voice, WhatsApp HMAC, MCP, Sheets, Telegram/Reddit allowlists, video pipelines — zero hardcoded API keys)
- **Runtime Note (n8n JSONs vs Live Python Backend):** The core `WF-01`–`WF-06` JSON exports store deterministic n8n nodes (including `AI: Generate Sales Proposal` code template in `WF-05`) and require n8n Credential Store bindings when imported into a self-hosted n8n instance. All live AI inference on Render runs in Python via the **OpenAI Agents SDK** + **Groq (`openai/gpt-oss-120b`)**, executed locally through `workflow_node_engine.py` or `/api/workflows/run`.

### 2. Project 2 — AI Sales Development Representative (`Tab2_SalesAI_Agents/`)
- **OpenAI Agents SDK Runtime (`sdk_runtime.py`):** 8 specialized agents running **`openai/gpt-oss-120b`** via Groq (with deterministic high-load fallback when provider quotas saturate):
  1. `research` (`ProspectResearchAgent`) — Live web, DNS/MX, Wikipedia, HackerNews enrichment
  2. `qualify` (`LeadQualificationAgent`) — 100-point BANT qualification & ICP scoring
  3. `email` (`EmailWriterAgent`) — Personalized cold email & 5-touch cadence generation
  4. `evaluator` (`OutreachEvaluatorAgent`) — 8-point copy rubric & recursive loop critique
  5. `objection` (`ObjectionHandlerAgent`) — Objection handling & roleplay coaching
  6. `crm` (`CRMManagerAgent`) — PostgreSQL / SQLite WAL CRUD, Kanban & forecasting
  7. `meeting` (`MeetingCoordinatorAgent`) — Discovery agendas & timezone-aware scheduling
  8. `health` (`DealHealthAgent`) — Pipeline slippage & deal-health sentinel

---

## Production Stack & Security Posture

- **Hosting:** Render Docker Web Service (`Dockerfile` running non-root `USER appuser`, `render.yaml`, `Procfile`)
- **Database:** **Supabase PostgreSQL** (`psycopg2.pool.ThreadedConnectionPool`) with automatic SRE circuit breaker & local **SQLite WAL** fallback (`sync_sqlite_fallback_to_postgres()` on recovery)
- **Outbound Email Relay:** **Gmail Apps Script HTTPS Web App** (bypasses cloud outbound SMTP blocks) with strict JSON `{ ok: true }` delivery confirmation + persistent HMAC-signed `/unsubscribe` Do-Not-Contact enforcement
- **Authentication (Fail-Closed):** All `/api/*` endpoints return **`HTTP 401`** without a valid `API_AUTH_TOKEN` (`X-API-Key` or `Authorization: Bearer`), returning `503` if secrets are missing in production. `/webhook/n8n` enforces `WEBHOOK_HMAC_SECRET` / `X-Hub-Signature-256`. HITL approvals enforce `HITL_ADMIN_PIN`.
- **CORS & Input Hardening:** Explicit origin allow-list (wildcard `*` disabled in production), `html.escape()` across UI renderers, `bleach` HTML sanitization in email dispatch, SSRF private-IP/metadata blocking, and persistent DB-backed sliding-window rate limiting (`429`).

---

## Architecture & Workflow Diagrams

All clean diagrams live under [`docs/diagrams/`](docs/diagrams/):

| Architecture | Database Design |
|---|---|
| ![SalesFlow Architecture](docs/diagrams/salesflow_architecture_evidence.png) | ![SalesFlow DB Design](docs/diagrams/salesflow_database_design.png) |
| ![SalesAI Architecture](docs/diagrams/salesai_architecture_evidence.png) | ![SalesAI DB Design](docs/diagrams/salesai_database_design.png) |

Workflow diagrams:
- [WF-01 Lead Capture](docs/diagrams/01_lead_capture_registration_diagram.png)
- [WF-02 Lead Scoring & Qualification](docs/diagrams/02_ai_lead_scoring_qualification_diagram.png)
- [WF-03 Sales Rep Assignment](docs/diagrams/03_sales_rep_assignment_crm_diagram.png)
- [WF-04 Follow-ups & Scheduler](docs/diagrams/04_automated_followup_meeting_scheduler_diagram.png)
- [WF-05 Proposal & HITL Approval](docs/diagrams/05_proposal_generation_human_approval_diagram.png)
- [WF-06 Dashboard & Analytics](docs/diagrams/06_sales_dashboard_analytics_report_diagram.png)

---

## Repository Structure

```text
IIT-Jammu-N8N-Capstone/
├── app.py                        # Production entrypoint (Stitch UI at /, Gradio at /classic, FastAPI /api/*)
├── api_server.py                 # FastAPI REST API, fail-closed auth, HITL, webhooks, /health
├── STITCH_PORTAL.html            # Live-wired Google Stitch Graphite & Emerald workbench (/)
├── gradio_app.py                 # Gradio 6 Classic multi-tab workbench (/classic)
├── main.py                       # CLI orchestrator & interactive sales copilot
├── launch.py                     # Local multi-service launcher
├── workflow_node_engine.py       # Deterministic/AI WF-01..WF-06 node runner
├── migrate_to_supabase.py        # Idempotent SQLite -> Supabase PostgreSQL migration script
├── Dockerfile / render.yaml      # Non-root container & Render deployment specification
├── requirements.txt / runtime.txt
├── Tab1_SalesFlow_N8N/           # 6 core n8n workflows (72 nodes), 3 cloud workflows, SQL schema & docs
├── Tab2_SalesAI_Agents/          # OpenAI Agents SDK runtime, 8 agents, CRM/Email/RAG/RevOps tools
├── industry_level_workflows/     # 12 hardened extended industry n8n workflows
├── docs/diagrams/                # Architecture, DB design & WF-01..WF-06 diagrams
├── screenshots/                  # Verified UI & workflow execution screenshots
├── submission/                   # Final internship report + verified PPT pair in submission/verified/
└── tests/                        # Pytest suite (48 unit/security/integration tests) & import check
```

---

## Quick Start (Local)

```bash
# 1. Install dependencies
python -m pip install -r requirements.txt

# 2. Configure local environment (never commit .env)
cp .env.example .env

# 3. Run verification tests
python tests/test_all_imports.py
python -m pytest tests/test_platform.py tests/test_loop_engineering.py -v

# 4. Launch unified server (Stitch UI at /, Gradio at /classic, API docs at /docs)
python app.py
```

### Final Submission Deliverables
- **Internship Report:** [`submission/IIT_Jammu_Summer_School_2026_Final_Internship_Report.docx`](submission/IIT_Jammu_Summer_School_2026_Final_Internship_Report.docx)
- **Reviewed n8n Deck (Assignment 4):** [`submission/verified/Presentation_N8N_Assignment4_SalesFlow_Reviewed_Final.pptx`](submission/verified/Presentation_N8N_Assignment4_SalesFlow_Reviewed_Final.pptx)
- **Reviewed AI Agents Deck (Project 2):** [`submission/verified/Presentation_AIAgents_Assignment2_SalesAI_SDR_Reviewed_Final.pptx`](submission/verified/Presentation_AIAgents_Assignment2_SalesAI_SDR_Reviewed_Final.pptx)
- **Requirements Checklist:** [`submission/ASSIGNMENT_REQUIREMENTS_CHECKLIST.md`](submission/ASSIGNMENT_REQUIREMENTS_CHECKLIST.md)
