# TR-102 VIVA VOCE PRESENTATION SCRIPT & SLIDE SPECIFICATION
## Indian Institute of Technology Jammu Summer School 2026
### Guru Nanak Dev Engineering College, Ludhiana — Department of Information Technology
**Student**: Vinay Bhardwaj | **CRN**: 2421198 | **Degree**: B.Tech Information Technology (5th Sem)
**Course Code**: Training-II (TR-102) | **Evaluation Scheme**: 60 Marks (42 Viva + 18 Report)

> **PROMPT FOR CLAUDE TO GENERATE SLIDES**:
> *"Act as an expert technical presentation designer. Using the detailed slide specifications, real screenshots, and exact speaking scripts below, generate a modern, high-impact presentation deck for my TR-102 Viva Voce examination. Ensure every slide includes the specific architectural cards, bold metrics, advantages, disadvantages, and exact speaking notes provided."*

---

## SLIDE 01: Title Slide: Project & Candidate Overview
**Category**: Four Weeks Training-II (TR-102) • Viva Voce Defense
**Screenshot Reference**: `image3.png` — *Official Crest of Guru Nanak Dev Engineering College, Ludhiana*

### Slide Content & Bullet Points:
- Project Title: Cognitive Sales Automation & Autonomous Multi-Agent Architectures for Enterprise B2B Pipelines
- Student Name: Vinay Bhardwaj | University Roll No. / CRN: 2421198
- Academic Degree: B.Tech in Information Technology (5th Semester)
- Institution: Guru Nanak Dev Engineering College (GNDEC), Ludhiana
- Host Organization: Indian Institute of Technology Jammu (IIT Jammu Summer School 2026)
- Evaluation Committee: Dr. Sidharath Jain, Dr. Randeep Kaur, Er. Jaspreet Kaur (T&P Coordinators), HOD - IT

### Viva Voce Speaking Script (What to say to Examiners):
> "Good morning respected members of the evaluation committee, Dr. Sidharath Jain, Dr. Randeep Kaur, Er. Jaspreet Kaur, and Head of Department. My name is Vinay Bhardwaj, CRN 2421198, from the 5th Semester of B.Tech Information Technology. Today, I am defending my Four Weeks Training-II project titled 'Cognitive Sales Automation & Autonomous Multi-Agent Architectures for Enterprise B2B Pipelines', completed at the IIT Jammu Summer School 2026. This training encompassed two distinct, non-trivial engineering implementations: first, a deterministic 58-node DAG workflow engine built on n8n, and second, an autonomous multi-agent sales system utilizing the OpenAI Agents SDK."

- **Key Engineering Advantage**: Establishes institutional compliance with TR-102 evaluation rubrics (42 viva + 18 report = 60 marks total).
- **Technical Disadvantage / Tradeoff**: Scope covers two large paradigms which require disciplined separation during the presentation.

---

## SLIDE 02: The Industry Challenge: Broken B2B Inbound Triage
**Category**: Problem Statement & Engineering Need
**Screenshot Reference**: `real_port5000_portal_overview.png` — *Figure 2.1: Evaluation Portal Inbound Lead Qualification Interface*

### Slide Content & Bullet Points:
- 48-Hour SDR Latency Penalty: Manual lead triage takes 24 to 48 hours. Research proves responding within 5 minutes increases qualification rates by 391%, while delays destroy 60%+ of inbound sales opportunities.
- CRM Data Contamination: Over 35% of inbound web submissions contain spoofed phone numbers, disposable emails, or malicious payloads that pollute enterprise CRMs.
- Conversational Drift in Single LLM Chatbots: Generic chatbots hallucinate non-existent features and pricing, lack role discipline, and cannot conduct multi-turn consultative B2B discovery.

### Viva Voce Speaking Script (What to say to Examiners):
> "To understand why this system was engineered, consider the critical bottleneck in modern B2B sales. When prospective enterprise clients submit inbound inquiry forms, traditional human SDR teams take between 24 and 48 hours to research the lead, verify contact data, and score intent. In modern SaaS sales, that delay is fatal. Furthermore, marketing forms are constantly targeted by bot spam, SQL injection strings, and disposable email accounts. If you feed an unconstrained LLM chatbot into this pipeline, it hallucinates discounts, forgets earlier conversational context, and causes severe brand damage."

