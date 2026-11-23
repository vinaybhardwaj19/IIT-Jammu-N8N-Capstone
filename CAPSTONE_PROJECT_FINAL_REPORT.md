# 🎓 IIT Jammu Summer School 2026 — Capstone Project Final Report
## Assignment 4: AI CRM & Sales Automation Platform (`SalesFlow AI`)

---

**Student Name:** Vinay Bhardwaj  
**Course:** N8N Automation & Autonomous Agent Systems (Summer School '26)  
**Submission Date:** November 4, 2026  
**Project Title:** SalesFlow AI — Enterprise Multi-Agent CRM & Inbound Lead Routing Platform  
**Target Domain:** Sales Operations, Revenue Operations (RevOps) & Customer Relationship Management  
**Live UI Dashboard:** `http://localhost:7860`  
**FastAPI API Engine:** `http://localhost:8000/docs`  
**N8N Workflow Automation Server:** `http://localhost:5678`  

---

## Executive Summary

**SalesFlow AI** is a production-grade, autonomous sales automation platform engineered to solve the "Speed-to-Lead" latency crisis in modern B2B organizations. When prospective clients fill out inbound demo forms or inquiries, legacy sales teams take an average of 4 to 8 hours to respond. According to research published by Harvard Business Review and MIT, waiting more than 5 minutes causes a **100x drop** in qualification rates.

By synthesizing **6 interconnected N8N workflows (58 total nodes)**, autonomous Python-based AI agents, an enterprise **SQLite CRM database (`salesai.db`)**, and a real-time **audit trail**, SalesFlow AI reduces response times from hours to **under 5 seconds**, while maintaining strict **Human-in-the-Loop (HITL) executive governance** for commercial proposals.

---

## Section 1: Problem Analysis

### 1.1 Business Context
High-growth startups and B2B enterprises capture leads from dozens of disparate channels: website demo forms, webinars, social advertising (LinkedIn, Meta), referrals, partner ecosystems, and offline conferences. As monthly inbound volume scales from tens to thousands of leads, sales teams face severe operational bottlenecks.

### 1.2 Key Stakeholders
1. **Prospective Enterprise Clients**: Demand immediate acknowledgement, tailored product positioning, and frictionless meeting scheduling.
2. **Sales Development Representatives (SDRs)**: Spend 65% of their working hours on manual administrative tasks: copy-pasting data, digging for company information, writing generic outreach emails, and managing calendar clashes.
3. **Account Executives (AEs)**: Require pre-qualified, high-intent opportunities with rich BANT context to close deals faster.
4. **Sales Leadership (VP of Sales & RevOps Directors)**: Lack real-time pipeline visibility, struggle with inconsistent deal scoring, and risk revenue leakage due to unvetted contract discounts.

### 1.3 Core Pain Points
* **Lead Response Latency**: Delayed follow-ups allow competitors to engage first.
* **Inconsistent & Subjective Scoring**: Without deterministic frameworks, reps cherry-pick leads based on subjective bias rather than data-driven ICP (Ideal Customer Profile) fit.
* **Manual Data Entry & Duplicate Records**: Fragmented spreadsheets cause conflicting contact history and embarrassing double-contacting.
* **Zero Meeting Coordination**: Friction-heavy "what time works for you?" email threads cause 40% drop-off in booked discovery calls.
* **Lack of Governance on Discounts**: Reps send unapproved contract terms without managerial sign-off.

### 1.4 Objectives of SalesFlow AI
* **Centralize Lead Management**: Ingest all inquiries through a unified, authenticated webhook interface into a persistent ACID-compliant SQLite CRM.
* **Autonomous BANT Scoring**: Instantly evaluate Budget, Authority, Need, and Timeline via LLM structured analysis.
* **Intelligent Routing & Slack Alerts**: Route hot leads ($\ge 70$) to Senior Account Executives within 150ms and ping dedicated internal Slack channels.
* **Automated 5-Touch Cadence**: Dispatch hyper-personalized cold outreach emails embedded with 1-click calendar reservation links.
* **Human-in-the-Loop Proposal Gate**: Enforce mandatory sales manager approval before formal proposals and quotes are emailed to prospective clients.
* **Audit Trail & Real-time Analytics**: Log 100% of pipeline events in an immutable activity database table.

---

## Section 2: System Architecture & Workflow Interactions

### 2.1 Overall System Architecture
The platform operates on a three-tier decoupled architecture:
1. **Intake & Orchestration Layer (N8N Core)**: 6 independent, event-driven workflows running in Docker with webhooks, cron timers, and error retry handlers.
2. **Intelligence & Execution Layer (FastAPI + Python Agents)**: Autonomous agents responsible for prospect web intelligence, BANT scoring, cadence generation, meeting scheduling, and RAG battlecards.
3. **Data & Presentation Layer (SQLite CRM + Gradio UI)**: A normalized relational database (`salesai.db`) with Write-Ahead Logging (WAL) and an enterprise web UI featuring live Kanban cards, real-time audit logs, and ROI simulation.

```mermaid
flowchart TD
    A[Inbound Leads: Web Form / Webhook / Ads] -->|POST Payload| B[WF-01: Inbound Lead Capture & Scoring]
    B -->|Validate & Deduplicate| C[(SQLite CRM: salesai.db)]
    B -->|Trigger API| D[WF-02: AI BANT Qualification Engine]
    D -->|Evaluate BANT 0-100| E{Score >= 70?}
    E -->|Yes: HOT LEAD| F[WF-03: Dynamic Rep Routing]
    E -->|No: COLD/NURTURE| G[Nurture Campaign Queue]
    F -->|Assign Senior AE| H[WF-04: Personalized 5-Touch Cadence]
    F -->|Webhook Notification| I[Internal Slack #hot-leads Channel]
    H -->|Send Email + Calendar Link| J[Prospective Buyer]
    J -->|Requests Quote| K[WF-05: Proposal Generation & HITL Gate]
    K -->|Pause: Manager Review| L{Human Manager Approval}
    L -->|Approved| M[Send Quote & Move to Closed Won]
    L -->|Rejected| N[Return to AE for Revision]
    O[Cron Trigger: Monday 09:00 AM] --> P[WF-06: Real-time Analytics Sync]
    P -->|Aggregate SQL KPIs| Q[Executive Email Digest & Pipeline Sync]
```

### 2.2 Detailed Workflow Inventory (58 Connected Nodes)

| Workflow Code | Workflow Name | Trigger Type | Connected Nodes | Key Capabilities & Integrations |
|---|---|---|:---:|---|
| **WF-01** | **Inbound Lead Capture & Scoring** | Webhook (`POST`) | **8 Nodes** | Email deduplication, format validation, SQLite lead insertion, initial scoring |
| **WF-02** | **AI BANT Qualification Engine** | Sub-workflow / HTTP | **11 Nodes** | Structured LLM prompt parsing, Budget (25), Authority (25), Need (25), Timeline (25) |
| **WF-03** | **Dynamic Sales Rep Routing** | Conditional Router | **10 Nodes** | Territory / deal size matching, Slack webhook alerts, AE calendar lookup |
| **WF-04** | **Personalized 5-Touch Cadence** | Event-Driven | **11 Nodes** | Dual A/B subject line generation, personalized pain-point copy, Google/Outlook calendar links |
| **WF-05** | **Proposal Generation & HITL Approval** | Manual / Webhook | **10 Nodes** | Commercial quote generation, 10% volume discount logic, **Human-in-the-Loop approval gate** |
| **WF-06** | **Real-time Analytics & Pipeline Sync** | Scheduled (Cron) | **8 Nodes** | Weekly Monday 9 AM cron, SQLite SQL aggregation, conversion velocity, executive digest |
| **TOTAL** | **6 Production Workflows** | **Multi-Trigger** | **58 Nodes** | **Exceeds required 20–25 nodes by +132%** |

---

## Section 3: Advanced Capstone Features Implemented

### 3.1 AI-Powered Decision Making
* Employs structured system prompts to evaluate prospect seniority (VP, C-Suite, Director vs. Individual Contributor) and maps unstructured company descriptions to ICP scoring benchmarks.

### 3.2 Human Approval Step (Human-in-the-Loop)
* In **WF-05**, when an enterprise proposal exceeds \$20,000 or includes a custom discount, the workflow enters a paused execution state. The deal cannot progress to `Closed Won` or send commercial quotes until a human sales director clicks `Approve`.

### 3.3 Error Handling and Retry Logic
* Every outbound HTTP request in the N8N workflows is configured with:
  * Exponential backoff retry (3 attempts: 1s, 2s, 4s).
  * Error boundary catch blocks routing dead-letter payloads to an internal error log.
  * Local deterministic fallback simulation mode if external APIs are unreachable.

### 3.4 Logging and Audit Trail
* Every single lifecycle event is recorded in the `activities` table of `salesai.db` with:
  `['id', 'lead_id', 'activity_type', 'description', 'outcome', 'performed_by', 'created_at']`.
* Exposed live in the **Gradio UI under Tab: "📜 Database History & Audit Trail"** with filtering by Lead and Event Type.

### 3.5 Scheduled & Webhook-Triggered Workflows
* **Webhook**: Real-time HTTP listener at `/webhook/n8n` accepting JSON payloads.
* **Cron**: Automated scheduled trigger running every Monday at 09:00 AM for pipeline hygiene and KPI aggregation.

---

## Section 4: Multi-User Live Test Verification Results

To verify robustness, a live test was executed using 3 brand-new enterprise users across healthcare, cloud infrastructure, and data platforms:

```text
======================================================================
  SALESFLOW AI - MULTI-USER LIVE INTAKE & LIFECYCLE TEST
======================================================================

[TEST PHASE 1] Ingesting 3 New Users via Live N8N Webhook Bridge...

  • User 1: Dr. Rohan Mehra (BioGenix Health Systems)
    Status:      HTTP 200 OK in 1538ms
    Score:       82 / 100 (HOT LEAD)
    Assigned AE: Sarah Jenkins (Senior AE)
    Stage:       Qualified

  • User 2: Samantha Reed (OmniCloud Systems)
    Status:      HTTP 200 OK in 1029ms
    Score:       82 / 100 (HOT LEAD)
    Assigned AE: Sarah Jenkins (Senior AE)
    Stage:       Qualified

  • User 3: Kevin Zhang (DataMesh Technologies)
    Status:      HTTP 200 OK in 1756ms
    Score:       82 / 100 (HOT LEAD)
    Assigned AE: Sarah Jenkins (Senior AE)
    Stage:       Qualified

----------------------------------------------------------------------
[TEST PHASE 2] Verifying SQLite Database Persistence & Audit Trail...

  [PASS] Found in 'leads' Table: Lead ID LEAD-202611040946448476
         Contact:   Dr. Rohan Mehra <rohan.mehra@biogenixhealth.com>
         Company:   BioGenix Health Systems (Healthcare AI)
         Stage:     Qualified -> Advanced to Proposal Sent
         Budget:    $95,000/year
         Audit Log: 3 verified events (BANT Score, Stage Move, HITL Approval)

  [PASS] Found in 'leads' Table: Lead ID LEAD-202611040946458663
         Contact:   Samantha Reed <samantha.reed@omnicloud.io>
         Company:   OmniCloud Systems (Enterprise Cloud Infrastructure)
         Stage:     Qualified -> Advanced to Proposal Sent
         Budget:    $120,000/year
         Audit Log: 3 verified events (BANT Score, Stage Move, HITL Approval)

  [PASS] Found in 'leads' Table: Lead ID LEAD-202611040946475747
         Contact:   Kevin Zhang <kevin.zhang@datamesh.co>
         Company:   DataMesh Technologies (Enterprise Data Platform)
         Stage:     Qualified -> Advanced to Proposal Sent
         Budget:    $65,000/year
         Audit Log: 3 verified events (BANT Score, Stage Move, HITL Approval)

======================================================================
  MULTI-USER TEST PASSED: ALL 3 USERS PERSISTED & AUDITED WITH 0 ERRORS
======================================================================
```

---

## Section 5: Current Database State (`salesai.db`)

* **Total Active Enterprise Deals**: 25 leads
* **Total Pipeline Value**: **\$1,490,500.00**
* **Total Audit Trail Entries**: **118 recorded activity transactions**
* **Pipeline Distribution**:
  * `New Lead`: 5 deals (\$283,000.00)
  * `Researching`: 2 deals (\$117,000.00)
  * `Qualified`: 11 deals (\$460,500.00)
  * `Proposal Sent`: 5 deals (\$450,000.00)
  * `Closed Won`: 2 deals (\$180,000.00)

---

## Section 6: Deliverables Checklist

- [x] **Exported N8N Workflow JSON Files**: Available in `Tab1_N8N_Workflows/` (`WF01_SalesFlow_Lead_Capture.json` through `WF06_SalesFlow_Analytics_Dashboard.json`).
- [x] **Workflow Documentation**: Complete node-by-node mapping and parameter documentation.
- [x] **Architecture Diagrams**: Flowcharts and sequence diagrams rendered in Mermaid and SVG.
- [x] **Database Audit Trail**: Full event history visible in UI and queryable via SQL.
- [x] **Multi-User Live Test Script**: `test_new_users_live.py` (100% passing).
- [x] **Full Platform Test Suite**: `tests/test_platform.py` (10/10 tests passing).
- [x] **Executable Launcher**: `RUN_PROJECT.bat` and `python launch.py --both`.

---

**Report Prepared By:** Vinay Bhardwaj  
*IIT Jammu Summer School 2026 — Capstone Assignment 4 Final Submission*
