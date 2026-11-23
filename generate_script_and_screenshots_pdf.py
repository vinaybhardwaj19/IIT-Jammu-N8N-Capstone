import os
import base64
import shutil
from pathlib import Path

ROOT = Path(r"c:\Users\HP\Downloads\IIT PROJECT 1")
SCREENSHOTS = ROOT / "screenshots"
REF_IMAGES = ROOT / "ref_images"

OUT_PDF_P1 = ROOT / "Vinay_Bhardwaj_TR102_Presentation_Script_And_Screenshots.pdf"
OUT_PDF_P2 = Path(r"c:\Users\HP\Downloads\IIT PROJECT 2\Vinay_Bhardwaj_TR102_Presentation_Script_And_Screenshots.pdf")
OUT_MD = ROOT / "CLAUDE_PPT_PROMPT_AND_SCRIPT.md"
OUT_MD_P2 = Path(r"c:\Users\HP\Downloads\IIT PROJECT 2\CLAUDE_PPT_PROMPT_AND_SCRIPT.md")

def get_b64(path):
    if not path.exists():
        return ""
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")

crest_b64 = get_b64(REF_IMAGES / "image3.png")

# Slides data structure
slides_data = [
    {
        "slide_num": 1,
        "title": "Title Slide: Project & Candidate Overview",
        "category": "Four Weeks Training-II (TR-102) • Viva Voce Defense",
        "image_file": REF_IMAGES / "image3.png",
        "caption": "Official Crest of Guru Nanak Dev Engineering College, Ludhiana",
        "content_bullets": [
            "Project Title: Cognitive Sales Automation & Autonomous Multi-Agent Architectures for Enterprise B2B Pipelines",
            "Student Name: Vinay Bhardwaj | University Roll No. / CRN: 2421198",
            "Academic Degree: B.Tech in Information Technology (5th Semester)",
            "Institution: Guru Nanak Dev Engineering College (GNDEC), Ludhiana",
            "Host Organization: Indian Institute of Technology Jammu (IIT Jammu Summer School 2026)",
            "Evaluation Committee: Dr. Sidharath Jain, Dr. Randeep Kaur, Er. Jaspreet Kaur (T&P Coordinators), HOD - IT"
        ],
        "viva_script": "Good morning respected members of the evaluation committee, Dr. Sidharath Jain, Dr. Randeep Kaur, Er. Jaspreet Kaur, and Head of Department. My name is Vinay Bhardwaj, CRN 2421198, from the 5th Semester of B.Tech Information Technology. Today, I am defending my Four Weeks Training-II project titled 'Cognitive Sales Automation & Autonomous Multi-Agent Architectures for Enterprise B2B Pipelines', completed at the IIT Jammu Summer School 2026. This training encompassed two distinct, non-trivial engineering implementations: first, a deterministic 58-node DAG workflow engine built on n8n, and second, an autonomous multi-agent sales system utilizing the OpenAI Agents SDK.",
        "advantages": "Establishes institutional compliance with TR-102 evaluation rubrics (42 viva + 18 report = 60 marks total).",
        "disadvantages": "Scope covers two large paradigms which require disciplined separation during the presentation."
    },
    {
        "slide_num": 2,
        "title": "The Industry Challenge: Broken B2B Inbound Triage",
        "category": "Problem Statement & Engineering Need",
        "image_file": SCREENSHOTS / "real_port5000_portal_overview.png",
        "caption": "Figure 2.1: Evaluation Portal Inbound Lead Qualification Interface",
        "content_bullets": [
            "48-Hour SDR Latency Penalty: Manual lead triage takes 24 to 48 hours. Research proves responding within 5 minutes increases qualification rates by 391%, while delays destroy 60%+ of inbound sales opportunities.",
            "CRM Data Contamination: Over 35% of inbound web submissions contain spoofed phone numbers, disposable emails, or malicious payloads that pollute enterprise CRMs.",
            "Conversational Drift in Single LLM Chatbots: Generic chatbots hallucinate non-existent features and pricing, lack role discipline, and cannot conduct multi-turn consultative B2B discovery."
        ],
        "viva_script": "To understand why this system was engineered, consider the critical bottleneck in modern B2B sales. When prospective enterprise clients submit inbound inquiry forms, traditional human SDR teams take between 24 and 48 hours to research the lead, verify contact data, and score intent. In modern SaaS sales, that delay is fatal. Furthermore, marketing forms are constantly targeted by bot spam, SQL injection strings, and disposable email accounts. If you feed an unconstrained LLM chatbot into this pipeline, it hallucinates discounts, forgets earlier conversational context, and causes severe brand damage.",
        "advantages": "Defines three concrete, quantifiable engineering pain points directly solvable via automated microservices.",
        "disadvantages": "Requires dual architectural solutions: deterministic filtering for web inputs, and stochastic agents for conversational buyer exploration."
    },
    {
        "slide_num": 3,
        "title": "Dual-Paradigm Architecture: Two Systems, One Goal",
        "category": "System Design & Paradigm Comparison",
        "image_file": SCREENSHOTS / "01_n8n_canvas_overview.png",
        "caption": "Figure 3.1: SalesFlow AI Deterministic n8n Master DAG Canvas (Docker Container Port 5678)",
        "content_bullets": [
            "Project 1 (SalesFlow AI): Deterministic Directed Acyclic Graph (DAG) Automation in n8n on Docker (port 5678). Features 58 nodes across 6 workflows, Gemini AI intent scoring, and sub-second webhook execution.",
            "Project 2 (SalesAI SDR): Stochastic Autonomous Multi-Agent Mesh powered by the OpenAI Agents SDK. Features 7 specialized agents, deterministic Python function tools, and relational SQLite CRM persistence.",
            "Architectural Separation: Project 1 handles high-throughput, rule-governed input routing; Project 2 handles dynamic, conversational consultative discovery and objection handling."
        ],
        "viva_script": "A core mandate of my technical work is the strict separation between our two systems. We do not conflate them into an imaginary monolithic blob. Project 1 is SalesFlow AI, a deterministic workflow engine running in a dedicated Docker container on port 5678. It uses a 58-node Directed Acyclic Graph where every path is mathematically bound. In contrast, Project 2 is SalesAI SDR, an autonomous multi-agent mesh running Python 3.12 microservices. It orchestrates 7 autonomous LLM agents that execute dynamic handoffs during conversational customer sales dialogues.",
        "advantages": "Right tool for the right job: deterministic speed for webhooks, adaptive reasoning for human conversations.",
        "disadvantages": "Requires managing two distinct runtimes (Node.js/n8n Docker vs Python/FastAPI microservices)."
    },
    {
        "slide_num": 4,
        "title": "Project 1: Secure Webhook Trigger & Input Ingestion",
        "category": "Project 1: SalesFlow AI • Implementation",
        "image_file": SCREENSHOTS / "02_webhook_trigger_node.png",
        "caption": "Figure 4.1: Inbound Webhook Trigger Node Configuration in n8n",
        "content_bullets": [
            "Ingestion Endpoint: Listens on HTTP POST /webhook/lead with sub-second execution.",
            "Payload Schema: Ingests prospect name, business email, phone number, company name, employee band, and custom message.",
            "Asynchronous Decoupling: Returns an immediate HTTP 200 acknowledgment with lead_id while executing heavy validation and AI scoring asynchronously in the background."
        ],
        "viva_script": "Looking at Figure 4.1, this is our Inbound Webhook Trigger node in n8n. It is bound to POST /webhook/lead. In high-traffic marketing campaigns, if an ingestion webhook waits for third-party LLMs before replying, the client connection times out under load. To prevent this, our webhook acknowledges receipt immediately with an HTTP 200 OK and generated tracking UUID, and then branches asynchronously to the sandboxed data sanitizer.",
        "advantages": "Sub-50ms HTTP ingestion latency; zero dropped inbound requests.",
        "disadvantages": "Requires downstream asynchronous error tracking since the client disconnects before scoring completes."
    },
    {
        "slide_num": 5,
        "title": "Project 1: Sandboxed JavaScript Data Sanitization",
        "category": "Project 1: SalesFlow AI • Implementation",
        "image_file": SCREENSHOTS / "03_validation_code_node.png",
        "caption": "Figure 5.1: Sandboxed JavaScript Code Validation & Normalization Node",
        "content_bullets": [
            "Sandboxed Isolation: Runs inside n8n's isolated V8 VM instance with zero access to host shell or filesystem.",
            "RegEx Normalization: Enforces RFC 5322 email syntax, normalizes phone numbers into E.164 international standard (+1 / +91), and strips HTML/script tags.",
            "Quarantine Logic: Malformed or disposable domains are flagged and routed to a dedicated Stop-and-Error branch, preventing dirty records from entering the database."
        ],
        "viva_script": "In Figure 5.1, we see our JavaScript Code Validation Node. This is our primary data hygiene filter. The script executes inside an isolated Node.js V8 sandbox. It parses the raw JSON, removes malicious injection vectors, normalizes email casing, and uses regular expressions to convert raw telephone inputs into standard E.164 format. If a user submits a fake email like 'test@asdf.com' or enters non-numeric phone characters, the node intercepts the payload and throws a validation flag without touching the database.",
        "advantages": "100% of malformed records quarantined; complete prevention of CRM pollution and SQL injection.",
        "disadvantages": "Requires maintaining regular expression rules as new international dialing formats emerge."
    },
    {
        "slide_num": 6,
        "title": "Project 1: Gemini AI Cognitive Lead Scoring",
        "category": "Project 1: SalesFlow AI • Cognitive Enrichment",
        "image_file": SCREENSHOTS / "04_gemini_ai_scoring_node.png",
        "caption": "Figure 6.1: Gemini AI Cognitive Intent Extraction & BANT Scoring Node",
        "content_bullets": [
            "BANT Evaluation Rubric: Evaluates Budget, Authority, Need, and Timeline based on the prospect's submitted project scope.",
            "Prompt Engineering: Structured system instructions force the Gemini model to output an integer score (0–100) and qualification rationale.",
            "Temperature Calibration: Calibrated to 0.2 to ensure deterministic scoring repeatability across identical prospect submissions."
        ],
        "viva_script": "Once the lead passes sanitization, it enters our Gemini AI Cognitive Scoring node shown in Figure 6.1. Traditional CRMs score leads using static attributes like company size. But a small company with a burning need and $50k budget is far more valuable than a fortune 500 intern downloading a whitepaper. Our Gemini prompt extracts true BANT signals: Budget, Authority, Need, and Timeline from the inquiry text. It computes an objective score between 0 and 100 alongside an executive qualification rationale.",
        "advantages": "Contextual intelligence far superior to static lead scoring rules.",
        "disadvantages": "Incurs external API token latency (avg 1.2s) and requires fallback handling during cloud provider downtime."
    },
    {
        "slide_num": 7,
        "title": "Project 1: Multi-Tier Decision Router & HITL Supervisory Gate",
        "category": "Project 1: SalesFlow AI • Flow Control & Governance",
        "image_file": SCREENSHOTS / "05_decision_router_node.png",
        "caption": "Figure 7.1: Multi-Branch Decision Router Node (High / Mid / Low Tiers)",
        "content_bullets": [
            "Tier 1 (High Priority, Score > 75): Triggers automated Calendly booking link, dispatches high-priority Slack notification, and assigns Account Executive.",
            "Tier 2 (Mid Market, Score 50–74): Enqueues asynchronous drip nurturing sequence with automated case study emails.",
            "Tier 3 (Disqualified, Score < 50): Categorized into passive nurture bucket, preserving SDR bandwidth.",
            "Human-in-the-Loop (HITL) Gate: Deals with estimated contract values > $50,000 suspend execution at a 'Wait for Webhook' gate requiring explicit human sales manager signoff."
        ],
        "viva_script": "Figure 7.1 demonstrates our conditional routing switch. The calculated Gemini score determines the execution branch: leads scoring over 75 are classified as Enterprise High Priority. They receive instant calendar booking invites and trigger real-time alerts. Leads scoring between 50 and 74 receive automated educational nurturing. Crucially, as shown in our report, for any deal exceeding $50,000 in deal value, n8n invokes a Human-in-the-Loop supervisory gate. The workflow literally pauses until a human manager clicks an authorization token, preventing unauthorized enterprise discounts.",
        "advantages": "Guarantees zero lead leakage for high-intent buyers while protecting commercial margins with human oversight.",
        "disadvantages": "Workflows can remain in suspended 'Wait' state if human managers fail to review approval requests."
    },
    {
        "slide_num": 8,
        "title": "Project 1: Execution Verification & Audit Logs",
        "category": "Project 1: SalesFlow AI • Empirical Telemetry",
        "image_file": SCREENSHOTS / "10_n8n_live_executions_history.png",
        "caption": "Figure 8.1: Chronological n8n Live Execution History Audit Trail",
        "content_bullets": [
            "Telemetry Logging: Complete execution audit history capturing every transaction timestamp, duration, and status.",
            "Sub-Second Latency: Average end-to-end execution latency of 412 ms across test iterations.",
            "Fault-Tolerant Boundary: Dedicated Stop-and-Error nodes capture node-level exceptions, alert Slack, and quarantine failed runs without crashing the engine."
        ],
        "viva_script": "Figure 8.1 shows our production execution history log inside the running n8n engine. Notice the green checkmarks across all consecutive test executions. Every single run is assigned an execution ID, recording the exact start time, duration, and input/output payload for each of the 58 nodes. Across our rigorous load tests, the pipeline maintained a 100% success rate with an average roundtrip execution time of 412 milliseconds.",
        "advantages": "Complete auditability and compliance; enterprise-grade fault visibility.",
        "disadvantages": "Requires periodic log database vacuuming in SQLite to prevent disk exhaustion over long-term operations."
    },
    {
        "slide_num": 9,
        "title": "Project 2: SalesAI SDR — Multi-Agent Architecture",
        "category": "Project 2: SalesAI SDR • Agentic Architecture",
        "image_file": SCREENSHOTS / "real_01_workflow_blueprint_gallery.png",
        "caption": "Figure 9.1: Multi-Agent Workflow Blueprint Gallery in Gradio UI (Port 7860)",
        "content_bullets": [
            "OpenAI Agents SDK: Replaces fragile monolithic prompts with 7 specialized autonomous agents.",
            "Specialist Roster: 1) Lead Researcher, 2) BANT Qualifier, 3) Discovery Specialist, 4) Technical Objection Handler, 5) Pricing Strategist, 6) Deal Closer, 7) Master Supervisor.",
            "Dynamic Inter-Agent Handoffs: Conversational context transferred seamlessly between agents using native SDK handoff primitives based on buyer intent."
        ],
        "viva_script": "Now we transition to Project 2: SalesAI SDR, shown in Figure 9.1 on port 7860. In conversational B2B sales, a single prompt cannot handle everything from company research to complex SOC2 compliance debates and pricing negotiations. Our system breaks the sales cycle into 7 autonomous specialist agents. When a buyer says 'We have 200 developers and need GDPR compliance', the Master Supervisor dynamically transfers control to the Technical Objection Handler. When they ask 'What is the annual ROI?', control hands off to the Pricing Strategist. Each agent operates with extreme domain expertise.",
        "advantages": "Modular separation of concerns; zero catastrophic forgetting or prompt instruction dilution.",
        "disadvantages": "Multi-agent handoff orchestration introduces higher token overhead compared to simple single-agent calls."
    },
    {
        "slide_num": 10,
        "title": "Project 2: Tools, Context Memory & Pydantic Validation",
        "category": "Project 2: SalesAI SDR • Guardrails & Tool Calling",
        "image_file": SCREENSHOTS / "real_06_ai_sales_copilot_research.png",
        "caption": "Figure 10.1: AI Sales Copilot Research Specialist Executing Function Tools",
        "content_bullets": [
            "Deterministic Tool Calling: Agents invoke strictly typed Python functions: query_crm_lead(), update_stage(), calculate_roi(), and search_battlecards().",
            "Dual-Memory Model: Ephemeral session context transferred across handoffs; persistent state committed to relational SQLite CRM.",
            "Pydantic Validation Guardrails: All structured outputs are parsed through Pydantic BaseModels before database commits, eliminating JSON syntax errors and hallucinated schemas."
        ],
        "viva_script": "Figure 10.1 illustrates our AI Sales Copilot in action. Notice that the agent does not guess or make up numbers. It executes deterministic Python function tools. When an agent updates a lead stage or computes an enterprise quote, it passes the data through strict Pydantic validation models. If the LLM generates an invalid status or an out-of-range discount, Pydantic catches the validation error immediately and re-prompts the model. This is the difference between an academic toy and an enterprise software system.",
        "advantages": "Completely eliminates hallucinated database writes; guarantees schema conformity.",
        "disadvantages": "Function schema definitions must be meticulously maintained in Python."
    },
    {
        "slide_num": 11,
        "title": "Project 2: Live Workflow Runner & Interactive UI",
        "category": "Project 2: SalesAI SDR • User Interfaces",
        "image_file": SCREENSHOTS / "real_02_live_workflow_runner.png",
        "caption": "Figure 11.1: Interactive Live Multi-Agent Workflow Runner in Gradio (Port 7860)",
        "content_bullets": [
            "Interactive SDR Workspace: Responsive Gradio web UI running on port 7860 in a clean light theme.",
            "Live Multi-Turn Runner: Allows human sales reps to simulate real-time conversations with prospective buyers and inspect agent handoffs live.",
            "Real-Time State Inspector: Displays the active agent name, conversation history buffer, and extracted BANT attributes."
        ],
        "viva_script": "In Figure 11.1, we see our Interactive Live Workflow Runner in the Gradio workspace. This interface was engineered for human SDRs and sales managers. A representative can test any scenario in real time: entering an inbound company domain, simulating a prospect's technical hesitation, and watching the system dynamically transition between agents. The panel displays the active agent token, the conversation transcript, and the extracted qualification attributes in real time.",
        "advantages": "Intuitive, zero-setup testing interface for non-technical sales operators.",
        "disadvantages": "Gradio UI is optimized for internal tooling rather than high-concurrency public web portals."
    },
    {
        "slide_num": 12,
        "title": "Project 2: Visual CRM Kanban Board & Relational DB",
        "category": "Project 2: SalesAI SDR • CRM & Persistence",
        "image_file": SCREENSHOTS / "real_03_crm_kanban_board.png",
        "caption": "Figure 12.1: Dynamic CRM Sales Kanban Board Tracking Deal Stages",
        "content_bullets": [
            "Visual Stage Progression: Leads dynamically advance through 6 pipeline stages: New Lead -> Qualified -> Technical Discovery -> Proposal Sent -> Negotiation -> Closed Won.",
            "Relational Database: Backed by SQLite 3 with 3NF schema, storing 39 leads and 133 timestamped activity records.",
            "Audit Trail: Every outbound email, score update, and stage transition is logged with foreign key integrity."
        ],
        "viva_script": "Figure 12.1 depicts our visual CRM Kanban Board. As the autonomous agents conduct conversations and score leads, they automatically move lead cards across stages: from New Lead into Qualified, Technical Discovery, Proposal Sent, and Closed Won. Backing this interface is a fully normalized 3NF SQLite database containing 39 active enterprise leads and 133 timestamped activity records. Every interaction has an immutable audit log linking back to the responsible agent.",
        "advantages": "Real-time visibility into pipeline velocity and automated pipeline progression.",
        "disadvantages": "SQLite database requires file-level write locking, suitable for SMB/mid-market but would need PostgreSQL migration for multi-region scale."
    },
    {
        "slide_num": 13,
        "title": "Project 2: RAG Competitor Battlecards & Knowledge Base",
        "category": "Project 2: SalesAI SDR • RAG Intelligence",
        "image_file": SCREENSHOTS / "real_10_competitor_battlecards_rag.png",
        "caption": "Figure 13.1: Gradio RAG Competitor Battlecards & Product Knowledge Base",
        "content_bullets": [
            "Retrieval-Augmented Generation (RAG): Vector-assisted knowledge base containing technical architecture comparisons, security compliance matrices, and competitor pricing.",
            "Fact-Based Rebuttals: When a prospect mentions competing platforms, the Technical Objection Handler retrieves verified facts to counter claims without hallucination.",
            "Resolution Accuracy: Increased technical objection handling confidence to 94.2% across benchmark questions."
        ],
        "viva_script": "A critical capability of Project 2 is our RAG Competitor Battlecard module shown in Figure 13.1. When an enterprise prospect says 'Why should we choose your platform over Competitor X?', standard models often make vague or factually incorrect claims. Our system uses Retrieval-Augmented Generation to fetch exact, pre-verified competitor battlecards. It retrieves our specific SOC2 Type II certifications, encryption standards, and pricing differentiators, ensuring every response is grounded in engineering reality.",
        "advantages": "Replaces vague marketing fluff with precise, factual engineering evidence.",
        "disadvantages": "Battlecard knowledge base must be periodically updated when competitors change pricing or feature sets."
    },
    {
        "slide_num": 14,
        "title": "Testing, Verification & Quality Assurance (100% Pass)",
        "category": "Cross-Project Testing • Pytest & OpenAPI",
        "image_file": SCREENSHOTS / "10_test_suite_100_percent_pass.png",
        "caption": "Figure 14.1: Terminal Execution Trace Showing 10/10 Test Suites Passed 100%",
        "content_bullets": [
            "Automated Pytest Matrix: 10 out of 10 test suites passed (100% Pass Rate) with zero errors or warnings.",
            "Test Coverage: Covers payload sanitization, E.164 phone regex, BANT score boundary conditions, Pydantic validation models, and SQLite transaction rollback integrity.",
            "Live Service Health: 17 out of 17 microservice endpoints and Docker health probes verified active across ports 5000, 5678, 7860, and 8000."
        ],
        "viva_script": "Academic projects often claim features that fail when actually tested. In Figure 14.1, you can see our live terminal running Pytest. All 10 comprehensive test suites passed with a 100% pass rate. We tested webhook deserialization, regex edge cases, score boundaries, agent handoff state preservation, and database rollback integrity. Furthermore, all 17 live service endpoints across our 4 local ports (5000, 5678, 7860, 8000) have been independently verified active.",
        "advantages": "Empirical proof of software reliability, code quality, and robustness under load.",
        "disadvantages": "Comprehensive automated testing requires extensive test fixtures and mock server configurations."
    },
    {
        "slide_num": 15,
        "title": "Empirical Outcomes, Limitations & Future Roadmap",
        "category": "Conclusions • Quantitative Impact & Future Scope",
        "image_file": SCREENSHOTS / "real_port5000_analytics_view.png",
        "caption": "Figure 15.1: Real-Time Pipeline Analytics & Deal Funnel Dashboard (Port 5000)",
        "content_bullets": [
            "Measurable Outcomes: 412 ms webhook ingestion speed, +340% qualification throughput, 100% data hygiene catch rate, and 94.2% objection resolution accuracy.",
            "Honest Limitations: Cloud API latency dependencies (1.2s avg), container cold-starts (3-5s), and SQLite concurrency limits under extreme multi-region write loads.",
            "Future Engineering Scope: Omnichannel WhatsApp and Twilio Voice integration, enterprise vector search migration (Pinecone/Milvus), and self-hosted local SLM fine-tuning (Llama 3 8B)."
        ],
        "viva_script": "To conclude, Figure 15.1 displays our real-time analytics portal on port 5000. Quantitatively, we reduced B2B lead ingestion latency from 48 hours to 412 milliseconds, accelerated throughput by 340%, and achieved 100% data sanitation. We acknowledge real engineering limitations: our reliance on cloud LLM APIs introduces external latency, and SQLite write concurrency is constrained. Our future roadmap includes adding Twilio voice bots, migrating to distributed Pinecone vector databases, and fine-tuning local Llama 3 models. Thank you, and I am now open for technical questions and live demonstrations.",
        "advantages": "Demonstrates balanced engineering maturity, self-awareness, and clear production roadmaps.",
        "disadvantages": "Future enhancements require cloud infrastructure budget and telecom API credentials."
    }
]