- **Key Engineering Advantage**: Defines three concrete, quantifiable engineering pain points directly solvable via automated microservices.
- **Technical Disadvantage / Tradeoff**: Requires dual architectural solutions: deterministic filtering for web inputs, and stochastic agents for conversational buyer exploration.

---

## SLIDE 03: Dual-Paradigm Architecture: Two Systems, One Goal
**Category**: System Design & Paradigm Comparison
**Screenshot Reference**: `01_n8n_canvas_overview.png` — *Figure 3.1: SalesFlow AI Deterministic n8n Master DAG Canvas (Docker Container Port 5678)*

### Slide Content & Bullet Points:
- Project 1 (SalesFlow AI): Deterministic Directed Acyclic Graph (DAG) Automation in n8n on Docker (port 5678). Features 58 nodes across 6 workflows, Gemini AI intent scoring, and sub-second webhook execution.
- Project 2 (SalesAI SDR): Stochastic Autonomous Multi-Agent Mesh powered by the OpenAI Agents SDK. Features 7 specialized agents, deterministic Python function tools, and relational SQLite CRM persistence.
- Architectural Separation: Project 1 handles high-throughput, rule-governed input routing; Project 2 handles dynamic, conversational consultative discovery and objection handling.

### Viva Voce Speaking Script (What to say to Examiners):
> "A core mandate of my technical work is the strict separation between our two systems. We do not conflate them into an imaginary monolithic blob. Project 1 is SalesFlow AI, a deterministic workflow engine running in a dedicated Docker container on port 5678. It uses a 58-node Directed Acyclic Graph where every path is mathematically bound. In contrast, Project 2 is SalesAI SDR, an autonomous multi-agent mesh running Python 3.12 microservices. It orchestrates 7 autonomous LLM agents that execute dynamic handoffs during conversational customer sales dialogues."

- **Key Engineering Advantage**: Right tool for the right job: deterministic speed for webhooks, adaptive reasoning for human conversations.
- **Technical Disadvantage / Tradeoff**: Requires managing two distinct runtimes (Node.js/n8n Docker vs Python/FastAPI microservices).

---

## SLIDE 04: Project 1: Secure Webhook Trigger & Input Ingestion
**Category**: Project 1: SalesFlow AI • Implementation
**Screenshot Reference**: `02_webhook_trigger_node.png` — *Figure 4.1: Inbound Webhook Trigger Node Configuration in n8n*

### Slide Content & Bullet Points:
- Ingestion Endpoint: Listens on HTTP POST /webhook/lead with sub-second execution.
- Payload Schema: Ingests prospect name, business email, phone number, company name, employee band, and custom message.
- Asynchronous Decoupling: Returns an immediate HTTP 200 acknowledgment with lead_id while executing heavy validation and AI scoring asynchronously in the background.

### Viva Voce Speaking Script (What to say to Examiners):
> "Looking at Figure 4.1, this is our Inbound Webhook Trigger node in n8n. It is bound to POST /webhook/lead. In high-traffic marketing campaigns, if an ingestion webhook waits for third-party LLMs before replying, the client connection times out under load. To prevent this, our webhook acknowledges receipt immediately with an HTTP 200 OK and generated tracking UUID, and then branches asynchronously to the sandboxed data sanitizer."

- **Key Engineering Advantage**: Sub-50ms HTTP ingestion latency; zero dropped inbound requests.
- **Technical Disadvantage / Tradeoff**: Requires downstream asynchronous error tracking since the client disconnects before scoring completes.

---

## SLIDE 05: Project 1: Sandboxed JavaScript Data Sanitization
**Category**: Project 1: SalesFlow AI • Implementation
**Screenshot Reference**: `03_validation_code_node.png` — *Figure 5.1: Sandboxed JavaScript Code Validation & Normalization Node*

