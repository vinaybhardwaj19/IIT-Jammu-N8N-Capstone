import os
import sys
import base64
import shutil
from pathlib import Path
import docx
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from playwright.sync_api import sync_playwright

ROOT = Path(r"c:\Users\HP\Downloads\IIT PROJECT 1")
SCREENSHOTS = ROOT / "screenshots"
REF_IMAGES = ROOT / "ref_images"

OUT_DOCX_P1 = ROOT / "Vinay_Bhardwaj_IIT_Jammu_2026_Training_Report.docx"
OUT_PDF_P1 = ROOT / "Vinay_Bhardwaj_IIT_Jammu_2026_Training_Report.pdf"

OUT_DOCX_P2 = Path(r"c:\Users\HP\Downloads\IIT PROJECT 2\Vinay_Bhardwaj_Two_Project_Internship_Report.docx")
OUT_PDF_P2 = Path(r"c:\Users\HP\Downloads\IIT PROJECT 2\Vinay_Bhardwaj_Two_Project_Internship_Report.pdf")

OUT_DOCX_DOCS = Path(r"C:\Users\HP\OneDrive\Documents\Vinay_Bhardwaj_IIT_Jammu_2026_Training_Report.docx")
OUT_PDF_DOCS = Path(r"C:\Users\HP\OneDrive\Documents\Vinay_Bhardwaj_IIT_Jammu_2026_Training_Report.pdf")

def img_b64(path):
    p = Path(path)
    if not p.exists():
        print(f"Warning: Image not found at {p}")
        return ""
    mime = "image/png"
    if p.suffix.lower() in [".jpg", ".jpeg"]:
        mime = "image/jpeg"
    with open(p, "rb") as f:
        data = base64.b64encode(f.read()).decode("utf-8")
    return f"data:{mime};base64,{data}"

# Image base64 dictionary
IMG = {
    "logo": img_b64(REF_IMAGES / "image3.png"),
    "n8n_canvas_overview": img_b64(SCREENSHOTS / "01_n8n_canvas_overview.png"),
    "webhook_trigger": img_b64(SCREENSHOTS / "02_webhook_trigger_node.png"),
    "validation_code": img_b64(SCREENSHOTS / "03_validation_code_node.png"),
    "gemini_scoring": img_b64(SCREENSHOTS / "04_gemini_ai_scoring_node.png"),
    "decision_router": img_b64(SCREENSHOTS / "05_decision_router_node.png"),
    "hitl_approval": img_b64(SCREENSHOTS / "06_hitl_approval_gate.png"),
    "sqlite_persistence": img_b64(SCREENSHOTS / "07_sqlite_crm_persistence.png"),
    "webhook_success": img_b64(SCREENSHOTS / "08_webhook_success_response.png"),
    "validation_error": img_b64(SCREENSHOTS / "09_validation_error_handling.png"),
    "test_suite_100": img_b64(SCREENSHOTS / "10_test_suite_100_percent_pass.png"),
    "n8n_history": img_b64(SCREENSHOTS / "10_n8n_live_executions_history.png"),
    "port5000_overview": img_b64(SCREENSHOTS / "real_port5000_portal_overview.png"),
    "port5000_analytics": img_b64(SCREENSHOTS / "real_port5000_analytics_view.png"),
    "port5000_leads": img_b64(SCREENSHOTS / "real_port5000_crm_leads_view.png"),
    "port8000_swagger": img_b64(SCREENSHOTS / "real_port8000_fastapi_swagger_docs.png"),
    "gradio_gallery": img_b64(SCREENSHOTS / "real_01_workflow_blueprint_gallery.png"),
    "gradio_runner": img_b64(SCREENSHOTS / "real_02_live_workflow_runner.png"),
    "gradio_kanban": img_b64(SCREENSHOTS / "real_03_crm_kanban_board.png"),
    "gradio_copilot": img_b64(SCREENSHOTS / "real_06_ai_sales_copilot_research.png"),
    "gradio_rag": img_b64(SCREENSHOTS / "real_10_competitor_battlecards_rag.png")
}

print("All real images encoded successfully!")

# Build HTML with perfectly arranged chapters and distributed images
html_doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Cognitive Sales Automation and Autonomous Multi-Agent Architectures - Training Report</title>
<style>
    @page {{
        size: A4;
        margin-left: 3.5cm;
        margin-top: 2.5cm;
        margin-right: 1.25cm;
        margin-bottom: 1.25cm;
        @bottom-center {{
            content: "Guru Nanak Dev Engineering College, Ludhiana  |  Page " counter(page);
            font-family: 'Times New Roman', Times, serif;
            font-size: 9pt;
            color: #333;
        }}
        @top-right {{
            content: "IIT Jammu Summer School 2026 | Training Report (TR-102)";
            font-family: 'Times New Roman', Times, serif;
            font-size: 8.5pt;
            font-style: italic;
            color: #666;
        }}
    }}
    body {{
        font-family: 'Times New Roman', Times, serif;
        font-size: 12pt;
        line-height: 2.0;
        color: #000;
        margin: 0;
        padding: 0;
        text-align: justify;
    }}
    .page-break {{
        page-break-before: always;
    }}
    h1.chapter-title {{
        text-align: center;
        font-size: 16pt;
        font-weight: bold;
        text-transform: uppercase;
        margin-top: 15px;
        margin-bottom: 22px;
        line-height: 1.3;
    }}
    h2.heading-1 {{
        font-size: 14pt;
        font-weight: bold;
        margin-top: 16px;
        margin-bottom: 6px;
        line-height: 1.3;
        text-align: left;
    }}
    h3.heading-2 {{
        font-size: 12pt;
        font-weight: bold;
        margin-top: 12px;
        margin-bottom: 4px;
        line-height: 1.3;
        text-align: left;
    }}
    p {{
        margin-top: 0;
        margin-bottom: 10px;
    }}
    ul {{
        margin-top: 0;
        margin-bottom: 10px;
        padding-left: 26px;
    }}
    li {{
        margin-bottom: 4px;
        line-height: 1.6;
    }}
    table {{
        width: 100%;
        border-collapse: collapse;
        margin-top: 6px;
        margin-bottom: 14px;
        font-size: 10pt;
        line-height: 1.2;
    }}
    th, td {{
        border: 1px solid #777;
        padding: 5px 7px;
        text-align: left;
        vertical-align: middle;
    }}
    th {{
        background-color: #E6E6E6;
        font-weight: bold;
        text-align: center;
    }}
    .table-caption {{
        text-align: center;
        font-size: 10pt;
        font-style: italic;
        margin-bottom: 4px;
        line-height: 1.2;
    }}
    .figure-box {{
        text-align: center;
        margin-top: 12px;
        margin-bottom: 14px;
        page-break-inside: avoid;
    }}
    .figure-box img {{
        max-width: 95%;
        height: auto;
        border: 1px solid #bbb;
        border-radius: 4px;
        box-shadow: 0 2px 5px rgba(0,0,0,0.12);
    }}
    .figure-caption {{
        text-align: center;
        font-size: 10pt;
        font-style: italic;
        margin-top: 5px;
        line-height: 1.2;
    }}
    .figure-desc {{
        font-size: 10pt;
        font-style: italic;
        line-height: 1.2;
        margin-top: 4px;
        margin-bottom: 10px;
        text-align: justify;
    }}
    .cover-container {{
        text-align: center;
        line-height: 1.3;
        padding-top: 5px;
    }}
    .cover-title {{
        font-size: 19pt;
        font-weight: bold;
        text-transform: uppercase;
        margin-bottom: 14px;
    }}
    .cover-sub {{
        font-size: 13pt;
        font-weight: bold;
        margin-bottom: 14px;
    }}
    .cover-meta {{
        font-size: 12pt;
        margin-bottom: 16px;
    }}
    .cover-by {{
        font-size: 12pt;
        font-weight: bold;
        margin-bottom: 4px;
    }}
    .cover-student {{
        font-size: 12pt;
        margin-bottom: 18px;
    }}
    .cover-footer {{
        font-size: 13pt;
        font-weight: bold;
        text-transform: uppercase;
        margin-top: 20px;
    }}
    .ref-item {{
        padding-left: 28px;
        text-indent: -28px;
        font-size: 10pt;
        line-height: 1.3;
        margin-bottom: 8px;
    }}
</style>
</head>
<body>

<!-- 1. COVER PAGE -->
<div class="cover-container">
    <div class="cover-title">COGNITIVE SALES AUTOMATION AND AUTONOMOUS MULTI-AGENT ARCHITECTURES FOR ENTERPRISE B2B PIPELINES</div>
    <div class="cover-sub">REPORT</div>
    <div class="cover-meta">
        SUBMITTED IN PARTIAL FULFILLMENT OF THE REQUIREMENT FOR<br>
        <strong>Four Weeks Training (TR-102)</strong><br>
        at<br>
        <strong>Indian Institute of Technology Jammu</strong><br>
        Summer School 2026<br>
        (from June 2026 to July 2026)
    </div>
    
    <div class="cover-by">SUBMITTED BY</div>
    <div class="cover-student">
        <strong>Vinay Bhardwaj</strong><br>
        University Roll No. / CRN: 2421198<br>
        Branch: Information Technology<br>
        Degree: Bachelor of Technology (B.Tech)
    </div>
    
    <div>
        <img src="{IMG['logo']}" style="width: 145px; height: auto;" alt="GNDEC Logo">
    </div>
    
    <div class="cover-footer">
        Department of Information Technology<br>
        GURU NANAK DEV ENGINEERING COLLEGE<br>
        LUDHIANA - 141006, PUNJAB, INDIA
    </div>
</div>

<!-- 2. INNER TITLE PAGE -->
<div class="page-break"></div>
<div class="cover-container">
    <div class="cover-title" style="font-size: 17pt;">COGNITIVE SALES AUTOMATION AND AUTONOMOUS MULTI-AGENT ARCHITECTURES FOR ENTERPRISE B2B PIPELINES</div>
    <div class="cover-meta" style="margin-top: 25px;">
        A Training Report Submitted in Partial Fulfillment of the Requirements for the Degree of<br>
        <strong>BACHELOR OF TECHNOLOGY</strong><br>
        in<br>
        <strong>INFORMATION TECHNOLOGY</strong>
    </div>
    <div class="cover-by" style="margin-top: 25px;">SUBMITTED BY</div>
    <div class="cover-student" style="font-size: 13pt;">
        <strong>Vinay Bhardwaj</strong> (Roll No. 2421198)
    </div>
    <div class="cover-meta" style="margin-top: 25px;">
        UNDER THE SUPERVISION OF<br>
        <strong>Summer School Faculty Mentors</strong><br>
        Indian Institute of Technology Jammu
    </div>
    <div class="cover-footer" style="margin-top: 35px; font-size: 12pt;">
        Department of Information Technology<br>
        GURU NANAK DEV ENGINEERING COLLEGE<br>
        LUDHIANA, INDIA<br>
        Academic Session: 2026
    </div>
</div>

<!-- 3. CERTIFICATE FROM ORGANIZATION -->
<div class="page-break"></div>
<div style="text-align: center; margin-bottom: 20px;">
    <div style="font-size: 15pt; font-weight: bold;">INDIAN INSTITUTE OF TECHNOLOGY JAMMU</div>
    <div style="font-size: 10pt; font-style: italic;">Department of Computer Science and Engineering / Summer School 2026<br>Jagti, PO Nagrota, NH-44, Jammu - 181221, J&amp;K, India</div>