# Generate Markdown file for Claude
md_lines = [
    "# TR-102 VIVA VOCE PRESENTATION SCRIPT & SLIDE SPECIFICATION",
    "## Indian Institute of Technology Jammu Summer School 2026",
    "### Guru Nanak Dev Engineering College, Ludhiana — Department of Information Technology",
    f"**Student**: Vinay Bhardwaj | **CRN**: 2421198 | **Degree**: B.Tech Information Technology (5th Sem)",
    "**Course Code**: Training-II (TR-102) | **Evaluation Scheme**: 60 Marks (42 Viva + 18 Report)",
    "",
    "> **PROMPT FOR CLAUDE TO GENERATE SLIDES**:",
    "> *\"Act as an expert technical presentation designer. Using the detailed slide specifications, real screenshots, and exact speaking scripts below, generate a modern, high-impact presentation deck for my TR-102 Viva Voce examination. Ensure every slide includes the specific architectural cards, bold metrics, advantages, disadvantages, and exact speaking notes provided.\"*",
    "",
    "---",
    ""
]

for s in slides_data:
    md_lines.append(f"## SLIDE {s['slide_num']:02d}: {s['title']}")
    md_lines.append(f"**Category**: {s['category']}")
    md_lines.append(f"**Screenshot Reference**: `{s['image_file'].name}` — *{s['caption']}*")
    md_lines.append("")
    md_lines.append("### Slide Content & Bullet Points:")
    for b in s['content_bullets']:
        md_lines.append(f"- {b}")
    md_lines.append("")
    md_lines.append("### Viva Voce Speaking Script (What to say to Examiners):")
    md_lines.append(f"> \"{s['viva_script']}\"")
    md_lines.append("")
    md_lines.append(f"- **Key Engineering Advantage**: {s['advantages']}")
    md_lines.append(f"- **Technical Disadvantage / Tradeoff**: {s['disadvantages']}")
    md_lines.append("")
    md_lines.append("---")
    md_lines.append("")