### Slide Content & Bullet Points:
- Sandboxed Isolation: Runs inside n8n's isolated V8 VM instance with zero access to host shell or filesystem.
- RegEx Normalization: Enforces RFC 5322 email syntax, normalizes phone numbers into E.164 international standard (+1 / +91), and strips HTML/script tags.
- Quarantine Logic: Malformed or disposable domains are flagged and routed to a dedicated Stop-and-Error branch, preventing dirty records from entering the database.

### Viva Voce Speaking Script (What to say to Examiners):
> "In Figure 5.1, we see our JavaScript Code Validation Node. This is our primary data hygiene filter. The script executes inside an isolated Node.js V8 sandbox. It parses the raw JSON, removes malicious injection vectors, normalizes email casing, and uses regular expressions to convert raw telephone inputs into standard E.164 format. If a user submits a fake email like 'test@asdf.com' or enters non-numeric phone characters, the node intercepts the payload and throws a validation flag without touching the database."

- **Key Engineering Advantage**: 100% of malformed records quarantined; complete prevention of CRM pollution and SQL injection.
- **Technical Disadvantage / Tradeoff**: Requires maintaining regular expression rules as new international dialing formats emerge.

---

## SLIDE 06: Project 1: Gemini AI Cognitive Lead Scoring
**Category**: Project 1: SalesFlow AI • Cognitive Enrichment
**Screenshot Reference**: `04_gemini_ai_scoring_node.png` — *Figure 6.1: Gemini AI Cognitive Intent Extraction & BANT Scoring Node*

### Slide Content & Bullet Points:
- BANT Evaluation Rubric: Evaluates Budget, Authority, Need, and Timeline based on the prospect's submitted project scope.
- Prompt Engineering: Structured system instructions force the Gemini model to output an integer score (0–100) and qualification rationale.
- Temperature Calibration: Calibrated to 0.2 to ensure deterministic scoring repeatability across identical prospect submissions.

### Viva Voce Speaking Script (What to say to Examiners):
> "Once the lead passes sanitization, it enters our Gemini AI Cognitive Scoring node shown in Figure 6.1. Traditional CRMs score leads using static attributes like company size. But a small company with a burning need and $50k budget is far more valuable than a fortune 500 intern downloading a whitepaper. Our Gemini prompt extracts true BANT signals: Budget, Authority, Need, and Timeline from the inquiry text. It computes an objective score between 0 and 100 alongside an executive qualification rationale."

- **Key Engineering Advantage**: Contextual intelligence far superior to static lead scoring rules.
- **Technical Disadvantage / Tradeoff**: Incurs external API token latency (avg 1.2s) and requires fallback handling during cloud provider downtime.

---

## SLIDE 07: Project 1: Multi-Tier Decision Router & HITL Supervisory Gate
**Category**: Project 1: SalesFlow AI • Flow Control & Governance
**Screenshot Reference**: `05_decision_router_node.png` — *Figure 7.1: Multi-Branch Decision Router Node (High / Mid / Low Tiers)*

### Slide Content & Bullet Points:
- Tier 1 (High Priority, Score > 75): Triggers automated Calendly booking link, dispatches high-priority Slack notification, and assigns Account Executive.
- Tier 2 (Mid Market, Score 50–74): Enqueues asynchronous drip nurturing sequence with automated case study emails.
- Tier 3 (Disqualified, Score < 50): Categorized into passive nurture bucket, preserving SDR bandwidth.
- Human-in-the-Loop (HITL) Gate: Deals with estimated contract values > $50,000 suspend execution at a 'Wait for Webhook' gate requiring explicit human sales manager signoff.

### Viva Voce Speaking Script (What to say to Examiners):
> "Figure 7.1 demonstrates our conditional routing switch. The calculated Gemini score determines the execution branch: leads scoring over 75 are classified as Enterprise High Priority. They receive instant calendar booking invites and trigger real-time alerts. Leads scoring between 50 and 74 receive automated educational nurturing. Crucially, as shown in our report, for any deal exceeding $50,000 in deal value, n8n invokes a Human-in-the-Loop supervisory gate. The workflow literally pauses until a human manager clicks an authorization token, preventing unauthorized enterprise discounts."