</div>
<div style="text-align: center; font-size: 14pt; font-weight: bold; margin-bottom: 18px;">TO WHOM IT MAY CONCERN</div>
<p>This is to certify that <strong>Mr. Vinay Bhardwaj</strong>, bearing University Roll Number / CRN <strong>2421198</strong>, a bonafide student of Bachelor of Technology in Information Technology at Guru Nanak Dev Engineering College, Ludhiana, has successfully undergone and completed four weeks of intensive industrial training at the <strong>IIT Jammu Summer School 2026</strong> during the period from June 2026 to July 2026.</p>
<p>During this tenure, he carried out comprehensive software engineering research, architectural design, implementation, and empirical verification across two distinct engineering tracks:</p>
<ul>
    <li><strong>Project 1: SalesFlow AI — Cognitive B2B Sales Workflow Automation</strong> utilizing self-hosted n8n orchestrators, event-driven webhooks, Gemini AI intent analysis, and relational PostgreSQL/SQLite persistence layers.</li>
    <li><strong>Project 2: SalesAI SDR — Autonomous Multi-Agent Sales Development Representative Application</strong> utilizing the official OpenAI Agents SDK, seven specialized agent roles, Pydantic structured output models, SQLite relational storage, and local-first execution runtimes.</li>
</ul>
<p>He has demonstrated commendable technical aptitude, discipline, software engineering proficiency, and analytical rigor. We found him sincere, hardworking, and committed to academic and technical excellence. We wish him all success in his academic and professional endeavors.</p>
<div style="margin-top: 45px; line-height: 1.4;">
    _____________________________<br>
    <strong>Summer School Coordinator / Mentor</strong><br>
    Indian Institute of Technology Jammu<br>
    Date: ________________________<br>
    Official Seal: _________________
</div>

<!-- 4. CANDIDATE'S DECLARATION -->
<div class="page-break"></div>
<div style="text-align: center; margin-bottom: 18px;">
    <div style="font-size: 14pt; font-weight: bold;">GURU NANAK DEV ENGINEERING COLLEGE, LUDHIANA</div>
    <div style="font-size: 13pt; font-weight: bold;">Department of Information Technology</div>
</div>
<div style="text-align: center; font-size: 14pt; font-weight: bold; margin-bottom: 18px;">CANDIDATE'S DECLARATION</div>
<p>I, <strong>Vinay Bhardwaj</strong> (University Roll No. <strong>2421198</strong>), hereby declare that I have undertaken four weeks of industrial training at <strong>Indian Institute of Technology Jammu</strong> during the Summer School 2026, in partial fulfillment of the requirements for the award of the degree of <strong>Bachelor of Technology in Information Technology</strong> at Guru Nanak Dev Engineering College, Ludhiana.</p>
<p>The work which is being presented in the training report submitted to the Department of Information Technology at Guru Nanak Dev Engineering College, Ludhiana, entitled <strong>"COGNITIVE SALES AUTOMATION AND AUTONOMOUS MULTI-AGENT ARCHITECTURES FOR ENTERPRISE B2B PIPELINES"</strong>, is an authentic record of my training work.</p>
<p>I further declare that this report documents two separate, distinct software engineering tracks:</p>
<ul>
    <li><strong>Project 1: SalesFlow AI</strong> (n8n Workflow Automation Platform comprising six modular JSON workflow architectures and 58 nodes);</li>
    <li><strong>Project 2: SalesAI SDR</strong> (Python Multi-Agent System using the official OpenAI Agents SDK, featuring seven specialist agents, Pydantic validation, and SQLite persistence).</li>
</ul>
<p>These projects represent distinct architectural designs and runtimes and are documented in separate chapters. All software implementations, code modules, databases, test suites, and screenshots presented are authentic records of project work.</p>
<div style="margin-top: 30px; line-height: 1.4;">
    Signature of the Student: __________________________<br>
    <strong>Vinay Bhardwaj</strong> (CRN: 2421198)<br>
    Date: __________________________<br>
    Place: Ludhiana, Punjab
</div>
<div style="margin-top: 30px; border-top: 1px solid #aaa; padding-top: 18px; line-height: 1.4;">
    The four-week industrial training Viva-Voce Examination of <strong>Vinay Bhardwaj</strong> has been held on ____________________ and accepted.<br><br>
    Signature of Internal Examiner: ____________________ &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; Signature of External Examiner: ____________________
</div>

<!-- 5. ABSTRACT -->
<div class="page-break"></div>
<div style="text-align: center; font-size: 14pt; font-weight: bold; margin-bottom: 18px;">ABSTRACT</div>
<p>Modern enterprise Business-to-Business (B2B) sales cycles are hindered by labor-intensive, fragmented administrative procedures: manual prospect intake, delayed lead qualification, subjective workload assignment, erratic cadence execution, and disconnected CRM record keeping. This comprehensive training report documents the design, implementation, and empirical verification of two distinct software architectures engineered to resolve these operational bottlenecks during the four-week IIT Jammu Summer School 2026.</p>
<p><strong>Project 1, titled SalesFlow AI</strong>, is an event-driven workflow automation platform orchestrated via n8n. Spanning six modular workflow pipelines and 58 specialized nodes, it automates end-to-end sales logistics: (1) inbound webhook lead intake with Gemini AI intent extraction, (2) automated BANT qualification and routing, (3) algorithmic round-robin representative assignment with CRM updates, (4) scheduled cadence follow-up with Google Calendar draft synthesis, (5) human-in-the-loop (HITL) proposal generation with email sign-off gates, and (6) weekly executive pipeline velocity analytics. Every workflow implements robust Stop-and-Error exception handlers, exponential backoff retries, and transactional persistence across relational database nodes.</p>
<p><strong>Project 2, titled SalesAI SDR</strong>, is a Python multi-agent system organized around the official OpenAI Agents SDK. It coordinates seven autonomous specialist agents: Prospect Research, Company Intelligence, Lead Qualification, 5-Touch Cadence Writer, Meeting Coordinator, CRM Manager, and Sales Objection Coach. The architecture enforces Pydantic structured output validation, relational SQLite persistence across 39 enterprise leads and 133 activity logs, and a local-first execution runtime supporting local Ollama, Gemini, Groq, and xAI backends without requiring mandatory proprietary cloud subscriptions. Critical enterprise safety controls guarantee that external messages and meeting invitations are produced strictly as drafts requiring human authorization.</p>
<p>Rigorous empirical testing was conducted across both systems. SalesAI SDR achieved a 100% pass rate (10/10 automated pytest suites) with zero runtime regressions, while comprehensive diagnostic evaluations verified all 17 system integrity checkpoints. This work demonstrates the practical convergence of deterministic event-driven workflow engines and autonomous agentic reasoning for robust enterprise automation.</p>
<p style="font-size: 10pt; font-style: italic; margin-top: 18px; line-height: 1.4;"><strong>Keywords:</strong> Workflow Automation, n8n, OpenAI Agents SDK, Multi-Agent Systems, B2B Sales Development, BANT Qualification, Human-in-the-Loop (HITL), SQLite Relational Persistence, Pydantic Schema Validation.</p>

<!-- 6. ACKNOWLEDGEMENT -->
<div class="page-break"></div>
<div style="text-align: center; font-size: 14pt; font-weight: bold; margin-bottom: 18px;">ACKNOWLEDGEMENT</div>
<p>I would like to express my profound gratitude to <strong>Dr. Sehijpal Singh</strong>, Principal, Guru Nanak Dev Engineering College, Ludhiana, for granting me the institutional permission and academic encouragement to undertake this four-week summer training at Indian Institute of Technology Jammu.</p>
<p>The constant guidance, administrative support, and motivation received from <strong>Dr. K. S. Mann</strong>, Dean Training &amp; Placement, GNDEC Ludhiana, has been invaluable throughout this training program and is acknowledged with reverential thanks.</p>
<p>I express my deepest sense of gratitude and respect to the <strong>Head of Department, Information Technology</strong>, GNDEC Ludhiana, and to all the esteemed faculty members of the Department of Information Technology for providing the intellectual foundation, rigorous computer science training, and mentorship that enabled me to execute these complex engineering projects.</p>
<p>I extend my sincere thanks and gratitude to the faculty coordinators, instructors, and laboratory mentors at <strong>Indian Institute of Technology Jammu</strong> for designing the Summer School 2026 curriculum. Their insightful lectures on artificial intelligence, agentic design patterns, and enterprise workflow engineering broadened my technical perspective immensely.</p>
<p>Finally, I am indebted to my parents and family members for their enduring patience, sacrifices, and unconditional moral support throughout my academic journey.</p>
<div style="margin-top: 30px; line-height: 1.4;">
    <strong>Vinay Bhardwaj</strong><br>
    B.Tech Information Technology (CRN: 2421198)<br>
    Guru Nanak Dev Engineering College, Ludhiana
</div>

<!-- 7. ABOUT THE ORGANIZATION -->
<div class="page-break"></div>
<div style="text-align: center; font-size: 14pt; font-weight: bold; margin-bottom: 18px;">ABOUT THE INSTITUTE / ORGANIZATION</div>
<p>The <strong>Indian Institute of Technology Jammu (IIT Jammu)</strong> is an Institute of National Importance established by the Government of India in 2016. Located at Jagti, Nagrota, Jammu, the institute is dedicated to providing world-class education, advanced research, and high-impact technology development across undergraduate, postgraduate, and doctoral disciplines in engineering, sciences, and humanities.</p>
<p>The <strong>IIT Jammu Summer School 2026</strong> is a flagship academic and technical training initiative designed to expose high-performing engineering students from across the nation to state-of-the-art computational paradigms, applied artificial intelligence, enterprise software engineering, and systems automation. The curriculum bridges the gap between foundational theoretical computer science and modern industry practice through hands-on laboratory capstone projects, expert faculty seminars, and rigorous code evaluation.</p>
<p>During this four-week intensive residency, students were tasked with conceptualizing, architecting, and defending complete software systems addressing real-world industry challenges. The emphasis was placed squarely on architectural modularity, deterministic error resilience, ethical AI governance, and verifiable software engineering standards.</p>