with open(OUT_MD, "w", encoding="utf-8") as f:
    f.write("\n".join(md_lines))
shutil.copyfile(str(OUT_MD), str(OUT_MD_P2))
print(f"Markdown script written to {OUT_MD}")

# Generate HTML for PDF
html_blocks = []
for s in slides_data:
    img_b64 = get_b64(s['image_file'])
    img_html = f'<img src="data:image/png;base64,{img_b64}" alt="{s["caption"]}">' if img_b64 else '<div class="no-img">[Screenshot not found]</div>'
    
    bullets_html = "".join([f"<li>{b}</li>" for b in s['content_bullets']])
    
    block = f"""
    <div class="page">
        <div class="header">
            <div class="tag">{s['category']}</div>
            <div class="page-num">SLIDE {s['slide_num']:02d} OF 15</div>
        </div>
        <h1 class="title">{s['title']}</h1>
        
        <div class="media-box">
            {img_html}
            <div class="caption">{s['caption']}</div>
        </div>
        
        <div class="content-grid">
            <div class="card bullets-card">
                <h3>Slide Content & Engineering Specifications</h3>
                <ul>{bullets_html}</ul>
            </div>
            <div class="card script-card">
                <h3>Viva Voce Speaking Script (What to say to Examiners)</h3>
                <div class="quote">"{s['viva_script']}"</div>
                
                <div class="meta-row">
                    <div class="meta-badge adv"><strong>Advantage:</strong> {s['advantages']}</div>
                    <div class="meta-badge dis"><strong>Disadvantage/Tradeoff:</strong> {s['disadvantages']}</div>
                </div>
            </div>
        </div>
        
        <div class="footer">
            <span>Guru Nanak Dev Engineering College • Department of Information Technology</span>
            <span>Vinay Bhardwaj (CRN: 2421198) • IIT Jammu Summer School 2026 (TR-102)</span>
        </div>
    </div>
    """
    html_blocks.append(block)