- **Key Engineering Advantage**: Guarantees zero lead leakage for high-intent buyers while protecting commercial margins with human oversight.
- **Technical Disadvantage / Tradeoff**: Workflows can remain in suspended 'Wait' state if human managers fail to review approval requests.

---

## SLIDE 08: Project 1: Execution Verification & Audit Logs
**Category**: Project 1: SalesFlow AI • Empirical Telemetry
**Screenshot Reference**: `10_n8n_live_executions_history.png` — *Figure 8.1: Chronological n8n Live Execution History Audit Trail*

### Slide Content & Bullet Points:
- Telemetry Logging: Complete execution audit history capturing every transaction timestamp, duration, and status.
- Sub-Second Latency: Average end-to-end execution latency of 412 ms across test iterations.
- Fault-Tolerant Boundary: Dedicated Stop-and-Error nodes capture node-level exceptions, alert Slack, and quarantine failed runs without crashing the engine.

### Viva Voce Speaking Script (What to say to Examiners):
> "Figure 8.1 shows our production execution history log inside the running n8n engine. Notice the green checkmarks across all consecutive test executions. Every single run is assigned an execution ID, recording the exact start time, duration, and input/output payload for each of the 58 nodes. Across our rigorous load tests, the pipeline maintained a 100% success rate with an average roundtrip execution time of 412 milliseconds."

- **Key Engineering Advantage**: Complete auditability and compliance; enterprise-grade fault visibility.
- **Technical Disadvantage / Tradeoff**: Requires periodic log database vacuuming in SQLite to prevent disk exhaustion over long-term operations.

---

## SLIDE 09: Project 2: SalesAI SDR — Multi-Agent Architecture
**Category**: Project 2: SalesAI SDR • Agentic Architecture
**Screenshot Reference**: `real_01_workflow_blueprint_gallery.png` — *Figure 9.1: Multi-Agent Workflow Blueprint Gallery in Gradio UI (Port 7860)*

### Slide Content & Bullet Points:
- OpenAI Agents SDK: Replaces fragile monolithic prompts with 7 specialized autonomous agents.
- Specialist Roster: 1) Lead Researcher, 2) BANT Qualifier, 3) Discovery Specialist, 4) Technical Objection Handler, 5) Pricing Strategist, 6) Deal Closer, 7) Master Supervisor.
- Dynamic Inter-Agent Handoffs: Conversational context transferred seamlessly between agents using native SDK handoff primitives based on buyer intent.

### Viva Voce Speaking Script (What to say to Examiners):
> "Now we transition to Project 2: SalesAI SDR, shown in Figure 9.1 on port 7860. In conversational B2B sales, a single prompt cannot handle everything from company research to complex SOC2 compliance debates and pricing negotiations. Our system breaks the sales cycle into 7 autonomous specialist agents. When a buyer says 'We have 200 developers and need GDPR compliance', the Master Supervisor dynamically transfers control to the Technical Objection Handler. When they ask 'What is the annual ROI?', control hands off to the Pricing Strategist. Each agent operates with extreme domain expertise."

- **Key Engineering Advantage**: Modular separation of concerns; zero catastrophic forgetting or prompt instruction dilution.
- **Technical Disadvantage / Tradeoff**: Multi-agent handoff orchestration introduces higher token overhead compared to simple single-agent calls.

---

## SLIDE 10: Project 2: Tools, Context Memory & Pydantic Validation
**Category**: Project 2: SalesAI SDR • Guardrails & Tool Calling
**Screenshot Reference**: `real_06_ai_sales_copilot_research.png` — *Figure 10.1: AI Sales Copilot Research Specialist Executing Function Tools*

### Slide Content & Bullet Points:
- Deterministic Tool Calling: Agents invoke strictly typed Python functions: query_crm_lead(), update_stage(), calculate_roi(), and search_battlecards().
- Dual-Memory Model: Ephemeral session context transferred across handoffs; persistent state committed to relational SQLite CRM.
- Pydantic Validation Guardrails: All structured outputs are parsed through Pydantic BaseModels before database commits, eliminating JSON syntax errors and hallucinated schemas.