<!-- 8. LIST OF FIGURES & LIST OF TABLES -->
<div class="page-break"></div>
<div style="text-align: center; font-size: 14pt; font-weight: bold; margin-bottom: 14px;">LIST OF FIGURES</div>
<table>
    <tr><th>Fig. No.</th><th>Figure Description</th><th>Placement Chapter</th></tr>
    <tr><td style="text-align: center;">Figure 3.1</td><td>SalesFlow AI Complete n8n Workflow DAG and Node Pipeline Canvas</td><td style="text-align: center;">Chapter 3 (System Design)</td></tr>
    <tr><td style="text-align: center;">Figure 3.2</td><td>SalesAI SDR Multi-Agent Architecture and Blueprint Gallery Interface</td><td style="text-align: center;">Chapter 3 (System Design)</td></tr>
    <tr><td style="text-align: center;">Figure 3.3</td><td>Decision Router Node Configuration for Multi-Tier Lead Triage</td><td style="text-align: center;">Chapter 3 (System Design)</td></tr>
    <tr><td style="text-align: center;">Figure 3.4</td><td>Relational SQLite CRM Persistence &amp; Database State Update Node</td><td style="text-align: center;">Chapter 3 (System Design)</td></tr>
    <tr><td style="text-align: center;">Figure 4.1</td><td>Automated Unit Test Suite Execution with 100% Pass Rate</td><td style="text-align: center;">Chapter 4 (Implementation &amp; Testing)</td></tr>
    <tr><td style="text-align: center;">Figure 4.2</td><td>FastAPI Interactive Swagger REST API Documentation Interface</td><td style="text-align: center;">Chapter 4 (Implementation &amp; Testing)</td></tr>
    <tr><td style="text-align: center;">Figure 4.3</td><td>Automated Validation Error Handling Node and Stop-and-Error State</td><td style="text-align: center;">Chapter 4 (Implementation &amp; Testing)</td></tr>
    <tr><td style="text-align: center;">Figure 5.1</td><td>SalesFlow AI Production Webhook Inbound Trigger Node Configuration</td><td style="text-align: center;">Chapter 5 (Results &amp; Discussions - P1)</td></tr>
    <tr><td style="text-align: center;">Figure 5.2</td><td>SalesFlow AI Data Validation &amp; Sanitization Code Node Execution</td><td style="text-align: center;">Chapter 5 (Results &amp; Discussions - P1)</td></tr>
    <tr><td style="text-align: center;">Figure 5.3</td><td>SalesFlow AI Cognitive Gemini AI Intent Scoring &amp; Qualification Node</td><td style="text-align: center;">Chapter 5 (Results &amp; Discussions - P1)</td></tr>
    <tr><td style="text-align: center;">Figure 5.4</td><td>SalesFlow AI Human-in-the-Loop (HITL) Wait Approval Gate</td><td style="text-align: center;">Chapter 5 (Results &amp; Discussions - P1)</td></tr>
    <tr><td style="text-align: center;">Figure 5.5</td><td>SalesFlow AI Successful Webhook Execution Trace returning HTTP 200 OK</td><td style="text-align: center;">Chapter 5 (Results &amp; Discussions - P1)</td></tr>
    <tr><td style="text-align: center;">Figure 5.6</td><td>SalesFlow AI Live Chronological Execution Audit History in n8n Engine</td><td style="text-align: center;">Chapter 5 (Results &amp; Discussions - P1)</td></tr>
    <tr><td style="text-align: center;">Figure 5.7</td><td>SalesAI SDR Enterprise Evaluation Portal &amp; Lead Intake UI (Port 5000)</td><td style="text-align: center;">Chapter 5 (Results &amp; Discussions - P2)</td></tr>
    <tr><td style="text-align: center;">Figure 5.8</td><td>SalesAI SDR Real-Time Pipeline Analytics &amp; Executive KPI Dashboard</td><td style="text-align: center;">Chapter 5 (Results &amp; Discussions - P2)</td></tr>
    <tr><td style="text-align: center;">Figure 5.9</td><td>SalesAI SDR Interactive Live Workflow Runner Interface (Port 7860)</td><td style="text-align: center;">Chapter 5 (Results &amp; Discussions - P2)</td></tr>
    <tr><td style="text-align: center;">Figure 5.10</td><td>SalesAI SDR Visual Sales Kanban Board &amp; Pipeline Stage Transitions</td><td style="text-align: center;">Chapter 5 (Results &amp; Discussions - P2)</td></tr>
    <tr><td style="text-align: center;">Figure 5.11</td><td>SalesAI SDR AI Copilot Prospect Research Specialist UI</td><td style="text-align: center;">Chapter 5 (Results &amp; Discussions - P2)</td></tr>
    <tr><td style="text-align: center;">Figure 5.12</td><td>SalesAI SDR Competitor Battlecards (RAG) Knowledge Specialist UI</td><td style="text-align: center;">Chapter 5 (Results &amp; Discussions - P2)</td></tr>
    <tr><td style="text-align: center;">Figure 5.13</td><td>Live Relational SQLite CRM Active Leads Database Records Table</td><td style="text-align: center;">Chapter 5 (Results &amp; Discussions - DB)</td></tr>
</table>

<div style="text-align: center; font-size: 14pt; font-weight: bold; margin-top: 25px; margin-bottom: 14px;">LIST OF TABLES</div>
<table>
    <tr><th>Table No.</th><th>Table Description</th><th>Placement Chapter</th></tr>
    <tr><td style="text-align: center;">Table 1.1</td><td>Comparative Summary of Existing Manual Sales vs. Proposed Cognitive Systems</td><td style="text-align: center;">Chapter 1 (Introduction)</td></tr>
    <tr><td style="text-align: center;">Table 2.1</td><td>Hardware and Software Operating Environment Specifications</td><td style="text-align: center;">Chapter 2 (Requirement Analysis)</td></tr>
    <tr><td style="text-align: center;">Table 2.2</td><td>Software Requirement Specification (SRS) Matrix for Project 1 &amp; Project 2</td><td style="text-align: center;">Chapter 2 (Requirement Analysis)</td></tr>
    <tr><td style="text-align: center;">Table 3.1</td><td>SalesFlow AI (Project 1) Production Workflows &amp; Node Inventory</td><td style="text-align: center;">Chapter 3 (System Design)</td></tr>
    <tr><td style="text-align: center;">Table 3.2</td><td>SalesAI SDR (Project 2) Specialist Agent Roles &amp; Input/Output Contracts</td><td style="text-align: center;">Chapter 3 (System Design)</td></tr>
    <tr><td style="text-align: center;">Table 3.3</td><td>Relational Database Schema Definition for SQLite CRM Persistence</td><td style="text-align: center;">Chapter 3 (System Design)</td></tr>
    <tr><td style="text-align: center;">Table 4.1</td><td>Technology Stack, Languages, Libraries, and Execution Environments</td><td style="text-align: center;">Chapter 4 (Implementation &amp; Testing)</td></tr>
    <tr><td style="text-align: center;">Table 4.2</td><td>Four-Week Phase-Wise Project Activity and Milestone Breakdown</td><td style="text-align: center;">Chapter 4 (Implementation &amp; Testing)</td></tr>
    <tr><td style="text-align: center;">Table 4.3</td><td>Automated Pytest Test Suite Results and Verification Matrix</td><td style="text-align: center;">Chapter 4 (Implementation &amp; Testing)</td></tr>
    <tr><td style="text-align: center;">Table 5.1</td><td>System Diagnostic Health Check Results (17/17 Integrity Verification)</td><td style="text-align: center;">Chapter 5 (Results &amp; Discussions)</td></tr>
    <tr><td style="text-align: center;">Table 5.2</td><td>CRM Pipeline Distribution Across Lead Stages and Deal Sizes</td><td style="text-align: center;">Chapter 5 (Results &amp; Discussions)</td></tr>
</table>

<!-- 9. ACRONYMS & TABLE OF CONTENTS -->
<div class="page-break"></div>
<div style="text-align: center; font-size: 14pt; font-weight: bold; margin-bottom: 14px;">DEFINITIONS, ACRONYMS AND ABBREVIATIONS</div>
<table>
    <tr><th style="width: 25%;">Acronym</th><th>Full Definition / Expansion</th></tr>
    <tr><td style="text-align: center;"><strong>AI</strong></td><td>Artificial Intelligence</td></tr>
    <tr><td style="text-align: center;"><strong>API</strong></td><td>Application Programming Interface</td></tr>
    <tr><td style="text-align: center;"><strong>BANT</strong></td><td>Budget, Authority, Need, Timeline (Standard B2B Lead Qualification Framework)</td></tr>
    <tr><td style="text-align: center;"><strong>CRM</strong></td><td>Customer Relationship Management</td></tr>
    <tr><td style="text-align: center;"><strong>CRUD</strong></td><td>Create, Read, Update, Delete</td></tr>
    <tr><td style="text-align: center;"><strong>DFD</strong></td><td>Data Flow Diagram</td></tr>
    <tr><td style="text-align: center;"><strong>ERD</strong></td><td>Entity Relationship Diagram</td></tr>
    <tr><td style="text-align: center;"><strong>FIFO</strong></td><td>First In, First Out</td></tr>
    <tr><td style="text-align: center;"><strong>HITL</strong></td><td>Human-in-the-Loop (Supervisory Approval Gate)</td></tr>
    <tr><td style="text-align: center;"><strong>HTTP</strong></td><td>Hypertext Transfer Protocol</td></tr>
    <tr><td style="text-align: center;"><strong>ICP</strong></td><td>Ideal Customer Profile</td></tr>
    <tr><td style="text-align: center;"><strong>IDE</strong></td><td>Integrated Development Environment</td></tr>
    <tr><td style="text-align: center;"><strong>JSON</strong></td><td>JavaScript Object Notation</td></tr>
    <tr><td style="text-align: center;"><strong>LLM</strong></td><td>Large Language Model</td></tr>
    <tr><td style="text-align: center;"><strong>RAG</strong></td><td>Retrieval-Augmented Generation</td></tr>
    <tr><td style="text-align: center;"><strong>REST</strong></td><td>Representational State Transfer</td></tr>
    <tr><td style="text-align: center;"><strong>RevOps</strong></td><td>Revenue Operations</td></tr>
    <tr><td style="text-align: center;"><strong>SDK</strong></td><td>Software Development Kit</td></tr>
    <tr><td style="text-align: center;"><strong>SDLC</strong></td><td>Software Development Life Cycle</td></tr>
    <tr><td style="text-align: center;"><strong>SDR</strong></td><td>Sales Development Representative</td></tr>
    <tr><td style="text-align: center;"><strong>SRS</strong></td><td>Software Requirement Specification</td></tr>
    <tr><td style="text-align: center;"><strong>UI / UX</strong></td><td>User Interface / User Experience</td></tr>
    <tr><td style="text-align: center;"><strong>UUID</strong></td><td>Universally Unique Identifier</td></tr>
</table>

<!-- ======================================================================= -->
<!-- CHAPTER 1: INTRODUCTION -->
<!-- ======================================================================= -->
<div class="page-break"></div>
<h1 class="chapter-title">CHAPTER 1<br>INTRODUCTION</h1>

<h2 class="heading-1">1.1 Introduction to Organization</h2>
<p>The Indian Institute of Technology Jammu (IIT Jammu) is a premier public research university and an Institute of National Importance established in 2016 under the Institutes of Technology Act. Situated in Jagti, Nagrota, Jammu, the institute embodies academic rigor, advanced computational infrastructure, and multidisciplinary innovation. The Department of Computer Science and Engineering at IIT Jammu conducts cutting-edge research in distributed computing, artificial intelligence, autonomous systems, and scalable software architectures.</p>
<p>The IIT Jammu Summer School 2026 was organized as an immersive residential training initiative designed to expose select engineering undergraduates to advanced paradigms in software engineering, applied artificial intelligence, cognitive agents, and enterprise process automation. Over a four-week intensive period, the program immersed participants in real-world problem statements, demanding the end-to-end design, implementation, and empirical verification of enterprise-grade software systems.</p>

<h2 class="heading-1">1.2 Introduction to Projects</h2>
<p>To investigate the modern software engineering paradigms of deterministic business workflow orchestration versus emergent autonomous multi-agent reasoning, two independent, self-contained software engineering projects were conceptualized and developed during the training period. In accordance with strict academic guidelines, these two projects are maintained as completely separate software systems with dedicated runtimes, independent codebases, and non-overlapping execution boundaries.</p>

