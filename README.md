# 🚀 SalesAI SDR — Multi-Agent Sales Intelligence System
### IIT Summer School 2026 | Capstone Project | Vinay Bhardwaj

---

## ⚠️ Entry Point & Repository Layout

> **Run everything from the repository root (`python main.py`)** — `salesai-sdr/main.py` is a thin compatibility wrapper that forwards directly to root [`main.py`](main.py).

---

## 🏗️ Project Architecture

```
IIT PROJECT 1/
├── main.py                      ← ✅ PRIMARY ENTRY POINT (Gradio 7860 + FastAPI 8000)
├── launch.py                    ← Service launcher & quick health diagnostics
├── gradio_app.py                ← Interactive Multi-Tab Gradio Web Dashboard (port 7860)
├── api_server.py                ← FastAPI REST API + N8N & HITL endpoints (port 8000)
├── workflow_node_engine.py      ← Deterministic/AI node-by-node N8N execution engine
├── Tab2_SalesAI_Agents/         ← Multi-Agent Core (7 specialists, RAG, CRM SQLite, Loop Engine)
│   ├── main.py                  ← CLI Orchestrator & Demo Leads
│   └── src/
│       ├── salesai_agents/      ← Research, Qualify, Email, Meeting, Objection, CRM, DealHealth, Evaluator, LoopEngine
│       └── tools/               ← SQLite CRM + HITL DB, Web Research, Email SMTP, RAG Battlecards, RevOps Kanban
├── Tab1_SalesFlow_N8N/          ← 6 Core N8N JSON Workflows (72 nodes total)
├── industry_level_workflows/    ← 12 Extended Industry N8N JSON Workflows
├── salesai-sdr/                 ← Compatibility wrapper package forwarding to root main.py
└── tests/                       ← Automated pytest unit & integration suite
```

---

## ⚡ Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure Environment Variables
Copy `.env.example` to `.env` and fill in your credentials:
```env
AI_PROVIDER=gemini
GEMINI_API_KEY=your_gemini_api_key_here
ENVIRONMENT=development

# Optional API & Webhook Security (required when ENVIRONMENT=production)
API_AUTH_TOKEN=your_hitl_api_token
WEBHOOK_HMAC_SECRET=your_webhook_secret
ALLOWED_ORIGINS=http://localhost:7860,http://localhost:8000

# Optional: For live email dispatch after Human Approval Gate
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your_email@gmail.com
SMTP_PASSWORD=your_app_password
```

### 3. Run All 4 Capstone Demonstration Scenarios
```bash
python main.py --demo
```
This runs all 4 IIT required scenarios:
- Scenario 1: Full Multi-Agent SDR Pipeline (`Research → Qualify → Email → Meeting → CRM`)
- Scenario 2: Multi-Turn Conversational Memory (`ObjectionHandlerAgent`)
- Scenario 3: Closed-Loop Copy Optimization (`Plan → Act → Evaluate → Refine`)
- Scenario 4: Human-in-the-Loop Approval Gate (Approve vs Reject)

### 4. Launch Web Dashboard & REST API
```bash
python main.py
# Gradio Web Dashboard : http://127.0.0.1:7860
# FastAPI REST API     : http://127.0.0.1:8000
# Swagger API Docs     : http://127.0.0.1:8000/docs
```

### 5. Interactive CLI Mode
```bash
python main.py --cli
```

### 6. Run Full Test Suite
```bash
python main.py --test
# or directly:
pytest tests -v
```

### 7. Cloud Deployment (Render / Docker / Firebase Hosting)
- **Render (Full Stack):** Push to GitHub and deploy via [`render.yaml`](render.yaml) (`python app.py`, healthcheck `/health`).
- **Docker:** `docker build -t salesflow-ai . && docker run -p 7860:7860 salesflow-ai`
- **Firebase Hosting + Backend:** See [`DEPLOY_TO_RENDER.md`](DEPLOY_TO_RENDER.md) and [`firebase.json`](firebase.json) to serve `firebase_public/` alongside your Render or Cloud Run backend.

---

## 🤖 6-Agent Swarm Architecture

```
SDROrchestratorAgent
       │
       ▼ HANDOFF
ProspectResearchAgent (WebResearchTool)
       │
       ▼ HANDOFF
CompanyIntelligenceAgent (CompanyIntelligenceTool)
       │
       ▼ HANDOFF
LeadQualificationAgent (BANT Scoring, Pydantic Output)
       │
       ▼ HANDOFF
EmailWriterAgent (EmailTool, A/B Testing, HTML)
       │
       ▼ HANDOFF
OutreachEvaluatorAgent (8-point Reflection Rubric)
       │
       ▼ [HUMAN APPROVAL GATE] ← HOT leads require human sign-off
MeetingCoordinatorAgent (CalendarTool)
       │
       ▼ HANDOFF
CRMManagerAgent (CRMTool + DatabaseTool → SQLite)
```

**AI Provider:** Google Gemini 2.5 Flash (primary) | Groq LLaMA-3.1-70b (fallback)  
**Verified Mode:** LIVE_AGENT_EXECUTION ✅

---

## 📋 IIT Capstone Rubric Coverage

| Criterion | Implementation | Status |
|-----------|---------------|--------|
| Multi-Agent Swarm | 6 specialized agents with explicit handoff chain | ✅ |
| Tool Calling | 6 tools (WebResearch, Email, Calendar, CRM, DB, Company Intel) | ✅ |
| Structured Output | Pydantic models for all agent outputs | ✅ |
| Multi-Turn Memory | SQLiteSession persist/load across turns | ✅ |
| Human-in-the-Loop | Approval gate before external email dispatch | ✅ |
| Plan→Act→Evaluate | Outreach Evaluator reflection loop | ✅ |
| Failure Recovery | Bounded retry + graceful degradation | ✅ |
| Real Database | SQLite CRM with full audit trail | ✅ |
| REST API | FastAPI with /docs swagger | ✅ |
| Unit Tests | Automated `pytest tests -v` platform, loop & security suite | ✅ |

---

## 📦 Submission Contents

- `main.py` / `gradio_app.py` / `api_server.py` — Unified Gradio + FastAPI platform
- `Tab2_SalesAI_Agents/` — Multi-agent SDR system, loop engine, RAG, and SQLite CRM
- `Tab1_SalesFlow_N8N/` — 6 N8N automation workflow JSON files (72 nodes)
- `tests/` — Automated pytest unit & integration tests
- `Vinay_Bhardwaj_IIT_Jammu_Final_Report.pdf` — Project report

---

*Candidate: Vinay Bhardwaj | IIT Summer School 2026 | Contact: via email on file*