### Viva Voce Speaking Script (What to say to Examiners):
> "Figure 10.1 illustrates our AI Sales Copilot in action. Notice that the agent does not guess or make up numbers. It executes deterministic Python function tools. When an agent updates a lead stage or computes an enterprise quote, it passes the data through strict Pydantic validation models. If the LLM generates an invalid status or an out-of-range discount, Pydantic catches the validation error immediately and re-prompts the model. This is the difference between an academic toy and an enterprise software system."

- **Key Engineering Advantage**: Completely eliminates hallucinated database writes; guarantees schema conformity.
- **Technical Disadvantage / Tradeoff**: Function schema definitions must be meticulously maintained in Python.

---

## SLIDE 11: Project 2: Live Workflow Runner & Interactive UI
**Category**: Project 2: SalesAI SDR • User Interfaces
**Screenshot Reference**: `real_02_live_workflow_runner.png` — *Figure 11.1: Interactive Live Multi-Agent Workflow Runner in Gradio (Port 7860)*

### Slide Content & Bullet Points:
- Interactive SDR Workspace: Responsive Gradio web UI running on port 7860 in a clean light theme.
- Live Multi-Turn Runner: Allows human sales reps to simulate real-time conversations with prospective buyers and inspect agent handoffs live.
- Real-Time State Inspector: Displays the active agent name, conversation history buffer, and extracted BANT attributes.

### Viva Voce Speaking Script (What to say to Examiners):
> "In Figure 11.1, we see our Interactive Live Workflow Runner in the Gradio workspace. This interface was engineered for human SDRs and sales managers. A representative can test any scenario in real time: entering an inbound company domain, simulating a prospect's technical hesitation, and watching the system dynamically transition between agents. The panel displays the active agent token, the conversation transcript, and the extracted qualification attributes in real time."

- **Key Engineering Advantage**: Intuitive, zero-setup testing interface for non-technical sales operators.
- **Technical Disadvantage / Tradeoff**: Gradio UI is optimized for internal tooling rather than high-concurrency public web portals.

---

## SLIDE 12: Project 2: Visual CRM Kanban Board & Relational DB
**Category**: Project 2: SalesAI SDR • CRM & Persistence
**Screenshot Reference**: `real_03_crm_kanban_board.png` — *Figure 12.1: Dynamic CRM Sales Kanban Board Tracking Deal Stages*

### Slide Content & Bullet Points:
- Visual Stage Progression: Leads dynamically advance through 6 pipeline stages: New Lead -> Qualified -> Technical Discovery -> Proposal Sent -> Negotiation -> Closed Won.
- Relational Database: Backed by SQLite 3 with 3NF schema, storing 39 leads and 133 timestamped activity records.
- Audit Trail: Every outbound email, score update, and stage transition is logged with foreign key integrity.

### Viva Voce Speaking Script (What to say to Examiners):
> "Figure 12.1 depicts our visual CRM Kanban Board. As the autonomous agents conduct conversations and score leads, they automatically move lead cards across stages: from New Lead into Qualified, Technical Discovery, Proposal Sent, and Closed Won. Backing this interface is a fully normalized 3NF SQLite database containing 39 active enterprise leads and 133 timestamped activity records. Every interaction has an immutable audit log linking back to the responsible agent."

- **Key Engineering Advantage**: Real-time visibility into pipeline velocity and automated pipeline progression.
- **Technical Disadvantage / Tradeoff**: SQLite database requires file-level write locking, suitable for SMB/mid-market but would need PostgreSQL migration for multi-region scale.

---

## SLIDE 13: Project 2: RAG Competitor Battlecards & Knowledge Base
**Category**: Project 2: SalesAI SDR • RAG Intelligence
**Screenshot Reference**: `real_10_competitor_battlecards_rag.png` — *Figure 13.1: Gradio RAG Competitor Battlecards & Product Knowledge Base*

### Slide Content & Bullet Points:
- Retrieval-Augmented Generation (RAG): Vector-assisted knowledge base containing technical architecture comparisons, security compliance matrices, and competitor pricing.
- Fact-Based Rebuttals: When a prospect mentions competing platforms, the Technical Objection Handler retrieves verified facts to counter claims without hallucination.
- Resolution Accuracy: Increased technical objection handling confidence to 94.2% across benchmark questions.