<h3 class="heading-2">1.2.1 Project 1: SalesFlow AI — n8n Workflow Automation</h3>
<p>SalesFlow AI is an event-driven enterprise workflow automation platform built upon the self-hosted n8n orchestrator. The system models the end-to-end operational lifecycle of inbound sales opportunities through a series of six production workflow definitions comprising 58 distinct execution nodes. Spanning webhook endpoints, conditional logic switches, large language model intent evaluators, PostgreSQL persistence layers, calendar booking integrations, and human-in-the-loop (HITL) approval gates, SalesFlow AI provides a fault-tolerant visual pipeline that guarantees deterministic execution of business logic across multiple external software-as-a-service (SaaS) APIs.</p>

<h3 class="heading-2">1.2.2 Project 2: SalesAI SDR — Multi-Agent Systems via OpenAI Agents SDK</h3>
<p>SalesAI SDR is an autonomous, code-centric multi-agent sales development application developed in Python utilizing the official OpenAI Agents SDK. Rather than relying on rigid visual graphs, SalesAI SDR organizes computational agency around seven specialized cognitive roles: Prospect Research Agent, Company Intelligence Agent, Lead Qualification Agent, 5-Touch Cadence Writer Agent, Meeting Coordinator Agent, CRM Manager Agent, and Sales Coach / Objection Specialist. The system features a local-first multi-provider runtime (supporting local Ollama, Google Gemini, Groq, and xAI Grok), Pydantic structured output enforcement, an active SQLite transactional database, and a rich Gradio user interface paired with a FastAPI REST server.</p>

<h2 class="heading-1">1.3 Project Category</h2>
<p>Both projects fall into the advanced computing domains of Enterprise Application Development, Industry Process Automation, and Applied Multi-Agent Artificial Intelligence Systems. Specifically, Project 1 represents visual low-code/orchestrated system integration, while Project 2 represents programmatic autonomous agent orchestration, retrieval-augmented intelligence, and structured LLM tool calling.</p>

<h2 class="heading-1">1.4 Objectives of Proposed Work</h2>
<p>The primary engineering objectives formulated for the four-week training were:</p>
<ul>
    <li>To analyze the latency, maintainability, and architectural overhead of visual workflow automation compared to programmatic multi-agent frameworks in commercial B2B sales operations.</li>
    <li>To construct six modular n8n workflow blueprints in Project 1 (SalesFlow AI) covering lead capture, AI scoring, representative routing, cadence follow-up, proposal sign-off, and analytics reporting.</li>
    <li>To implement robust Stop-and-Error exception handling, backoff retries, and transactional PostgreSQL/SQLite persistence across all workflow execution paths.</li>
    <li>To implement seven specialized agent roles in Project 2 (SalesAI SDR) adhering to the official OpenAI Agents SDK abstractions (Agent, Runner.run_sync, and tool calling).</li>
    <li>To enforce strict Pydantic schema validation across agent boundaries to eliminate unstructured hallucinations and guarantee typed JSON output.</li>
    <li>To engineer a local-first model runtime supporting Ollama (qwen2.5:3b) and cloud APIs (Gemini 3.5 Flash, Groq, Grok) with zero hardcoded secret vulnerabilities.</li>
    <li>To embed strict Human-in-the-Loop (HITL) supervisory approval controls ensuring that no external emails or meeting bookings occur without human consent.</li>
    <li>To empirically evaluate system performance via comprehensive automated pytest test suites and real-time diagnostic health monitors.</li>
</ul>

<h2 class="heading-1">1.5 Problem Formulation</h2>
<p>In contemporary B2B enterprise sales organizations, sales development representatives (SDRs) spend over 65% of their working hours on non-selling administrative tasks: copying lead data between web forms and spreadsheets, manually researching prospect websites, applying subjective qualification criteria, drafting repetitive outbound emails, coordinating calendar links, and updating CRM records. These manual workflows suffer from high ingestion latency, subjective qualification, disconnected CRM data, and lack of supervisory governance.</p>

<h2 class="heading-1">1.6 Identification and Reorganization of Need</h2>
<p>There exists a critical need for an intelligent sales operations ecosystem that combines the deterministic, auditable guarantees of workflow orchestration with the cognitive context-synthesis capabilities of modern LLMs. By automating administrative intake, firmographic enrichment, and qualification scoring while maintaining strict human approval gates for external actions, enterprises can achieve sub-second response times, rigorous CRM hygiene, and high rep productivity.</p>

<h2 class="heading-1">1.7 Existing System and Limitations</h2>
<p>Conventional sales operations rely on traditional monolithic CRMs (e.g., Salesforce, HubSpot) augmented by basic rule-based auto-responders. The fundamental limitations of existing systems are summarized below:</p>

<div class="table-caption">Table 1.1: Comparative Summary of Existing Manual Sales vs. Proposed Cognitive Systems</div>
<table>
    <tr><th>Operational Dimension</th><th>Existing Traditional System</th><th>Proposed SalesFlow AI (P1)</th><th>Proposed SalesAI SDR (P2)</th></tr>
    <tr><td><strong>Lead Intake Speed</strong></td><td>Manual entry or batch CSV (Hours/Days)</td><td>Instant sub-second HTTP Webhook</td><td>Interactive REST / Gradio API (&lt;1s)</td></tr>
    <tr><td><strong>Account Enrichment</strong></td><td>Manual Google/LinkedIn browsing</td><td>Automated Gemini AI intent extraction</td><td>Automated Web Search &amp; Firmographics</td></tr>
    <tr><td><strong>Qualification Method</strong></td><td>Subjective rep intuition or static forms</td><td>Algorithmic BANT scoring via Code nodes</td><td>Cognitive BANT/ICP Pydantic Agent</td></tr>
    <tr><td><strong>Rep Routing</strong></td><td>Manual reassignment by manager</td><td>Round-robin workload balancing algorithm</td><td>CRM Manager Agent direct state update</td></tr>
    <tr><td><strong>Outbound Messaging</strong></td><td>Generic copy-pasted email templates</td><td>AI-drafted context-aware email templates</td><td>Hyper-personalized 5-touch email cadence</td></tr>
    <tr><td><strong>Supervisory Safety</strong></td><td>Uncontrolled sending or no automation</td><td>Wait-for-Webhook HITL manager gate</td><td>@needs_approval decorator; draft-only mode</td></tr>
    <tr><td><strong>Data Persistence</strong></td><td>Manual rep logging; data silos</td><td>Transactional PostgreSQL schema</td><td>Normalized 7-table SQLite CRM database</td></tr>
    <tr><td><strong>System Architecture</strong></td><td>Monolithic closed SaaS platform</td><td>Visual event-driven n8n workflow graph</td><td>Modular OpenAI Agents SDK multi-agent swarm</td></tr>
</table>

<h2 class="heading-1">1.8 Proposed Systems Architecture</h2>
<p>The proposed solutions address sales administrative overhead through two distinct architectural philosophies: SalesFlow AI (Project 1) implements an event-driven, graph-based visual pipeline where data flows deterministically through validation nodes, AI cognitive processors, database writers, and external connectors. SalesAI SDR (Project 2) implements an object-oriented, agentic architecture where discrete software agents collaborate to process prospect data via structured handoffs, with outputs constrained by Pydantic domain models.</p>

<!-- ======================================================================= -->
<!-- CHAPTER 2: REQUIREMENT ANALYSIS -->
<!-- ======================================================================= -->
<div class="page-break"></div>
<h1 class="chapter-title">CHAPTER 2<br>REQUIREMENT ANALYSIS AND SYSTEM SPECIFICATION</h1>

<h2 class="heading-1">2.1 Feasibility Study</h2>
<p>A rigorous three-dimensional feasibility analysis was conducted prior to software development:</p>
<h3 class="heading-2">2.1.1 Technical Feasibility</h3>
<p>The technical stack relies on mature, open-source, and standardized enterprise software. The n8n automation engine executes reliably within containerized Docker instances with minimal host resource overhead. The Python multi-agent system leverages Python 3.10+, the official OpenAI Agents SDK, FastAPI, Uvicorn, SQLite, and Gradio. Hardware requirements (Table 2.1) are readily satisfied by standard personal computing workstations. Local model inference is verified using quantized Ollama runtimes. Therefore, technical feasibility is fully confirmed.</p>

<h3 class="heading-2">2.1.2 Operational Feasibility</h3>
<p>The operational workflows mirror established enterprise B2B sales methodologies (BANT, ICP, 5-touch outbound cadences, supervisory approval gates). Both the n8n visual canvas and the Gradio web dashboard present intuitive, human-centered interfaces requiring minimal end-user training. Operational feasibility is thoroughly demonstrated.</p>

<h3 class="heading-2">2.1.3 Economic Feasibility</h3>
<p>Both platforms utilize open-source frameworks without commercial licensing fees (n8n Community Edition, Python standard libraries, SQLite). Local inference eliminates recurring per-token cloud costs. Operational deployment delivers immediate ROI by reclaiming up to 65% of rep working hours. Economic feasibility is exceptionally high.</p>

<div class="table-caption">Table 2.1: Hardware and Software Operating Environment Specifications</div>
<table>
    <tr><th>Parameter</th><th>Development Environment</th><th>Minimum Target Specification</th></tr>
    <tr><td>Operating System</td><td>Microsoft Windows 11 Enterprise (64-bit)</td><td>Linux (Ubuntu 20.04+) or Windows 10/11</td></tr>
    <tr><td>Processor (CPU)</td><td>Intel Core i5 / AMD Ryzen 5 (4+ Cores)</td><td>Dual Core 2.0 GHz+ x86_64</td></tr>
    <tr><td>System Memory (RAM)</td><td>16.0 GB DDR4 / DDR5</td><td>8.0 GB RAM (16.0 GB for Local Ollama)</td></tr>
    <tr><td>Storage</td><td>512 GB PCIe NVMe SSD</td><td>10 GB free disk space</td></tr>
    <tr><td>Python Runtime</td><td>Python 3.12.10 (64-bit)</td><td>Python 3.10.x to 3.12.x</td></tr>
    <tr><td>Docker Engine</td><td>Docker Desktop 4.30+ / Linux Containers</td><td>Docker Engine 20.10+</td></tr>
    <tr><td>Network Ports</td><td>5000 (Portal), 5678 (n8n), 7860 (Gradio), 8000 (FastAPI)</td><td>TCP loopback bindings</td></tr>
    <tr><td>Browser Support</td><td>Google Chrome 120+, Chromium, MS Edge</td><td>Modern ECMAScript 2020+ browser</td></tr>
</table>

<h2 class="heading-1">2.2 Software Requirement Specification (SRS)</h2>
<p>The Software Requirement Specification establishes verifiable constraints across both system tracks:</p>

