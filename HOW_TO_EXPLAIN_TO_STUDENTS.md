# 🎓 How to Explain SalesFlow AI to Students & Evaluators in 3 Minutes
### IIT Jammu Summer School 2026 — Capstone Assignment 4 (AI CRM & Sales Automation)

---

## 🎯 1. The 30-Second Elevator Pitch (Memorize or Read This)

> *"In business, when a potential customer fills a 'Contact Us' form, traditional companies take **4 to 8 hours** to reply. Studies by MIT and Harvard Business Review show that if you take more than 5 minutes to reply, your chance of qualifying that lead drops by **100x**!*  
> *For our Capstone Project, we built **SalesFlow AI**—an autonomous sales automation platform powered by **N8N workflows**, an **AI qualification engine**, and a **local SQLite CRM**.*  
> *When an inquiry comes in, it scores the lead in **5 seconds**, assigns it to the right sales rep, drafts a personalized email, schedules a meeting, and prepares a formal proposal—all while keeping the sales manager in control with human approval."*

---

## 📖 2. The 5-Step Story of a Single Lead (Walkthrough)

Tell this exact story while showing the screen:

1. **Step 1: The Lead Arrives (WF-01)**  
   *Story*: At 2:00 AM, Priya Sharma (VP of Sales at TechVision Solutions) fills out a demo form on our website. Our N8N webhook catches it in 150 milliseconds.
2. **Step 2: AI Grades the Lead (WF-02)**  
   *Story*: Instead of waiting for a human rep to wake up, our GPT-4o node evaluates the **BANT** framework:  
   - **B**udget ($45,000/yr) → 25/25  
   - **A**uthority (VP level) → 25/25  
   - **N**eed (replaces manual spreadsheets) → 22/25  
   - **T**imeline (immediate rollout) → 18/25  
   *Result*: Total score = **85/100 (HOT LEAD)**.
3. **Step 3: Rep Assignment (WF-03)**  
   *Story*: Because the score is $\ge 70$, N8N routes it to our Senior Account Executive (Sarah Jenkins), adds the lead to our SQLite database, and pings `#hot-leads-alert` on Slack.
4. **Step 4: Automated Follow-Up (WF-04)**  
   *Story*: Within 5 seconds, an email lands in Priya's inbox with a personalized pitch and a **1-click Google Calendar / Outlook booking link**.
5. **Step 5: Proposal & Human Approval (WF-05)**  
   *Story*: When Priya wants a quote, AI drafts the commercial contract. Crucially, **it does not send automatically**—it pauses at a **Human-in-the-Loop** approval node. The sales manager reviews it, clicks "Approve", and the deal moves to **Closed Won** on our Kanban board!

---

## 🧭 3. Cheat Sheet: What Each Tab Does (1 Sentence Each)

| # | Tab in UI | Exactly What to Say to Students | What to Click / Demo |
|---|---|---|---|
| **0** | **🎓 Presentation Guide** | *"Here is our executive summary and 60-second lead journey."* | Show the lead story cards. |
| **1** | **🧭 Workflow Blueprint Gallery** | *"Here are the 6 N8N automation blueprints containing all 58 connected nodes."* | Click `WF-01`, then `WF-05` to show the Human Approval node. |
| **2** | **⚡ Live Workflow Runner** | *"Here we can simulate and test any workflow locally in 1 second with zero network risk."* | Select `WF-02`, click **Run Safe Local Simulation**, show BANT score. |
| **3** | **📋 CRM Lead Tracker & Kanban** | *"Here is our visual sales Kanban where deals move through 5 stages stored in SQLite."* | Select a lead, choose stage `Proposal Sent`, click **Update Stage** to show live movement! |
| **4** | **📈 RevOps ROI Simulator (Non-AI)** | *"This is our non-AI mathematical calculator based on Harvard Business Review speed-to-lead data."* | Slide team to `10`, click **Recalculate Model** to show $+3.5\times$ conversion lift. |
| **5** | **🤖 AI Sales Copilot & Tools** | *"Here are our AI assistants that do company research, write cold emails, and handle objections."* | Test Objection Handler: *"Your product is too expensive"*. |
| **6** | **🛡️ Competitor Battlecards (RAG)** | *"Here is our competitive intelligence engine comparing SalesFlow to HubSpot and Salesforce."* | Show cost savings (55-70%) and migration timelines. |
| **7** | **📐 Architecture & Analysis** | *"Here is our complete system architecture and capstone problem analysis."* | Scroll to the interactive architecture diagrams. |
| **8** | **⚙️ N8N Setup & Live Webhooks** | *"Here are our live service health monitors and webhook endpoints."* | Show FastAPI and N8N green status. |

---

## 💡 4. Top 5 Questions Evaluators Will Ask (And Your Answers)

### Q1: *"What parts are AI, and what parts are Non-AI?"*
* **Your Answer**:  
  *"The AI layer uses LLMs for unstructured tasks: BANT lead scoring, personalized 5-touch email generation, and competitor objection handling.  
  The Non-AI layer handles mission-critical deterministic operations: the visual Kanban board, SQLite database mutations with ACID compliance, and the mathematical lead response velocity model."*

### Q2: *"Where is the database and how is data stored?"*
* **Your Answer**:  
  *"All leads, stages, activities, email logs, and calendar appointments are stored in a local SQLite database (`salesai.db`) using Write-Ahead Logging (WAL) and automatic email-based deduplication."*

### Q3: *"How does Human Approval work?"*
* **Your Answer**:  
  *"In Workflow 5 (Proposal Generation & HITL), the system generates a formal quote but pauses before emailing the client. A human manager must inspect and approve the discount and terms, satisfying the capstone requirement for human-in-the-loop governance."*

### Q4: *"Can this run without internet access?"*
* **Your Answer**:  
  *"Yes! The platform includes a deterministic local simulation mode for all 6 N8N workflows and offline fallbacks, meaning the entire demonstration can run 100% offline."*

### Q5: *"Which assignment does this satisfy?"*
* **Your Answer**:  
  *"Strictly Assignment 4: AI CRM & Sales Automation Platform. It implements all 5 suggested sub-workflows across 6 production N8N exports with 58 connected nodes, far exceeding the 20–25 node rubric."*