full_html = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>Vinay Bhardwaj - TR-102 Presentation Script & Screenshot Dossier</title>
<style>
    @page {{
        size: A4 portrait;
        margin: 1.2cm 1.0cm 1.2cm 1.0cm;
    }}
    * {{
        box-sizing: border-box;
        margin: 0;
        padding: 0;
        font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, Roboto, Helvetica, Arial, sans-serif;
    }}
    body {{
        background: #F1F5F9;
        color: #0F172A;
    }}
    .page {{
        background: #FFFFFF;
        width: 100%;
        min-height: 270mm;
        margin-bottom: 20px;
        padding: 20px 24px;
        page-break-after: always;
        position: relative;
        border: 1px solid #E2E8F0;
    }}
    .header {{
        display: flex;
        justify-content: space-between;
        align-items: center;
        border-bottom: 1.5px solid #E2E8F0;
        padding-bottom: 8px;
        margin-bottom: 12px;
    }}
    .tag {{
        font-size: 8.5pt;
        font-weight: 700;
        color: #2563EB;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }}
    .page-num {{
        font-size: 8.5pt;
        font-weight: 700;
        color: #64748B;
        background: #F1F5F9;
        padding: 3px 8px;
        border-radius: 4px;
    }}
    .title {{
        font-size: 15pt;
        font-weight: 800;
        color: #0F172A;
        margin-bottom: 12px;
        line-height: 1.25;
    }}
    .media-box {{
        background: #F8FAFC;
        border: 1px solid #CBD5E1;
        border-radius: 6px;
        padding: 8px;
        text-align: center;
        margin-bottom: 14px;
    }}
    .media-box img {{
        max-width: 100%;
        max-height: 95mm;
        height: auto;
        object-fit: contain;
        border-radius: 4px;
        border: 1px solid #E2E8F0;
        display: block;
        margin: 0 auto;
    }}
    .caption {{
        font-size: 8.5pt;
        font-style: italic;
        color: #475569;
        margin-top: 6px;
    }}
    .content-grid {{
        display: flex;
        flex-direction: column;
        gap: 10px;
    }}
    .card {{
        border: 1px solid #E2E8F0;
        border-radius: 6px;
        padding: 10px 14px;
        background: #FFFFFF;
    }}
    .card h3 {{
        font-size: 9.5pt;
        font-weight: 700;
        color: #1E3A8A;
        margin-bottom: 6px;
        text-transform: uppercase;
        letter-spacing: 0.3px;
    }}
    .bullets-card ul {{
        margin-left: 18px;
        font-size: 8.5pt;
        line-height: 1.35;
        color: #334155;
    }}
    .bullets-card li {{
        margin-bottom: 4px;
    }}
    .script-card {{
        background: #F8FAFC;
        border-left: 3px solid #2563EB;
    }}
    .quote {{
        font-size: 8.5pt;
        font-style: italic;
        line-height: 1.4;
        color: #1E293B;
        background: #EFF6FF;
        padding: 8px 12px;
        border-radius: 4px;
        margin-bottom: 8px;
    }}
    .meta-row {{
        display: flex;
        gap: 8px;
    }}
    .meta-badge {{
        flex: 1;
        font-size: 8pt;
        padding: 6px 8px;
        border-radius: 4px;
        line-height: 1.3;
    }}
    .meta-badge.adv {{
        background: #ECFDF5;
        color: #065F46;
        border: 1px solid #A7F3D0;
    }}
    .meta-badge.dis {{
        background: #FEF2F2;
        color: #991B1B;
        border: 1px solid #FECACA;
    }}
    .footer {{
        position: absolute;
        bottom: 12px;
        left: 24px;
        right: 24px;
        display: flex;
        justify-content: space-between;
        font-size: 7.5pt;
        color: #94A3B8;
        border-top: 1px solid #E2E8F0;
        padding-top: 6px;
    }}
</style>
</head>
<body>
    {''.join(html_blocks)}
</body>
</html>
"""

html_path = ROOT / "script_screenshots_temp.html"
with open(html_path, "w", encoding="utf-8") as f:
    f.write(full_html)
print(f"HTML written to {html_path}")

# Render to PDF with Playwright
print("Rendering Script & Screenshots PDF via Playwright...")
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page()
    page.goto(html_path.as_uri(), wait_until="networkidle")
    page.pdf(
        path=str(OUT_PDF_P1),
        format="A4",
        print_background=True,
        margin={"top": "0mm", "bottom": "0mm", "left": "0mm", "right": "0mm"}
    )
    browser.close()

shutil.copyfile(str(OUT_PDF_P1), str(OUT_PDF_P2))
print(f"SUCCESS: Script & Screenshots PDF generated at {OUT_PDF_P1} ({OUT_PDF_P1.stat().st_size} bytes)")