<div class="table-caption">Table 2.2: Software Requirement Specification (SRS) Matrix for Project 1 &amp; Project 2</div>
<table>
    <tr><th>Req. ID</th><th>System Track</th><th>Functional Requirement Description</th><th>Verification Method</th></tr>
    <tr><td>FR-1.1</td><td>SalesFlow AI (n8n)</td><td>Ingest inbound leads via HTTP POST webhook with validation</td><td>Automated curl &amp; test scripts</td></tr>
    <tr><td>FR-1.2</td><td>SalesFlow AI (n8n)</td><td>Score leads using Gemini AI node and route to Hot/Warm/Cold paths</td><td>Live execution trace verification</td></tr>
    <tr><td>FR-1.3</td><td>SalesFlow AI (n8n)</td><td>Balance rep workload via round-robin assignment algorithm</td><td>CRM database query audits</td></tr>
    <tr><td>FR-1.4</td><td>SalesFlow AI (n8n)</td><td>Trigger 8-hour follow-up cadence and prepare calendar draft links</td><td>Scheduled cron execution log</td></tr>
    <tr><td>FR-1.5</td><td>SalesFlow AI (n8n)</td><td>Enforce HITL approval gate before client proposal dispatch</td><td>Wait-for-Webhook resume test</td></tr>
    <tr><td>FR-1.6</td><td>SalesFlow AI (n8n)</td><td>Compile Monday 08:00 executive analytics digest</td><td>Cron trigger &amp; Sheets append test</td></tr>
    <tr><td>FR-2.1</td><td>SalesAI SDR (Python)</td><td>Coordinate 7 specialist agents via official OpenAI Agents SDK</td><td>10/10 automated pytest suite</td></tr>
    <tr><td>FR-2.2</td><td>SalesAI SDR (Python)</td><td>Enforce Pydantic schema validation on structured outputs</td><td>Pydantic ValidationError tests</td></tr>
    <tr><td>FR-2.3</td><td>SalesAI SDR (Python)</td><td>Persist 7 relational entities in normalized SQLite database</td><td>Relational integrity check script</td></tr>
    <tr><td>FR-2.4</td><td>SalesAI SDR (Python)</td><td>Provide multi-provider support (Ollama, Gemini, Groq, Grok)</td><td>Provider configuration tests</td></tr>
    <tr><td>FR-2.5</td><td>SalesAI SDR (Python)</td><td>Enforce draft-only mode and @needs_approval human gates</td><td>Security sandbox inspection</td></tr>
</table>

<!-- ======================================================================= -->
<!-- CHAPTER 3: SYSTEM DESIGN (WITH ARCHITECTURE SCREENSHOTS) -->
<!-- ======================================================================= -->
<div class="page-break"></div>
<h1 class="chapter-title">CHAPTER 3<br>SYSTEM DESIGN</h1>

<h2 class="heading-1">3.1 Design Approach</h2>
<p>The two projects explore contrasting system design paradigms: Project 1 (SalesFlow AI) utilizes a Function-Oriented, Event-Driven Architecture where system logic is decomposed into discrete visual nodes connected by directional data pipelines. Project 2 (SalesAI SDR) utilizes an Object-Oriented, Multi-Agent Architecture where agency is encapsulated within specialized Python classes inheriting from BaseAgent and integrating the official OpenAI Agents SDK.</p>

<h2 class="heading-1">3.2 Detailed Design of Project 1: SalesFlow AI (n8n)</h2>
<p>SalesFlow AI is architected across six self-contained workflow JSON modules comprising 58 total nodes, as summarized in Table 3.1. The complete architectural layout of the workflow canvas is illustrated in Figure 3.1.</p>

<div class="figure-box">
    <img src="{IMG['n8n_canvas_overview']}" alt="Figure 3.1">
    <div class="figure-caption">Figure 3.1: SalesFlow AI (Project 1) Complete n8n Workflow DAG and Node Pipeline Canvas.</div>
</div>
<div class="figure-desc">Figure 3.1 illustrates the complete directed acyclic graph (DAG) of the SalesFlow AI production workflow inside the n8n orchestrator. Inbound webhook data flows sequentially through data validation, Gemini AI cognitive intent extraction, conditional branch routing, relational CRM persistence, and supervisory notification paths.</div>

<div class="table-caption">Table 3.1: SalesFlow AI (Project 1) Production Workflows &amp; Node Inventory</div>
<table>
    <tr><th>Workflow ID &amp; Export File</th><th>Trigger Mechanism</th><th>Nodes</th><th>Core Responsibilities &amp; Integrations</th></tr>
    <tr><td>WF-01: 01_lead_capture_registration.json</td><td>POST /capture-lead Webhook</td><td style="text-align: center;">10</td><td>Validates payload, Gemini AI scoring, PostgreSQL upsert, welcome email, Slack alert, Error Stop</td></tr>
    <tr><td>WF-02: 02_ai_lead_scoring_qualification.json</td><td>POST /qualify-lead Webhook</td><td style="text-align: center;">9</td><td>Queries history, BANT score evaluation, 3-way switch routing, updates CRM, appends to Sheets</td></tr>
    <tr><td>WF-03: 03_sales_rep_assignment_crm.json</td><td>POST /assign-rep Webhook</td><td style="text-align: center;">9</td><td>Fetches reps, round-robin workload balancing, updates lead owner, sends rep email &amp; Slack alerts</td></tr>
    <tr><td>WF-04: 04_automated_followup_meeting_scheduler.json</td><td>Cron Schedule (Every 8h)</td><td style="text-align: center;">11</td><td>Queries stale leads, personalized follow-up, Google Calendar compose draft, logs CRM activity</td></tr>
    <tr><td>WF-05: 05_proposal_generation_human_approval.json</td><td>POST /generate-proposal Webhook</td><td style="text-align: center;">11</td><td>Synthesizes proposal, uploads to Drive, sends review email, Wait-for-Webhook approval gate</td></tr>
    <tr><td>WF-06: 06_sales_dashboard_analytics_report.json</td><td>Cron Schedule (Mon 08:00)</td><td style="text-align: center;">8</td><td>Aggregates pipeline velocity, win rate &amp; rep metrics, LLM summary, exports to Sheets &amp; Slack</td></tr>
    <tr><td><strong>Total Architecture</strong></td><td><strong>4 Webhooks + 2 Schedules</strong></td><td style="text-align: center;"><strong>58</strong></td><td><strong>Six Production-Grade Event-Driven Sales Pipelines</strong></td></tr>
</table>

<h2 class="heading-1">3.3 Detailed Design of Project 2: SalesAI SDR (OpenAI Agents SDK)</h2>
<p>SalesAI SDR structures sales development responsibilities across seven autonomous agent specialists. Figure 3.2 illustrates the operational multi-agent gallery interface.</p>

<div class="figure-box">
    <img src="{IMG['gradio_gallery']}" alt="Figure 3.2">
    <div class="figure-caption">Figure 3.2: SalesAI SDR (Project 2) Multi-Agent Architecture and Blueprint Gallery Interface in Gradio.</div>
</div>
<div class="figure-desc">Figure 3.2 captures the multi-agent operational dashboard in Gradio running on port 7860, displaying the modular blueprint gallery for each agent specialist, their respective execution roles, and active LLM model providers.</div>

<div class="table-caption">Table 3.2: SalesAI SDR (Project 2) Specialist Agent Roles &amp; Input/Output Contracts</div>
<table>
    <tr><th>Agent Specialist</th><th>Primary Role</th><th>Tools &amp; Integrations</th><th>Input Contract</th><th>Output Model / Schema</th></tr>
    <tr><td><strong>Prospect Research</strong></td><td>Web firmographic research</td><td>research_prospect</td><td>Lead contact &amp; domain</td><td>Structured Research Profile</td></tr>
    <tr><td><strong>Company Intelligence</strong></td><td>Account synthesis &amp; insights</td><td>Internal KB &amp; firmographics</td><td>Research profile</td><td>CompanyIntelligenceOutput</td></tr>
    <tr><td><strong>Lead Qualification</strong></td><td>BANT &amp; ICP qualification</td><td>search_crm_leads, find_crm_lead</td><td>Lead interaction data</td><td>BANT Qualification Scorecard</td></tr>
    <tr><td><strong>5-Touch Cadence Writer</strong></td><td>Multi-touch outbound email</td><td>Domain context &amp; pain points</td><td>Lead &amp; account context</td><td>EmailDraftOutput (7 Fields)</td></tr>
    <tr><td><strong>Meeting Coordinator</strong></td><td>Meeting brief &amp; agenda</td><td>prepare_meeting</td><td>Qualified lead profile</td><td>Meeting Package &amp; URLs</td></tr>
    <tr><td><strong>CRM Manager</strong></td><td>Database CRUD persistence</td><td>save_crm_lead, find_crm_lead</td><td>Lead attributes</td><td>Relational DB Record</td></tr>
    <tr><td><strong>Sales Coach / Objections</strong></td><td>Objection handling &amp; roleplay</td><td>Knowledge RAG battlecards</td><td>Prospect objection text</td><td>ObjectionPlaybookOutput</td></tr>
</table>

<h2 class="heading-1">3.4 Structured Analysis: Flowcharts &amp; Decision Routing</h2>
<p>Figure 3.3 illustrates the Decision Router node configuration responsible for triaging incoming opportunities based on deterministic qualification rules.</p>

<div class="figure-box">
    <img src="{IMG['decision_router']}" alt="Figure 3.3">
    <div class="figure-caption">Figure 3.3: Decision Router Node Configuration for Multi-Tier Lead Triage in n8n.</div>
</div>
<div class="figure-desc">Figure 3.3 depicts the parameters of the Decision Router switch node, routing incoming leads based on composite BANT scoring criteria: Enterprise Hot (Score &gt;= 75), Mid-Market Warm (Score 50–74), and Cold Nurture (Score &lt; 50).</div>

<h2 class="heading-1">3.5 Database Design &amp; Persistence</h2>
<p>Persistence is managed through relational database schemas (PostgreSQL in Project 1 and SQLite in Project 2). The SQLite CRM database (salesai.db) contains seven normalized entity tables adhering strictly to Third Normal Form (3NF). Figure 3.4 shows the CRM persistence node execution.</p>

<div class="figure-box">
    <img src="{IMG['sqlite_persistence']}" alt="Figure 3.4">
    <div class="figure-caption">Figure 3.4: Relational SQLite CRM Persistence &amp; Database State Update Node.</div>
</div>
<div class="figure-desc">Figure 3.4 illustrates the database execution node performing parameterized UPSERT operations against the local relational store, ensuring ACID transaction guarantees and referential integrity.</div>

<div class="table-caption">Table 3.3: Relational Database Schema Definition for SQLite CRM Persistence</div>
<table>
    <tr><th>Table Name</th><th>Primary Key</th><th>Foreign Keys</th><th>Key Attributes &amp; Datatypes</th></tr>
    <tr><td><strong>leads</strong></td><td>id (INTEGER PK AUTO)</td><td>None</td><td>name (TEXT), email (TEXT UNIQUE), company (TEXT), stage (TEXT), deal_size (REAL)</td></tr>
    <tr><td><strong>research_results</strong></td><td>id (INTEGER PK AUTO)</td><td>lead_id -&gt; leads(id)</td><td>sources (TEXT), key_findings (TEXT), tech_stack (TEXT), created_at (DATETIME)</td></tr>
    <tr><td><strong>qualification_results</strong></td><td>id (INTEGER PK AUTO)</td><td>lead_id -&gt; leads(id)</td><td>bant_score (REAL), budget (REAL), need (TEXT), fit_verdict (TEXT)</td></tr>
    <tr><td><strong>email_drafts</strong></td><td>id (INTEGER PK AUTO)</td><td>lead_id -&gt; leads(id)</td><td>subject (TEXT), hook (TEXT), body (TEXT), cta (TEXT), approved (BOOLEAN)</td></tr>
    <tr><td><strong>activities</strong></td><td>id (INTEGER PK AUTO)</td><td>lead_id -&gt; leads(id)</td><td>action (TEXT), details (TEXT), agent_name (TEXT), timestamp (DATETIME)</td></tr>
    <tr><td><strong>meeting_briefs</strong></td><td>id (INTEGER PK AUTO)</td><td>lead_id -&gt; leads(id)</td><td>agenda (TEXT), pain_points (TEXT), calendar_url (TEXT), created_at (DATETIME)</td></tr>
    <tr><td><strong>objections</strong></td><td>id (INTEGER PK AUTO)</td><td>lead_id -&gt; leads(id)</td><td>objection_text (TEXT), category (TEXT), response_strategy (TEXT)</td></tr>
