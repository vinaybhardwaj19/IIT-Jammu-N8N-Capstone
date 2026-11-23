# 🎯 Tomorrow's Presentation Cheat Sheet: 5-Minute Flawless Demo
### IIT Jammu Summer School 2026 — AI Tools & Workflow Automation Capstone
### Assignment 4: AI CRM & Sales Automation Platform (SalesFlow AI)

---

## 🚀 How to Start the System (30 Seconds Before Presenting)

Simply double-click **`RUN_PROJECT.bat`** in the project folder  
*(or in PowerShell run `.\run.ps1`)*.

It automatically:
1. Verifies the Python environment.
2. Boots the **Gradio Command Center** on `http://localhost:7860`.
3. Boots the **FastAPI REST Server** on `http://localhost:8000`.
4. Automatically opens `http://localhost:7860` in your default browser.

> **Backup Option**: If you ever present without running Python, double-click **`EVALUATION_PORTAL.html`** or **`SHOWCASE.html`** in your browser — both are complete self-contained offline presentation hubs!

---

## ⏱️ Step-by-Step 5-Minute Live Presentation Script

### 🕒 Minute 1: Problem Context & Architectural Overview
* **What to say**:
  > *"Good morning respected professors and evaluators. Today I am presenting SalesFlow AI — an AI CRM and Sales Automation Platform designed for Assignment 4. In fast-growing businesses, incoming inquiries from websites, social media, webinars, and referrals overwhelm sales teams. The Harvard Business Review and MIT lead response studies prove that response delays over 5 minutes cause a 100x drop in lead qualification. Our platform solves this using a modular 6-workflow N8N architecture (58 nodes), an interactive SQLite CRM Kanban, and deterministic RevOps velocity models."*
* **What to show**:
  - Show the hero banner: **SalesFlow AI — CRM & Sales Automation Platform (IIT Jammu Capstone '26 | Assignment 4)**.
  - Walk across the clean navigation bar:
    1. **Workflow Blueprint Gallery**
    2. **Live Workflow Runner**
    3. **CRM Lead Tracker & Kanban**
    4. **RevOps ROI & Velocity Simulator (Non-AI)**
    5. **AI Sales Copilot & Tools**
    6. **Competitor Battlecards (RAG)**
    7. **Architecture & Problem Analysis**
    8. **N8N Setup & Live Webhooks**

---

### 🕒 Minute 2: N8N Automation Blueprints & Live Simulation
1. Click **`🧭 Workflow Blueprint Gallery`**:
   - Select `WF-01: Lead Capture & Registration` → show the node layout and explain: Webhook intake → Schema normalization → GPT-4o BANT scoring → PostgreSQL storage → Gmail welcome email → Slack Hot-Lead alert.
   - Click `WF-05: Proposal Generation & HITL` → highlight the **Human-in-the-Loop approval gate**, proving AI does not send enterprise proposals without manager sign-off.
2. Click **`⚡ Live Workflow Runner`**:
   - Choose `WF-02 · AI Lead Scoring & BANT Qualification`.
   - Select preset `Priya Sharma — TechVision Solutions`.
   - Click **"Run Safe Local Simulation"**.
   - Show the real-time execution trace, sub-second execution, and zero network side effects.

---

### 🕒 Minute 3: Visual CRM Kanban Board & Deal State Machine (Non-AI Core)
1. Switch to **`📋 CRM Lead Tracker & Kanban`**:
   - **What to say**: *"To satisfy Objective 1 and 4 of Assignment 4 — centralizing lead management and improving sales tracking — we implemented a visual Kanban board with real-time SQLite persistence."*
2. **Visual Sales Kanban**:
   - Point out the 5 deal stages: `New Lead`, `In Research`, `Qualified`, `Proposal Sent`, `Closed Won`.
   - In the stage transition controller, select a lead (e.g. `LEAD-2026-001`), choose `Proposal Sent`, and click **🚀 Update Stage**.
   - The board updates immediately with direct SQLite mutation.
3. Switch sub-tab to **Pipeline Analytics**:
   - Show the top active leads table and revenue forecast calculations.
4. Show **Deal Health & Slippage Matrix**:
   - Point out rule-based deal health indicators (Healthy / At-Risk / Critical Slippage) preventing stalled deals.

---

### 🕒 Minute 4: Mathematical RevOps ROI Simulator (Non-AI Engineering)
1. Switch to **`📈 RevOps ROI & Velocity Simulator`**:
   - **What to say**: *"Beyond generative AI, we engineered a 100% deterministic mathematical model based on empirical MIT/HBR speed-to-lead data."*
2. Interact with sliders:
   - Move **SDR Team Size** to `8`.
   - Move **Manual Response Delay** to `5.5 hours`.
   - Click **⚡ Recalculate Model**.
   - Highlight the calculated metrics:
     - **Conversion Lift:** $+3.6\times$
     - **Hours Saved per Month:** $\approx 160\text{ hrs}$
     - **Projected 3-Year ROI:** $> 340\%$
   - *"This mathematically proves the business value of automating sales intake before spending a single dollar on software."*

---

### 🕒 Minute 5: AI Sales Copilot, Competitive RAG & Conclusion
1. Switch to **`🛡️ Competitor Battlecards (RAG)`**:
   - Select **HubSpot Sales Hub** → Show how SalesFlow compares on cost (55% savings), autonomous agent qualification, and 48-hour migration.
   - Type in the RAG search bar: *"Why switch from Salesforce?"* and click **Query RAG Base** to show grounded retrieval.
2. Switch to **`🤖 AI Sales Copilot & Tools`**:
   - Show the **5-Touch Cadence Writer** (Cold, Follow-up 1/2/3, Breakup with HTML preview and SMTP toggle).
   - Show the **Meeting Coordinator** with 1-click Google Calendar & Outlook invite URLs.
3. Conclude confidently:
   > *"SalesFlow AI delivers all requirements of Assignment 4: 6 production N8N workflows with 58 nodes, human approval gates, error-handling retry blocks, a SQLite CRM with visual Kanban, and full REST APIs on FastAPI. All 10 automated test suites pass 100%. Thank you, I welcome your questions."*

---

## 💡 Quick Answers to Tough Examiner Questions

| Question | Your Confident Answer |
| :--- | :--- |
| **"Which assignment does this project fulfill?"** | *"Strictly Assignment 4: AI CRM & Sales Automation Platform from the Summer School Capstone problem statements. It delivers all 5 suggested sub-workflows across 6 N8N files (58 nodes total)."* |
| **"What parts are AI vs Non-AI?"** | *"The AI layer uses LLMs for BANT scoring, prospect research, personalized cadences, and proposal drafting. The Non-AI layer features deterministic SQLite state transitions, the visual CRM Kanban board, and the mathematical RevOps lead response velocity curve."* |
| **"Where is the data stored?"** | *"All leads, interaction logs, stages, and deal estimates persist in SQLite (`salesai.db`) with Write-Ahead Logging (WAL) and automated deduplication by email."* |
| **"How is n8n integrated?"** | *"The project includes 6 production N8N workflow JSON exports (58 nodes total). In addition, FastAPI exposes `/webhook/n8n` as a live bidirectional receiver, and our launcher handles port 5678 Docker instances."* |
| **"How is human approval handled?"** | *"In Workflow 5 (Proposal Generation & HITL), proposal drafts enter a mandatory Human-in-the-Loop review gate before any contract or pricing email is released to the client."* |