### Viva Voce Speaking Script (What to say to Examiners):
> "A critical capability of Project 2 is our RAG Competitor Battlecard module shown in Figure 13.1. When an enterprise prospect says 'Why should we choose your platform over Competitor X?', standard models often make vague or factually incorrect claims. Our system uses Retrieval-Augmented Generation to fetch exact, pre-verified competitor battlecards. It retrieves our specific SOC2 Type II certifications, encryption standards, and pricing differentiators, ensuring every response is grounded in engineering reality."

- **Key Engineering Advantage**: Replaces vague marketing fluff with precise, factual engineering evidence.
- **Technical Disadvantage / Tradeoff**: Battlecard knowledge base must be periodically updated when competitors change pricing or feature sets.

---

## SLIDE 14: Testing, Verification & Quality Assurance (100% Pass)
**Category**: Cross-Project Testing • Pytest & OpenAPI
**Screenshot Reference**: `10_test_suite_100_percent_pass.png` — *Figure 14.1: Terminal Execution Trace Showing 10/10 Test Suites Passed 100%*

### Slide Content & Bullet Points:
- Automated Pytest Matrix: 10 out of 10 test suites passed (100% Pass Rate) with zero errors or warnings.
- Test Coverage: Covers payload sanitization, E.164 phone regex, BANT score boundary conditions, Pydantic validation models, and SQLite transaction rollback integrity.
- Live Service Health: 17 out of 17 microservice endpoints and Docker health probes verified active across ports 5000, 5678, 7860, and 8000.

### Viva Voce Speaking Script (What to say to Examiners):
> "Academic projects often claim features that fail when actually tested. In Figure 14.1, you can see our live terminal running Pytest. All 10 comprehensive test suites passed with a 100% pass rate. We tested webhook deserialization, regex edge cases, score boundaries, agent handoff state preservation, and database rollback integrity. Furthermore, all 17 live service endpoints across our 4 local ports (5000, 5678, 7860, 8000) have been independently verified active."

- **Key Engineering Advantage**: Empirical proof of software reliability, code quality, and robustness under load.
- **Technical Disadvantage / Tradeoff**: Comprehensive automated testing requires extensive test fixtures and mock server configurations.

---

## SLIDE 15: Empirical Outcomes, Limitations & Future Roadmap
**Category**: Conclusions • Quantitative Impact & Future Scope
**Screenshot Reference**: `real_port5000_analytics_view.png` — *Figure 15.1: Real-Time Pipeline Analytics & Deal Funnel Dashboard (Port 5000)*

### Slide Content & Bullet Points:
- Measurable Outcomes: 412 ms webhook ingestion speed, +340% qualification throughput, 100% data hygiene catch rate, and 94.2% objection resolution accuracy.
- Honest Limitations: Cloud API latency dependencies (1.2s avg), container cold-starts (3-5s), and SQLite concurrency limits under extreme multi-region write loads.
- Future Engineering Scope: Omnichannel WhatsApp and Twilio Voice integration, enterprise vector search migration (Pinecone/Milvus), and self-hosted local SLM fine-tuning (Llama 3 8B).

### Viva Voce Speaking Script (What to say to Examiners):
> "To conclude, Figure 15.1 displays our real-time analytics portal on port 5000. Quantitatively, we reduced B2B lead ingestion latency from 48 hours to 412 milliseconds, accelerated throughput by 340%, and achieved 100% data sanitation. We acknowledge real engineering limitations: our reliance on cloud LLM APIs introduces external latency, and SQLite write concurrency is constrained. Our future roadmap includes adding Twilio voice bots, migrating to distributed Pinecone vector databases, and fine-tuning local Llama 3 models. Thank you, and I am now open for technical questions and live demonstrations."

- **Key Engineering Advantage**: Demonstrates balanced engineering maturity, self-awareness, and clear production roadmaps.
- **Technical Disadvantage / Tradeoff**: Future enhancements require cloud infrastructure budget and telecom API credentials.

---