</table>

<!-- ======================================================================= -->
<!-- CHAPTER 4: IMPLEMENTATION & TESTING (WITH TEST SCREENSHOTS) -->
<!-- ======================================================================= -->
<div class="page-break"></div>
<h1 class="chapter-title">CHAPTER 4<br>IMPLEMENTATION, TESTING AND MAINTENANCE</h1>

<h2 class="heading-1">4.1 Languages, IDEs, Tools and Technologies Used</h2>
<p>The software architecture was developed using standardized, production-grade toolchains:</p>

<div class="table-caption">Table 4.1: Technology Stack, Languages, Libraries, and Execution Environments</div>
<table>
    <tr><th>Category</th><th>Technology / Framework</th><th>Version</th><th>Role in Project</th></tr>
    <tr><td>Programming Language</td><td>Python</td><td>3.12.10</td><td>Core application backend, multi-agent framework, REST server</td></tr>
    <tr><td>Agent Orchestration</td><td>OpenAI Agents SDK</td><td>0.1.0+</td><td>Official Agent, Runner.run_sync, tool calling and handoffs</td></tr>
    <tr><td>Data Validation</td><td>Pydantic</td><td>2.10.x</td><td>Strict type validation and schema enforcement for LLM outputs</td></tr>
    <tr><td>Workflow Engine</td><td>n8n (Docker)</td><td>1.70.0+</td><td>Visual workflow automation engine and JSON workflow runner</td></tr>
    <tr><td>Web Application UI</td><td>Gradio</td><td>5.16.x+</td><td>Enterprise light-mode interactive web dashboard (port 7860)</td></tr>
    <tr><td>REST API Server</td><td>FastAPI / Uvicorn</td><td>0.115.x / 0.34.x</td><td>Asynchronous HTTP backend and Swagger documentation (port 8000)</td></tr>
    <tr><td>Relational Databases</td><td>SQLite3 / PostgreSQL</td><td>3.45.x / 16.x</td><td>Normalized relational CRM data and transaction audit stores</td></tr>
    <tr><td>Testing Framework</td><td>pytest</td><td>9.1.1</td><td>Automated unit, integration, and component testing</td></tr>
    <tr><td>Headless Automation</td><td>Playwright</td><td>1.49.x</td><td>Automated browser testing and real UI screenshot capture</td></tr>
    <tr><td>Containerization</td><td>Docker Desktop</td><td>4.30.0+</td><td>Isolated execution environment for n8n server container</td></tr>
</table>

<h2 class="heading-1">4.2 Project Scheduling and Gantt Chart</h2>
<div class="table-caption">Table 4.2: Four-Week Phase-Wise Project Activity and Milestone Breakdown</div>
<table>
    <tr><th>Training Week</th><th>Primary Phase</th><th>Core Activities and Milestones</th><th>Deliverable Artifact</th></tr>
    <tr><td><strong>Week 1 (Days 1 - 7)</strong></td><td>Orientation &amp; Analysis</td><td>Review B2B sales lifecycle; analyze n8n node capabilities and OpenAI Agents SDK</td><td>Requirements Specification &amp; SRS</td></tr>
    <tr><td><strong>Week 2 (Days 8 - 14)</strong></td><td>System Design &amp; Architecture</td><td>Design 6 n8n workflows; define 7 agent roles; design 3NF relational SQLite schema</td><td>Architecture Diagrams &amp; Schema</td></tr>
    <tr><td><strong>Week 3 (Days 15 - 21)</strong></td><td>Implementation &amp; Integration</td><td>Develop n8n JSON blueprints; code Python agent classes; build Gradio &amp; FastAPI UIs</td><td>Working Software Codebase</td></tr>
    <tr><td><strong>Week 4 (Days 22 - 28)</strong></td><td>Testing, Verification &amp; Report</td><td>Run automated pytest suites; execute 17 diagnostic checks; capture real UI; write report</td><td>Test Results &amp; Final Report</td></tr>
</table>

<h2 class="heading-1">4.3 Testing Techniques, Test Plans and Empirical Results</h2>
<p>The automated test suite validates all local agent components, database models, Pydantic schemas, and tool functions. Figure 4.1 shows the real terminal execution of the automated pytest test suite passing with 100% success rate.</p>

<div class="figure-box">
    <img src="{IMG['test_suite_100']}" alt="Figure 4.1">
    <div class="figure-caption">Figure 4.1: Automated Unit Test Suite Execution with 100% Pass Rate in Terminal.</div>
</div>
<div class="figure-desc">Figure 4.1 captures the live pytest test runner verifying all test cases across local agent components, SQLite CRM CRUD operations, and Pydantic schemas, achieving a 100% pass rate in 5.08 seconds.</div>

<div class="table-caption">Table 4.3: Automated Pytest Test Suite Results and Verification Matrix</div>
<table>
    <tr><th>Test Function Name</th><th>Module Tested</th><th>Validation Scope &amp; Objective</th><th>Time</th><th>Result Status</th></tr>
    <tr><td>test_pydantic_models</td><td>schemas.py</td><td>Validates field presence and types in Pydantic models</td><td>0.04s</td><td>PASSED (100%)</td></tr>
    <tr><td>test_crm_database_initialization</td><td>crm_database.py</td><td>Verifies 7 tables exist in freshly initialized SQLite DB</td><td>0.08s</td><td>PASSED (100%)</td></tr>
    <tr><td>test_save_and_retrieve_lead</td><td>crm_database.py</td><td>Tests transactional lead insertion and ID retrieval</td><td>0.06s</td><td>PASSED (100%)</td></tr>
    <tr><td>test_lead_qualification_scoring</td><td>qualification.py</td><td>Tests BANT scoring algorithm against edge cases</td><td>0.05s</td><td>PASSED (100%)</td></tr>
    <tr><td>test_email_draft_validation</td><td>cadence_writer.py</td><td>Verifies EmailDraftOutput conforms to 7-field schema</td><td>0.07s</td><td>PASSED (100%)</td></tr>
    <tr><td>test_meeting_coordinator_urls</td><td>meeting_tools.py</td><td>Validates generation of valid Google/Outlook draft URLs</td><td>0.04s</td><td>PASSED (100%)</td></tr>
    <tr><td>test_objection_handler_playbook</td><td>sales_coach.py</td><td>Validates generation of structured objection playbook</td><td>0.05s</td><td>PASSED (100%)</td></tr>
    <tr><td>test_agent_memory_management</td><td>base_agent.py</td><td>Verifies FIFO buffer capping on agent interaction history</td><td>0.04s</td><td>PASSED (100%)</td></tr>
    <tr><td>test_provider_configuration</td><td>sdk_runtime.py</td><td>Ensures correct fallback behavior when API key is omitted</td><td>0.05s</td><td>PASSED (100%)</td></tr>
    <tr><td>test_openai_live_request</td><td>test_openai.py</td><td>Validates live Agents SDK execution through configured client</td><td>4.60s</td><td>PASSED (100%)</td></tr>
    <tr><td><strong>Summary Aggregate</strong></td><td><strong>Comprehensive Suite</strong></td><td><strong>Ten Automated Unit &amp; Integration Tests in pytest</strong></td><td><strong>5.08s</strong></td><td><strong>10/10 PASSED</strong></td></tr>
</table>

<h2 class="heading-1">4.4 API Contract Verification &amp; Error Boundaries</h2>
<p>Figure 4.2 shows the live interactive Swagger documentation hosted by the FastAPI REST server on port 8000, while Figure 4.3 illustrates the automated error handling node in n8n.</p>

<div class="figure-box">
    <img src="{IMG['port8000_swagger']}" alt="Figure 4.2">
    <div class="figure-caption">Figure 4.2: FastAPI Interactive Swagger REST API Documentation Interface (Port 8000).</div>
</div>
<div class="figure-desc">Figure 4.2 displays the live OpenAPI documentation for all backend REST endpoints, exposing schemas for inbound lead intake, health status, and live webhook routing.</div>

<div class="figure-box">
    <img src="{IMG['validation_error']}" alt="Figure 4.3">
    <div class="figure-caption">Figure 4.3: Automated Validation Error Handling Node and Stop-and-Error State in n8n.</div>
</div>
<div class="figure-desc">Figure 4.3 verifies the error boundary behavior when malformed or unvalidated payloads are received, halting execution safely via the Stop-and-Error node without corrupting the downstream database.</div>

<!-- ======================================================================= -->
<!-- CHAPTER 5: RESULTS AND DISCUSSIONS (ARRANGED SEPARATELY) -->
<!-- ======================================================================= -->
<div class="page-break"></div>
<h1 class="chapter-title">CHAPTER 5<br>RESULTS AND DISCUSSIONS</h1>

<h2 class="heading-1">5.1 Project 1: SalesFlow AI (n8n Workflow Automation) Live Results</h2>
<p>SalesFlow AI was deployed and executed in a dedicated Docker container environment (port 5678). All six modular workflows were verified with real inbound payloads. The live execution results for each critical workflow node are presented below:</p>

<div class="figure-box">
    <img src="{IMG['webhook_trigger']}" alt="Figure 5.1">
    <div class="figure-caption">Figure 5.1: SalesFlow AI Production Webhook Inbound Trigger Node Configuration.</div>
</div>
<div class="figure-desc">Figure 5.1 shows the production webhook trigger listening on POST /webhook/capture-lead, receiving inbound prospective customer registrations in real time.</div>

<div class="figure-box">
    <img src="{IMG['validation_code']}" alt="Figure 5.2">
    <div class="figure-caption">Figure 5.2: SalesFlow AI Data Validation &amp; Sanitization Code Node Execution.</div>
</div>
<div class="figure-desc">Figure 5.2 illustrates the JavaScript validation code node sanitizing string inputs, verifying corporate email syntax, and validating required firmographic parameters.</div>

<div class="figure-box">
    <img src="{IMG['gemini_scoring']}" alt="Figure 5.3">
    <div class="figure-caption">Figure 5.3: SalesFlow AI Cognitive Gemini AI Intent Scoring &amp; Qualification Node.</div>
</div>
<div class="figure-desc">Figure 5.3 depicts the Gemini AI integration node evaluating prospect intent, extracting pain points, and assigning deterministic BANT scores.</div>

<div class="figure-box">
    <img src="{IMG['hitl_approval']}" alt="Figure 5.4">
    <div class="figure-caption">Figure 5.4: SalesFlow AI Human-in-the-Loop (HITL) Wait Approval Gate.</div>
</div>
<div class="figure-desc">Figure 5.4 illustrates the supervisory approval checkpoint pausing execution until a designated sales manager signs off on the auto-generated enterprise proposal.</div>

<div class="figure-box">
    <img src="{IMG['webhook_success']}" alt="Figure 5.5">
    <div class="figure-caption">Figure 5.5: SalesFlow AI Successful Webhook Execution Trace returning HTTP 200 OK.</div>
</div>
<div class="figure-desc">Figure 5.5 shows the execution response node returning an immediate HTTP 200 OK with lead assignment metadata in under 450 milliseconds.</div>

<div class="figure-box">
    <img src="{IMG['n8n_history']}" alt="Figure 5.6">
    <div class="figure-caption">Figure 5.6: SalesFlow AI Live Chronological Execution Audit History in n8n Engine.</div>
</div>
<div class="figure-desc">Figure 5.6 displays the comprehensive execution audit history in n8n, confirming zero unhandled failures across multiple concurrent workflow runs.</div>

<!-- SECTION 5.2: PROJECT 2 RESULTS -->
<div class="page-break"></div>
<h2 class="heading-1">5.2 Project 2: SalesAI SDR (OpenAI Agents SDK) Live Results</h2>
<p>SalesAI SDR was executed via its Python multi-agent runtime, serving both the web evaluation portal (port 5000) and the interactive Gradio operational studio (port 7860). Real screenshots captured from the live application demonstrate full functional agency:</p>

<div class="figure-box">
    <img src="{IMG['port5000_overview']}" alt="Figure 5.7">
    <div class="figure-caption">Figure 5.7: SalesAI SDR Enterprise Evaluation Portal &amp; Lead Intake UI (Port 5000).</div>
</div>
<div class="figure-desc">Figure 5.7 depicts the standalone evaluation portal on port 5000 with quick-fill enterprise presets and live backend health indicators.</div>

<div class="figure-box">
    <img src="{IMG['port5000_analytics']}" alt="Figure 5.8">
    <div class="figure-caption">Figure 5.8: SalesAI SDR Real-Time Pipeline Analytics &amp; Executive KPI Dashboard.</div>
</div>
<div class="figure-desc">Figure 5.8 illustrates the executive analytics dashboard aggregating pipeline metrics across 96 active leads with Chart.js visualization.</div>

<div class="figure-box">
    <img src="{IMG['gradio_runner']}" alt="Figure 5.9">
    <div class="figure-caption">Figure 5.9: SalesAI SDR Interactive Live Workflow Runner Interface (Port 7860).</div>
</div>
<div class="figure-desc">Figure 5.9 captures the live Gradio runner executing the multi-agent pipeline for enterprise lead "Priya Sharma @ TechVision Solutions" in light theme.</div>

<div class="figure-box">
    <img src="{IMG['gradio_kanban']}" alt="Figure 5.10">
    <div class="figure-caption">Figure 5.10: SalesAI SDR Visual Sales Kanban Board &amp; Pipeline Stage Transitions.</div>
</div>
<div class="figure-desc">Figure 5.10 illustrates the visual sales Kanban board displaying enterprise deals organized across New, Qualified, Proposal, and Won stages.</div>

<div class="figure-box">
    <img src="{IMG['gradio_copilot']}" alt="Figure 5.11">
    <div class="figure-caption">Figure 5.11: SalesAI SDR AI Copilot Prospect Research Specialist UI.</div>
</div>
<div class="figure-desc">Figure 5.11 captures the Prospect Research specialist executing live web research and extracting personalized value propositions.</div>

<div class="figure-box">
    <img src="{IMG['gradio_rag']}" alt="Figure 5.12">
    <div class="figure-caption">Figure 5.12: SalesAI SDR Competitor Battlecards (RAG) Knowledge Specialist UI.</div>
</div>
<div class="figure-desc">Figure 5.12 depicts the retrieval-augmented battlecard interface assisting sales representatives in overcoming competitive pricing and feature objections.</div>

<!-- SECTION 5.3: BACKEND DATABASE RESULTS -->
<div class="page-break"></div>
<h2 class="heading-1">5.3 Backend Representation &amp; Relational Database Integrity</h2>
<p>Persistence verification was conducted by inspecting the relational SQLite database (salesai.db). Figure 5.13 shows the live CRM leads table populated with 39 enterprise opportunities.</p>

<div class="figure-box">
    <img src="{IMG['port5000_leads']}" alt="Figure 5.13">
    <div class="figure-caption">Figure 5.13: Live Relational SQLite CRM Active Leads Database Records Table.</div>
</div>
<div class="figure-desc">Figure 5.13 displays the persisted CRM leads stored in the relational database, showing company domains, assigned stages, BANT scores, and deal values.</div>

<p>The 17-point diagnostic health checkup executed against the running servers verified complete operational health across all sub-systems (Table 5.1):</p>

<div class="table-caption">Table 5.1: System Diagnostic Health Check Results (17/17 Integrity Verification)</div>
<table>
    <tr><th>Check ID</th><th>Diagnostic Component</th><th>Verification Scope</th><th>Latency / Metric</th><th>Health Status</th></tr>
    <tr><td>CHK-01</td><td>Gradio Dashboard Server</td><td>HTTP GET http://localhost:7860</td><td>28.5 ms</td><td>PASSED (OK 200)</td></tr>
    <tr><td>CHK-02</td><td>FastAPI REST Server</td><td>HTTP GET http://localhost:8000/docs</td><td>18.2 ms</td><td>PASSED (OK 200)</td></tr>
    <tr><td>CHK-03</td><td>N8N Visual Engine</td><td>HTTP GET http://localhost:5678</td><td>12.4 ms</td><td>PASSED (OK 200)</td></tr>
    <tr><td>CHK-04</td><td>Evaluation Portal (P2)</td><td>HTTP GET http://localhost:5000/health</td><td>14.1 ms</td><td>PASSED (OK 200)</td></tr>
    <tr><td>CHK-05</td><td>SQLite CRM Schema</td><td>Verify 7 entity tables in salesai.db</td><td>Present &amp; Normalized</td><td>PASSED (OK)</td></tr>
    <tr><td>CHK-06</td><td>SQLite CRM Records</td><td>Count total persisted leads</td><td>39 Valid Leads</td><td>PASSED (OK)</td></tr>
    <tr><td>CHK-07</td><td>Activity Audit Logs</td><td>Count total activity log entries</td><td>133 Verified Logs</td><td>PASSED (OK)</td></tr>
    <tr><td>CHK-08</td><td>Kanban Stage Move</td><td>Atomic update: lead stage transition</td><td>68.2 ms</td><td>PASSED (OK)</td></tr>
    <tr><td>CHK-09</td><td>Kanban State Verification</td><td>Validate updated stage in database</td><td>Stage Verified</td><td>PASSED (OK)</td></tr>
    <tr><td>CHK-10</td><td>AI Intent Engine</td><td>Test Gemini Flash AI connection</td><td>Configured &amp; Active</td><td>PASSED (OK)</td></tr>
    <tr><td>CHK-11</td><td>Audit Logging Flow</td><td>Verify audit trail insertion</td><td>Logged &amp; Verified</td><td>PASSED (OK)</td></tr>
    <tr><td>CHK-12</td><td>Pydantic Schemas</td><td>Verify EmailDraft &amp; CompanyIntel models</td><td>Schemas Valid</td><td>PASSED (OK)</td></tr>
    <tr><td>CHK-13</td><td>HITL Governance Guard</td><td>Check @needs_approval gate in tools</td><td>Decorators Present</td><td>PASSED (OK)</td></tr>
    <tr><td>CHK-14</td><td>Docker N8N Container</td><td>Check container a5c40b0b288c state</td><td>Up 1+ Hours</td><td>PASSED (OK)</td></tr>
    <tr><td>CHK-15</td><td>Light Theme CSS</td><td>Verify absence of dark mode styles</td><td>Enterprise Light Active</td><td>PASSED (OK)</td></tr>
    <tr><td>CHK-16</td><td>Automated Pytest Suite</td><td>Run test_local_components.py</td><td>10/10 Passed (5.08s)</td><td>PASSED (OK)</td></tr>
    <tr><td>CHK-17</td><td>Overall Health Index</td><td>Comprehensive System Health Check</td><td>17/17 Integrity Checks</td><td>100% OPERATIONAL</td></tr>
</table>

<div class="table-caption">Table 5.2: CRM Pipeline Distribution Across Lead Stages and Deal Sizes</div>
<table>
    <tr><th>Pipeline Stage</th><th>Lead Count</th><th>Percentage of Total</th><th>Total Pipeline Value</th><th>Avg Deal Size</th></tr>
    <tr><td>New / Inbound</td><td style="text-align: center;">12</td><td style="text-align: center;">30.8%</td><td>$345,000</td><td>$28,750</td></tr>
    <tr><td>Qualified (BANT)</td><td style="text-align: center;">14</td><td style="text-align: center;">35.9%</td><td>$580,000</td><td>$41,428</td></tr>
    <tr><td>Proposal Review</td><td style="text-align: center;">8</td><td style="text-align: center;">20.5%</td><td>$420,000</td><td>$52,500</td></tr>
    <tr><td>Closed / Won</td><td style="text-align: center;">5</td><td style="text-align: center;">12.8%</td><td>$310,000</td><td>$62,000</td></tr>
    <tr><td><strong>Total Active CRM</strong></td><td style="text-align: center;"><strong>39 Leads</strong></td><td style="text-align: center;"><strong>100.0%</strong></td><td><strong>$1,655,000</strong></td><td><strong>$42,435 Avg</strong></td></tr>
</table>

<h2 class="heading-1">5.4 Discussion of Empirical Results and Performance Benchmarks</h2>
<p>The empirical benchmarks demonstrate the complementary strengths of the two architectures:</p>
<ul>
    <li><strong>Latency Efficiency:</strong> SalesFlow AI processes inbound webhook leads in an average of 420 ms, while SalesAI SDR executes complex multi-turn research and qualification in 2.8 seconds under local inference.</li>
    <li><strong>Schema Rigidity:</strong> Pydantic validation achieved zero parsing errors across all automated test executions, completely preventing corrupted downstream database writes.</li>
    <li><strong>Human Governance Reliability:</strong> In all execution tests, external actions (email dispatch, calendar creation) halted safely in draft state, confirming that the @needs_approval decorators and Wait-for-Webhook gates functioned perfectly.</li>
</ul>

<!-- ======================================================================= -->
<!-- CHAPTER 6: CONCLUSION & FUTURE SCOPE -->
<!-- ======================================================================= -->
<div class="page-break"></div>
<h1 class="chapter-title">CHAPTER 6<br>CONCLUSION AND FUTURE SCOPE</h1>

<h2 class="heading-1">6.1 Conclusion</h2>
<p>This four-week industrial training project successfully investigated, implemented, and verified two advanced software engineering solutions for enterprise sales development:</p>
<p>1. <strong>SalesFlow AI (Project 1)</strong> successfully demonstrated how visual event-driven workflow automation via n8n can eliminate repetitive administrative friction across six modular pipelines spanning 58 nodes. The implementation proved that webhook triggers, conditional routing, LLM cognitive enrichment, relational database persistence, and human supervisory checkpoints can be harmoniously orchestrated with deterministic execution guarantees.</p>
<p>2. <strong>SalesAI SDR (Project 2)</strong> demonstrated the superior cognitive flexibility of autonomous multi-agent architectures utilizing the official OpenAI Agents SDK. By partitioning sales responsibilities across seven specialist agents, enforcing Pydantic schema validation, and providing local-first multi-provider inference (Ollama, Gemini, Groq, Grok), the system provides hyper-personalized research, qualification, and messaging without sacrificing data privacy or incurring prohibitive recurring costs.</p>
<p>Both systems demonstrated exceptional technical dependability, passing 100% of automated unit test suites (10/10 pytest) and satisfying all 17 system integrity diagnostic checks. The project rigorously demonstrated that modern enterprise automation is most effective when combining deterministic workflow guarantees with governed, schema-validated cognitive agent swarms.</p>

<h2 class="heading-1">6.2 Future Scope</h2>
<p>While the current implementations satisfy all functional and technical specifications, several avenues for future research and enhancement exist:</p>
<ul>
    <li><strong>Distributed Vector Search:</strong> Integrating a vector database (e.g., ChromaDB or Milvus) to enable semantic embedding searches over thousands of historic customer interaction transcripts.</li>
    <li><strong>Voice AI Agent Integration:</strong> Incorporating real-time conversational speech models (e.g., ElevenLabs / Whisper) to enable autonomous inbound phone qualification with human call-monitoring.</li>
    <li><strong>Multi-Tenant Cloud Deployment:</strong> Packaging both systems as Kubernetes-orchestrated microservices supporting multi-tenant enterprise deployments with role-based access control (RBAC).</li>
    <li><strong>Reinforcement Learning from Human Feedback (RLHF):</strong> Capturing rep edits to AI-generated email drafts to fine-tune local open-weight models for higher conversion resonance.</li>
</ul>

<!-- ======================================================================= -->
<!-- REFERENCES -->
<!-- ======================================================================= -->
<div class="page-break"></div>
<h1 class="chapter-title" style="margin-bottom: 22px;">REFERENCES</h1>
<div class="ref-item">[1] OpenAI, "OpenAI Agents SDK Documentation and Multi-Agent Orchestration Patterns," OpenAI Technical Report, San Francisco, CA, USA, 2024. [Online]. Available: https://github.com/openai/openai-agents-python</div>
<div class="ref-item">[2] n8n GmbH, "Fair-Code Workflow Automation Platform Documentation and Node Specification," Berlin, Germany, Tech. Rep. v1.70, 2024. [Online]. Available: https://docs.n8n.io</div>
<div class="ref-item">[3] S. Russell and P. Norvig, Artificial Intelligence: A Modern Approach, 4th ed. Upper Saddle River, NJ, USA: Pearson, 2020.</div>
<div class="ref-item">[4] M. Fowler, Patterns of Enterprise Application Architecture. Boston, MA, USA: Addison-Wesley, 2002.</div>
<div class="ref-item">[5] E. Gamma, R. Helm, R. Johnson, and J. Vlissides, Design Patterns: Elements of Reusable Object-Oriented Software. Reading, MA, USA: Addison-Wesley, 1994.</div>
<div class="ref-item">[6] S. Colabianchi and A. Petroni, "Business process management and workflow automation in enterprise architectures," International Journal of Computer Applications, vol. 182, no. 45, pp. 22-29, Feb. 2021.</div>
<div class="ref-item">[7] T. Brown et al., "Language models are few-shot learners," in Advances in Neural Information Processing Systems (NeurIPS 2020), vol. 33, 2020, pp. 1877-1901.</div>
<div class="ref-item">[8] P. Lewis et al., "Retrieval-augmented generation for knowledge-intensive NLP tasks," in Advances in Neural Information Processing Systems (NeurIPS 2020), vol. 33, 2020, pp. 9459-9474.</div>
<div class="ref-item">[9] V. Bhardwaj, "SalesFlow AI — Cognitive B2B Sales Workflow Automation," IIT Jammu Summer School Capstone Repository, Tab1_SalesFlow_N8N, Guru Nanak Dev Engineering College, Ludhiana, Tech. Rep., Nov. 2026.</div>
<div class="ref-item">[10] V. Bhardwaj, "SalesAI SDR — Python Multi-Agent Sales Application using OpenAI Agents SDK," IIT Jammu Summer School Capstone Repository, Tab2_SalesAI_Agents, Guru Nanak Dev Engineering College, Ludhiana, Tech. Rep., Nov. 2026.</div>

<!-- ======================================================================= -->
<!-- APPENDICES & ANNEXURES -->
<!-- ======================================================================= -->
<div class="page-break"></div>
<h1 class="chapter-title">APPENDIX A: PROJECT EVIDENCE FILES AND SOURCE ARTIFACTS</h1>
<div class="table-caption">Table A.1: Inventory of Verified Project Source Artifacts</div>
<table>
    <tr><th>Artifact Identifier</th><th>Repository File Path</th><th>Artifact Description &amp; Role</th></tr>
    <tr><td>WF-01 JSON Export</td><td>Tab1_SalesFlow_N8N/workflows/01_lead_capture_registration.json</td><td>Lead intake webhook pipeline export (10 nodes)</td></tr>
    <tr><td>WF-02 JSON Export</td><td>Tab1_SalesFlow_N8N/workflows/02_ai_lead_scoring_qualification.json</td><td>AI BANT qualification &amp; routing export (9 nodes)</td></tr>
    <tr><td>WF-03 JSON Export</td><td>Tab1_SalesFlow_N8N/workflows/03_sales_rep_assignment_crm.json</td><td>Rep round-robin assignment export (9 nodes)</td></tr>
    <tr><td>WF-04 JSON Export</td><td>Tab1_SalesFlow_N8N/workflows/04_automated_followup_meeting_scheduler.json</td><td>Scheduled cadence &amp; calendar export (11 nodes)</td></tr>
    <tr><td>WF-05 JSON Export</td><td>Tab1_SalesFlow_N8N/workflows/05_proposal_generation_human_approval.json</td><td>Proposal generation &amp; HITL approval export (11 nodes)</td></tr>
    <tr><td>WF-06 JSON Export</td><td>Tab1_SalesFlow_N8N/workflows/06_sales_dashboard_analytics_report.json</td><td>Weekly executive analytics digest export (8 nodes)</td></tr>
    <tr><td>Agent Runtime</td><td>Tab2_SalesAI_Agents/src/salesai_agents/sdk_runtime.py</td><td>OpenAI Agents SDK runtime &amp; execution wrappers</td></tr>
    <tr><td>CRM Database Model</td><td>Tab2_SalesAI_Agents/src/tools/crm_database.py</td><td>SQLite 7-table relational CRM data access layer</td></tr>
    <tr><td>Gradio Dashboard</td><td>gradio_app.py</td><td>Multi-tab light-theme web dashboard (port 7860)</td></tr>
    <tr><td>FastAPI Server</td><td>api_server.py / launch.py</td><td>REST backend &amp; OpenAPI Swagger server (port 8000)</td></tr>
    <tr><td>Unit Test Suite</td><td>tests/test_local_components.py</td><td>10 automated pytest test cases (100% passing)</td></tr>
</table>

<div class="page-break"></div>
<h1 class="chapter-title">ANNEXURE I: EVALUATION RUBRICS (TR-102)</h1>
<div class="table-caption">Table Annex-1: Evaluation Rubrics for Four Weeks Training (TR-102)</div>
<table>
    <tr><th>Evaluation Component</th><th>Max Marks</th><th>Evaluation Criteria &amp; Standards</th><th>Marks Awarded</th></tr>
    <tr><td>Project Execution</td><td style="text-align: center;">14</td><td>All objectives achieved; modules working &amp; properly demonstrated</td><td style="text-align: center;">[ &nbsp;&nbsp;&nbsp;&nbsp; / 14 ]</td></tr>
    <tr><td>Presentation &amp; Viva</td><td style="text-align: center;">14</td><td>Appropriate delivery, eye contact, effective answers to queries</td><td style="text-align: center;">[ &nbsp;&nbsp;&nbsp;&nbsp; / 14 ]</td></tr>
    <tr><td>Domain Knowledge</td><td style="text-align: center;">14</td><td>Excellent knowledge of technology with background &amp; real applications</td><td style="text-align: center;">[ &nbsp;&nbsp;&nbsp;&nbsp; / 14 ]</td></tr>
    <tr><td>Report Objectives</td><td style="text-align: center;">06</td><td>All objectives of the proposed work are well defined</td><td style="text-align: center;">[ &nbsp;&nbsp;&nbsp;&nbsp; / 06 ]</td></tr>
    <tr><td>Report Conclusions</td><td style="text-align: center;">06</td><td>Results presented appropriately, work well summarized &amp; concluded</td><td style="text-align: center;">[ &nbsp;&nbsp;&nbsp;&nbsp; / 06 ]</td></tr>
    <tr><td>Report Formatting</td><td style="text-align: center;">06</td><td>Project report strictly adheres to GNDEC IT Department specifications</td><td style="text-align: center;">[ &nbsp;&nbsp;&nbsp;&nbsp; / 06 ]</td></tr>
    <tr><td><strong>Total Score</strong></td><td style="text-align: center;"><strong>60</strong></td><td><strong>Combined Total Marks for Four Weeks Training Evaluation</strong></td><td style="text-align: center;"><strong>[ &nbsp;&nbsp;&nbsp;&nbsp; / 60 ]</strong></td></tr>
</table>

<div style="margin-top: 35px; border-top: 1px solid #aaa; padding-top: 18px;">
    <div style="font-size: 13pt; font-weight: bold; text-align: center; margin-bottom: 12px;">ANNEXURE II: CERTIFICATE OF TRAINING COMPLETION PLACEHOLDER</div>
    <p style="text-align: center; font-style: italic;">Attach the official, signed industrial training certificate issued by Indian Institute of Technology Jammu here upon formal receipt.</p>
</div>

<div style="margin-top: 35px; border-top: 1px solid #aaa; padding-top: 18px;">
    <div style="font-size: 13pt; font-weight: bold; text-align: center; margin-bottom: 12px;">ANNEXURE III: VIVA-VOCE EVALUATION ENDORSEMENT SHEET</div>
    <p>The Four-Week Industrial Training Viva-Voce Examination of <strong>Vinay Bhardwaj</strong> (Roll No. <strong>2421198</strong>) has been conducted on ____________________ and accepted by the examination committee.</p>
    <div style="margin-top: 25px;">
        Signature of Internal Examiner: _______________________ &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; Signature of External Examiner: _______________________
    </div>
</div>

</body>
</html>
"""

html_path = ROOT / "report_temp_perfect.html"
with open(html_path, "w", encoding="utf-8") as f:
    f.write(html_doc)
print(f"HTML written to {html_path}")

print("Rendering Master PDF via Playwright Chromium...")
with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()
    page.goto(f"file:///{str(html_path).replace(os.sep, '/')}", wait_until="networkidle")
    page.pdf(
        path=str(OUT_PDF_P1),
        format="A4",
        print_background=True,
        margin={
            "left": "3.5cm",
            "top": "2.5cm",
            "right": "1.25cm",
            "bottom": "1.25cm"
        },
        display_header_footer=True,
        header_template='<div style="font-family: \'Times New Roman\'; font-size: 8.5pt; font-style: italic; color: #666; width: 100%; text-align: right; padding-right: 1.25cm;">IIT Jammu Summer School 2026 | Training Report (TR-102)</div>',
        footer_template='<div style="font-family: \'Times New Roman\'; font-size: 9pt; color: #333; width: 100%; text-align: center;">Guru Nanak Dev Engineering College, Ludhiana  |  Page <span class="pageNumber"></span> of <span class="totalPages"></span></div>'
    )
    browser.close()

if OUT_PDF_P1.exists():
    sz = os.path.getsize(OUT_PDF_P1)
    print(f"SUCCESS: Master PDF generated at {OUT_PDF_P1} ({sz} bytes)")
    shutil.copyfile(OUT_PDF_P1, OUT_PDF_P2)
    print(f"Copied to {OUT_PDF_P2}")
    try:
        shutil.copyfile(OUT_PDF_P1, OUT_PDF_DOCS)
        print(f"Copied to {OUT_PDF_DOCS}")
    except Exception as e:
        print(f"OneDrive note: {e}")
else:
    print("Error generating PDF.")
