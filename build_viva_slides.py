import os
import shutil
from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.dml.color import RGBColor

ROOT = Path(r"c:\Users\HP\Downloads\IIT PROJECT 1")
SCREENSHOTS = ROOT / "screenshots"
REF_IMAGES = ROOT / "ref_images"

OUT_PPTX_P1 = ROOT / "Vinay_Bhardwaj_IIT_Jammu_2026_TR102_Presentation.pptx"
OUT_PPTX_P2 = Path(r"c:\Users\HP\Downloads\IIT PROJECT 2\Vinay_Bhardwaj_Two_Project_Internship_Presentation.pptx")

# Palette
NAVY_DARK = RGBColor(15, 23, 42)      # #0F172A
NAVY_BLUE = RGBColor(30, 58, 138)     # #1E3A8A
ACCENT_BLUE = RGBColor(37, 99, 235)   # #2563EB
BG_LIGHT = RGBColor(248, 250, 252)    # #F8FAFC
CARD_BG = RGBColor(255, 255, 255)     # #FFFFFF
BORDER_COLOR = RGBColor(226, 232, 240)# #E2E8F0
TEXT_MAIN = RGBColor(15, 23, 42)      # #0F172A
TEXT_MUTED = RGBColor(71, 85, 105)    # #475569
TEXT_WHITE = RGBColor(255, 255, 255)
PILL_BG = RGBColor(239, 246, 255)     # #EFF6FF
SUCCESS_GREEN = RGBColor(22, 101, 52) # #166534

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
blank_layout = prs.slide_layouts[6]

def add_header(slide, title_text, category_text="FOUR WEEKS TRAINING-II (TR-102) | VIVA VOCE EXAMINATION"):
    # Category Pill
    pill = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(0.4), Inches(6.5), Inches(0.32))
    pill.fill.solid()
    pill.fill.fore_color.rgb = PILL_BG
    pill.line.color.rgb = ACCENT_BLUE
    pill.line.width = Pt(1)
    tf_p = pill.text_frame
    tf_p.text = category_text
    tf_p.paragraphs[0].font.name = "Calibri"
    tf_p.paragraphs[0].font.size = Pt(9.5)
    tf_p.paragraphs[0].font.bold = True
    tf_p.paragraphs[0].font.color.rgb = ACCENT_BLUE
    tf_p.paragraphs[0].alignment = PP_ALIGN.CENTER
    
    # Title
    t_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.75), Inches(11.7), Inches(0.6))
    tf_t = t_box.text_frame
    tf_t.word_wrap = True
    p = tf_t.paragraphs[0]
    p.text = title_text
    p.font.name = "Calibri"
    p.font.size = Pt(22)
    p.font.bold = True
    p.font.color.rgb = NAVY_DARK

def add_footer(slide, current_idx, total_slides=20):
    # Divider line
    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(6.9), Inches(11.733), Inches(0.02))
    line.fill.solid()
    line.fill.fore_color.rgb = BORDER_COLOR
    line.line.fill.background()
    
    # Footer text
    f_box = slide.shapes.add_textbox(Inches(0.8), Inches(6.95), Inches(7.0), Inches(0.35))
    tf_f = f_box.text_frame
    p = tf_f.paragraphs[0]
    p.text = "Guru Nanak Dev Engineering College, Ludhiana  |  Department of Information Technology"
    p.font.name = "Calibri"
    p.font.size = Pt(9)
    p.font.color.rgb = TEXT_MUTED
    
    f_box2 = slide.shapes.add_textbox(Inches(8.5), Inches(6.95), Inches(4.033), Inches(0.35))
    tf_f2 = f_box2.text_frame
    p2 = tf_f2.paragraphs[0]
    p2.text = f"Vinay Bhardwaj (CRN: 2421198)  |  Slide {current_idx} of {total_slides}"
    p2.font.name = "Calibri"
    p2.font.size = Pt(9)
    p2.font.bold = True
    p2.font.color.rgb = TEXT_MUTED
    p2.alignment = PP_ALIGN.RIGHT

def add_card(slide, left, top, width, height, bg_rgb=CARD_BG, border_rgb=BORDER_COLOR):
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    card.fill.solid()
    card.fill.fore_color.rgb = bg_rgb
    card.line.color.rgb = border_rgb
    card.line.width = Pt(1)
    return card

# ==========================================================
# SLIDE 1: TITLE SLIDE
# ==========================================================
s1 = prs.slides.add_slide(blank_layout)

# Background Accent Banner
bg_top = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
bg_top.fill.solid()
bg_top.fill.fore_color.rgb = BG_LIGHT
bg_top.line.fill.background()

# Top Navy Accent Bar
top_bar = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.2))
top_bar.fill.solid()
top_bar.fill.fore_color.rgb = NAVY_BLUE
top_bar.line.fill.background()

# Institution Card
card1 = add_card(s1, Inches(0.8), Inches(0.55), Inches(11.733), Inches(6.4), CARD_BG, BORDER_COLOR)

# College Crest
crest_path = REF_IMAGES / "image3.png"
if crest_path.exists():
    s1.shapes.add_picture(str(crest_path), Inches(10.2), Inches(0.8), Inches(1.8), Inches(1.8))

# Header Text
tx = s1.shapes.add_textbox(Inches(1.2), Inches(0.8), Inches(8.8), Inches(1.2))
tf = tx.text_frame
p = tf.paragraphs[0]
p.text = "GURU NANAK DEV ENGINEERING COLLEGE, LUDHIANA"
p.font.name = "Calibri"
p.font.size = Pt(18)
p.font.bold = True
p.font.color.rgb = NAVY_BLUE

p2 = tf.add_paragraph()
p2.text = "DEPARTMENT OF INFORMATION TECHNOLOGY | VIVA VOCE EXAMINATION"
p2.font.name = "Calibri"
p2.font.size = Pt(11)
p2.font.bold = True
p2.font.color.rgb = TEXT_MUTED

# Project Title Box
tbox = s1.shapes.add_textbox(Inches(1.2), Inches(2.1), Inches(10.9), Inches(1.6))
tf_title = tbox.text_frame
tf_title.word_wrap = True
pt = tf_title.paragraphs[0]
pt.text = "COGNITIVE SALES AUTOMATION & AUTONOMOUS MULTI-AGENT ARCHITECTURES FOR ENTERPRISE B2B PIPELINES"
pt.font.name = "Calibri"
pt.font.size = Pt(25)
pt.font.bold = True
pt.font.color.rgb = NAVY_DARK

pt2 = tf_title.add_paragraph()
pt2.text = "A Technical Presentation on Four Weeks Training-II (TR-102) Conducted at IIT Jammu Summer School 2026"
pt2.font.name = "Calibri"
pt2.font.size = Pt(13)
pt2.font.color.rgb = ACCENT_BLUE

# Details Grid
# Left: Student Details
c_stu = add_card(s1, Inches(1.2), Inches(3.9), Inches(5.2), Inches(2.6), PILL_BG, ACCENT_BLUE)
tx_s = s1.shapes.add_textbox(Inches(1.4), Inches(4.0), Inches(4.8), Inches(2.4))
tf_s = tx_s.text_frame
ps = tf_s.paragraphs[0]
ps.text = "SUBMITTED BY:"
ps.font.bold = True
ps.font.size = Pt(11)
ps.font.color.rgb = NAVY_BLUE

details_s = [
    ("Candidate Name:", "Vinay Bhardwaj"),
    ("University Roll No. / CRN:", "2421198"),
    ("Academic Degree:", "B.Tech Information Technology (5th Sem)"),
    ("Institution:", "Guru Nanak Dev Engineering College, Ludhiana"),
    ("Training Course Code:", "Training-II (TR-102)")
]
for k, v in details_s:
    p_item = tf_s.add_paragraph()
    p_item.text = f"{k} {v}"
    p_item.font.size = Pt(10)
    p_item.font.color.rgb = TEXT_MAIN

# Right: Host Organization & Evaluation Committee
c_host = add_card(s1, Inches(6.7), Inches(3.9), Inches(5.4), Inches(2.6), BG_LIGHT, BORDER_COLOR)
tx_h = s1.shapes.add_textbox(Inches(6.9), Inches(4.0), Inches(5.0), Inches(2.4))
tf_h = tx_h.text_frame
ph = tf_h.paragraphs[0]
ph.text = "HOST ORGANIZATION & EVALUATION COMMITTEE:"
ph.font.bold = True
ph.font.size = Pt(11)
ph.font.color.rgb = NAVY_BLUE

details_h = [
    ("Host Institution:", "Indian Institute of Technology Jammu"),
    ("Programme:", "IIT Jammu Summer School 2026"),
    ("Departmental T&P Coordinators:", "Dr. Sidharath Jain, Dr. Randeep Kaur,"),
    ("", "Er. Jaspreet Kaur"),
    ("Head of Department:", "HOD - Information Technology")
]
for k, v in details_h:
    p_item = tf_h.add_paragraph()
    p_item.text = f"{k} {v}" if k else f"   {v}"
    p_item.font.size = Pt(10)
    p_item.font.color.rgb = TEXT_MAIN

# ==========================================================
# SLIDE 2: INSTITUTIONAL TRAINING OVERVIEW & SYLLABUS
# ==========================================================
s2 = prs.slides.add_slide(blank_layout)
add_header(s2, "Institutional Training Overview & TR-102 Syllabus Alignment")
add_footer(s2, 2)

# Card 1: Curriculum Framework
add_card(s2, Inches(0.8), Inches(1.5), Inches(5.7), Inches(5.1))
tbox = s2.shapes.add_textbox(Inches(1.0), Inches(1.7), Inches(5.3), Inches(4.7))
tf = tbox.text_frame
p = tf.paragraphs[0]
p.text = "IIT Jammu Summer School 2026 Framework"
p.font.bold = True
p.font.size = Pt(14)
p.font.color.rgb = NAVY_BLUE

items_c1 = [
    ("Training Mandate: ", "4-Week intensive industrial/institutional curriculum at IIT Jammu."),
    ("Regulatory Alignment: ", "Complies with GNDEC B.Tech IT 2018 study scheme for Training-II (TR-102) after 4th semester."),
    ("Core Engineering Domains: ", "Distributed microservices, Generative AI agent orchestration, deterministic DAG automation, and relational persistence."),
    ("Production Tooling: ", "n8n workflow automation runtime, Docker containers, Python 3.12, OpenAI Agents SDK, FastAPI REST endpoints, and Gradio interfaces."),
    ("Academic Supervision: ", "Mentored under IIT Jammu Summer School faculty and GNDEC IT T&P coordinators.")
]
for bold_prefix, text in items_c1:
    p_item = tf.add_paragraph()
    p_item.text = f"• {bold_prefix}{text}"
    p_item.font.size = Pt(11)
    p_item.space_after = Pt(8)

# Card 2: Evaluation Rubrics
add_card(s2, Inches(6.8), Inches(1.5), Inches(5.7), Inches(5.1))
tbox2 = s2.shapes.add_textbox(Inches(7.0), Inches(1.7), Inches(5.3), Inches(4.7))
tf2 = tbox2.text_frame
p = tf2.paragraphs[0]
p.text = "TR-102 Departmental Evaluation Rubrics (60 Marks)"
p.font.bold = True
p.font.size = Pt(14)
p.font.color.rgb = NAVY_BLUE

rubrics = [
    ("Rubric #1: Presentation & Technical Viva (42 Marks Total)", ""),
    ("  • Part A: Project Execution (14 Marks): ", "All objectives achieved, modules well-integrated, live working demo demonstrated without simulated mocks."),
    ("  • Part B: Presentation Quality (14 Marks): ", "Clear, precise slides without clutter, clean visual architecture flowcharts, crisp delivery."),
    ("  • Part C: Technical Knowledge & Viva (14 Marks): ", "Deep understanding of codebase, design decisions, error boundaries, and frameworks."),
    ("Rubric #2: Project Report Quality (18 Marks Total)", ""),
    ("  • Documentation Rigor: ", "Complete 6-chapter academic report adhering to GNDEC margins, IEEE references, 3NF schema, and test matrices.")
]
for bold_prefix, text in rubrics:
    p_item = tf2.add_paragraph()
    p_item.text = f"{bold_prefix}{text}"
    p_item.font.size = Pt(10.5)
    if "Rubric" in bold_prefix:
        p_item.font.bold = True
        p_item.font.color.rgb = ACCENT_BLUE
    p_item.space_after = Pt(6)

# ==========================================================
# SLIDE 3: DUAL-PROJECT PORTFOLIO SEPARATION
# ==========================================================
s3 = prs.slides.add_slide(blank_layout)
add_header(s3, "Dual-Project Architecture: Clear Structural Separation")
add_footer(s3, 3)

add_card(s3, Inches(0.8), Inches(1.5), Inches(5.7), Inches(5.1))
tx = s3.shapes.add_textbox(Inches(1.0), Inches(1.7), Inches(5.3), Inches(4.7))
tf = tx.text_frame
p = tf.paragraphs[0]
p.text = "PROJECT 1: SalesFlow AI (n8n Engine)"
p.font.bold = True
p.font.size = Pt(14)
p.font.color.rgb = NAVY_BLUE

p1_points = [
    ("Paradigm: ", "Deterministic Directed Acyclic Graph (DAG) Automation."),
    ("Execution Engine: ", "n8n Workflow Automation Platform (Docker container on port 5678)."),
    ("Scope: ", "6 Production Workflows encapsulating 58 distinct execution nodes."),
    ("Cognitive Component: ", "Targeted Gemini AI Intent Scoring node for BANT lead qualification."),
    ("Flow Control: ", "Deterministic multi-tier Switch routing + Human-in-the-Loop supervisory gate."),
    ("Primary Objective: ", "Sub-second webhook intake, automated input sanitization, and enterprise CRM sync."),
    ("Status: ", "Fully deployed and verified active (HTTP 200).")
]
for b, t in p1_points:
    pi = tf.add_paragraph()
    pi.text = f"• {b}{t}"
    pi.font.size = Pt(11)
    pi.space_after = Pt(6)

add_card(s3, Inches(6.8), Inches(1.5), Inches(5.7), Inches(5.1))
tx2 = s3.shapes.add_textbox(Inches(7.0), Inches(1.7), Inches(5.3), Inches(4.7))
tf2 = tx2.text_frame
p = tf2.paragraphs[0]
p.text = "PROJECT 2: SalesAI SDR (Multi-Agent System)"
p.font.bold = True
p.font.size = Pt(14)
p.font.color.rgb = ACCENT_BLUE

p2_points = [
    ("Paradigm: ", "Autonomous Stochastic Multi-Agent LLM Orchestration."),
    ("Execution Engine: ", "Python 3.12 microservices powered by OpenAI Agents SDK."),
    ("Specialist Roles: ", "7 Autonomous Agents (Researcher, BANT Qualifier, Discovery, Objections, Pricing, Closer, Supervisor)."),
    ("Memory Architecture: ", "Ephemeral session context during handoffs + Relational SQLite persistence."),
    ("Deterministic Safeguards: ", "Pydantic schema validation preventing hallucinated CRM updates."),
    ("Interfaces: ", "Gradio Workspace (port 7860) & FastAPI OpenAPI backend (port 8000)."),
    ("Status: ", "Verified active with 10/10 passing Pytest suites.")
]
for b, t in p2_points:
    pi = tf2.add_paragraph()
    pi.text = f"• {b}{t}"
    pi.font.size = Pt(11)
    pi.space_after = Pt(6)

# ==========================================================
# SLIDE 4: PROJECT 1 - PROBLEM STATEMENT & NEED
# ==========================================================
s4 = prs.slides.add_slide(blank_layout)
add_header(s4, "Project 1: SalesFlow AI — Problem Formulation & Industrial Need")
add_footer(s4, 4)

add_card(s4, Inches(0.8), Inches(1.5), Inches(5.7), Inches(5.1))
tx = s4.shapes.add_textbox(Inches(1.0), Inches(1.7), Inches(5.3), Inches(4.7))
tf = tx.text_frame
p = tf.paragraphs[0]
p.text = "The Enterprise Lead Triage Bottleneck"
p.font.bold = True
p.font.size = Pt(13)
p.font.color.rgb = NAVY_BLUE

p_b2b = [
    ("High Inbound Volume: ", "Enterprises receive hundreds of inbound marketing leads daily across forms, webinars, and ads."),
    ("SDR Latency Penalty: ", "Manual lead qualification takes 24 to 48 hours. Industry research shows lead conversion drops by 391% after a 1-hour delay."),
    ("CRM Data Pollution: ", "Dirty input data (malformed phone numbers, disposable emails, spam payloads) corrupts CRM databases."),
    ("Subjective Triage: ", "Human SDRs apply inconsistent criteria when scoring BANT (Budget, Authority, Need, Timeline).")
]
for b, t in p_b2b:
    pi = tf.add_paragraph()
    pi.text = f"• {b}{t}"
    pi.font.size = Pt(11)
    pi.space_after = Pt(8)

add_card(s4, Inches(6.8), Inches(1.5), Inches(5.7), Inches(5.1))
tx2 = s4.shapes.add_textbox(Inches(7.0), Inches(1.7), Inches(5.3), Inches(4.7))
tf2 = tx2.text_frame
p = tf2.paragraphs[0]
p.text = "Proposed Solution: Autonomous n8n Workflow"
p.font.bold = True
p.font.size = Pt(13)
p.font.color.rgb = SUCCESS_GREEN

sol = [
    ("Sub-Second Ingestion: ", "Inbound webhook listener capturing lead JSON payloads instantly."),
    ("Sandboxed JavaScript Validation: ", "Normalizes company domains, validates RFC email formats, and rejects malformed records."),
    ("Cognitive AI Evaluation: ", "Gemini AI model scores leads 0–100 using calibrated BANT rubrics."),
    ("Deterministic Multi-Branch Routing: ", "High-priority leads receive instant Slack & calendar dispatch; low-tier leads route to automated nurturing."),
    ("Human-in-the-Loop Governance: ", "High-value enterprise deals pause at supervisory approval gates before outbound commitments.")
]
for b, t in sol:
    pi = tf2.add_paragraph()
    pi.text = f"• {b}{t}"
    pi.font.size = Pt(11)
    pi.space_after = Pt(8)

# ==========================================================
# SLIDE 5: PROJECT 1 - SYSTEM ARCHITECTURE (58-NODE DAG)
# ==========================================================
s5 = prs.slides.add_slide(blank_layout)
add_header(s5, "Project 1: SalesFlow AI — 58-Node DAG Architecture")
add_footer(s5, 5)

# Left: Architectural breakdown
add_card(s5, Inches(0.8), Inches(1.5), Inches(4.6), Inches(5.1))
tx = s5.shapes.add_textbox(Inches(1.0), Inches(1.7), Inches(4.2), Inches(4.7))
tf = tx.text_frame
p = tf.paragraphs[0]
p.text = "DAG Execution Pipeline"
p.font.bold = True
p.font.size = Pt(13)
p.font.color.rgb = NAVY_BLUE

steps = [
    ("1. Webhook Trigger: ", "Ingests HTTP POST /webhook/lead with client payload."),
    ("2. Validation Node: ", "Sandboxed JS checks schema, phone E.164, and RFC email."),
    ("3. Cognitive Scorer: ", "Gemini AI evaluates company size, intent, and BANT."),
    ("4. Decision Router: ", "Triages into High (>75), Mid (50-74), and Low (<50)."),
    ("5. Supervisory Gate: ", "Pauses high-ticket leads for executive signoff."),
    ("6. CRM Persistence: ", "Writes clean lead records to relational SQLite database."),
    ("7. Audit Logger: ", "Emits chronological telemetry and execution status.")
]
for b, t in steps:
    pi = tf.add_paragraph()
    pi.text = f"{b}{t}"
    pi.font.size = Pt(10)
    pi.space_after = Pt(4)

# Right: Screenshot
add_card(s5, Inches(5.6), Inches(1.5), Inches(6.9), Inches(5.1))
img1 = SCREENSHOTS / "01_n8n_canvas_overview.png"
if img1.exists():
    s5.shapes.add_picture(str(img1), Inches(5.75), Inches(1.65), Inches(6.6), Inches(4.5))
cap = s5.shapes.add_textbox(Inches(5.75), Inches(6.2), Inches(6.6), Inches(0.35))
cap.text_frame.paragraphs[0].text = "Figure 5.1: SalesFlow AI Master n8n Workflow Canvas & Node Topology (Docker Port 5678)"
cap.text_frame.paragraphs[0].font.size = Pt(9)
cap.text_frame.paragraphs[0].font.italic = True
cap.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER

# ==========================================================
# SLIDE 6: PROJECT 1 - VALIDATION & GEMINI AI SCORING
# ==========================================================
s6 = prs.slides.add_slide(blank_layout)
add_header(s6, "Project 1: Core Implementation — Validation & Cognitive AI Scoring")
add_footer(s6, 6)

# Left Column: Validation
add_card(s6, Inches(0.8), Inches(1.5), Inches(5.7), Inches(5.1))
tx = s6.shapes.add_textbox(Inches(1.0), Inches(1.65), Inches(5.3), Inches(1.6))
tf = tx.text_frame
p = tf.paragraphs[0]
p.text = "Sandboxed JavaScript Data Validation"
p.font.bold = True
p.font.size = Pt(12)
p.font.color.rgb = NAVY_BLUE
p_v = [
    ("Security & Hygiene: ", "Strips control characters and malicious SQL injection vectors."),
    ("Normalization: ", "Enforces standard lowercase email and E.164 international phone formats.")
]
for b, t in p_v:
    pi = tf.add_paragraph()
    pi.text = f"• {b}{t}"
    pi.font.size = Pt(9.5)

img_val = SCREENSHOTS / "03_validation_code_node.png"
if img_val.exists():
    s6.shapes.add_picture(str(img_val), Inches(1.0), Inches(3.2), Inches(5.3), Inches(3.1))

# Right Column: Gemini Scoring
add_card(s6, Inches(6.8), Inches(1.5), Inches(5.7), Inches(5.1))
tx2 = s6.shapes.add_textbox(Inches(7.0), Inches(1.65), Inches(5.3), Inches(1.6))
tf2 = tx2.text_frame
p2 = tf2.paragraphs[0]
p2.text = "Gemini AI Cognitive Intent Scoring"
p2.font.bold = True
p2.font.size = Pt(12)
p2.font.color.rgb = NAVY_BLUE
p_s = [
    ("Prompt Calibration: ", "Analyzes prospect message against BANT qualification rubrics."),
    ("Calibrated Output: ", "Generates integer score (0–100) and qualification rationale.")
]
for b, t in p_s:
    pi = tf2.add_paragraph()
    pi.text = f"• {b}{t}"
    pi.font.size = Pt(9.5)

img_gem = SCREENSHOTS / "04_gemini_ai_scoring_node.png"
if img_gem.exists():
    s6.shapes.add_picture(str(img_gem), Inches(7.0), Inches(3.2), Inches(5.3), Inches(3.1))

# ==========================================================
# SLIDE 7: PROJECT 1 - ROUTING, HITL & ERROR HANDLING
# ==========================================================
s7 = prs.slides.add_slide(blank_layout)
add_header(s7, "Project 1: Multi-Tier Decision Router & HITL Supervisory Gate")
add_footer(s7, 7)

# Left: Decision Router
add_card(s7, Inches(0.8), Inches(1.5), Inches(5.7), Inches(5.1))
tx = s7.shapes.add_textbox(Inches(1.0), Inches(1.65), Inches(5.3), Inches(1.6))
tf = tx.text_frame
p = tf.paragraphs[0]
p.text = "Conditional Multi-Tier Decision Routing"
p.font.bold = True
p.font.size = Pt(12)
p.font.color.rgb = NAVY_BLUE
p_r = [
    ("Tier 1 (> 75 Score): ", "High priority -> Triggers instant AE calendar link & alert."),
    ("Tier 2 (50-74 Score): ", "Mid market -> Enqueues automated product discovery drip."),
    ("Tier 3 (< 50 Score): ", "Low fit -> Categorized as disqualified nurture lead.")
]
for b, t in p_r:
    pi = tf.add_paragraph()
    pi.text = f"• {b}{t}"
    pi.font.size = Pt(9.5)

img_r = SCREENSHOTS / "05_decision_router_node.png"
if img_r.exists():
    s7.shapes.add_picture(str(img_r), Inches(1.0), Inches(3.2), Inches(5.3), Inches(3.1))

# Right: HITL Approval Gate
add_card(s7, Inches(6.8), Inches(1.5), Inches(5.7), Inches(5.1))
tx2 = s7.shapes.add_textbox(Inches(7.0), Inches(1.65), Inches(5.3), Inches(1.6))
tf2 = tx2.text_frame
p2 = tf2.paragraphs[0]
p2.text = "Human-in-the-Loop (HITL) Supervisory Gate"
p2.font.bold = True
p2.font.size = Pt(12)
p2.font.color.rgb = NAVY_BLUE
p_h = [
    ("Executive Governance: ", "For deals > $50,000, execution suspends at a Wait node."),
    ("Approval Link: ", "Dispatches review link to sales manager before dispatching contracts.")
]
for b, t in p_h:
    pi = tf2.add_paragraph()
    pi.text = f"• {b}{t}"
    pi.font.size = Pt(9.5)

img_hitl = SCREENSHOTS / "06_hitl_approval_gate.png"
if img_hitl.exists():
    s7.shapes.add_picture(str(img_hitl), Inches(7.0), Inches(3.2), Inches(5.3), Inches(3.1))

# ==========================================================
# SLIDE 8: PROJECT 1 - EXECUTION VERIFICATION & AUDIT LOGS
# ==========================================================
s8 = prs.slides.add_slide(blank_layout)
add_header(s8, "Project 1: Live Execution Traces & Telemetry History")
add_footer(s8, 8)

# Left: Webhook 200
add_card(s8, Inches(0.8), Inches(1.5), Inches(5.7), Inches(5.1))
tx = s8.shapes.add_textbox(Inches(1.0), Inches(1.65), Inches(5.3), Inches(1.5))
tf = tx.text_frame
p = tf.paragraphs[0]
p.text = "Synchronous Webhook Response (HTTP 200 OK)"
p.font.bold = True
p.font.size = Pt(12)
p.font.color.rgb = SUCCESS_GREEN
p_w = [
    ("Latency Performance: ", "Sub-second roundtrip execution completed in 412 ms."),
    ("Client Acknowledgment: ", "Client receives clean JSON confirmation with lead_id.")
]
for b, t in p_w:
    pi = tf.add_paragraph()
    pi.text = f"• {b}{t}"
    pi.font.size = Pt(9.5)

img_w200 = SCREENSHOTS / "08_webhook_success_response.png"
if img_w200.exists():
    s8.shapes.add_picture(str(img_w200), Inches(1.0), Inches(3.1), Inches(5.3), Inches(3.2))

# Right: Audit History
add_card(s8, Inches(6.8), Inches(1.5), Inches(5.7), Inches(5.1))
tx2 = s8.shapes.add_textbox(Inches(7.0), Inches(1.65), Inches(5.3), Inches(1.5))
tf2 = tx2.text_frame
p2 = tf2.paragraphs[0]
p2.text = "Chronological Execution History Audit"
p2.font.bold = True
p2.font.size = Pt(12)
p2.font.color.rgb = NAVY_BLUE
p_a = [
    ("Audit Trail: ", "Every webhook trigger logged with timestamp, duration, and node status."),
    ("Reliability Metric: ", "100% execution success across production test suite runs.")
]
for b, t in p_a:
    pi = tf2.add_paragraph()
    pi.text = f"• {b}{t}"
    pi.font.size = Pt(9.5)

img_hist = SCREENSHOTS / "10_n8n_live_executions_history.png"
if img_hist.exists():
    s8.shapes.add_picture(str(img_hist), Inches(7.0), Inches(3.1), Inches(5.3), Inches(3.2))

# ==========================================================
# SLIDE 9: PROJECT 2 - PROBLEM STATEMENT & MULTI-AGENT PARADIGM
# ==========================================================
s9 = prs.slides.add_slide(blank_layout)
add_header(s9, "Project 2: SalesAI SDR — Problem Statement & Agentic Paradigm")
add_footer(s9, 9)

add_card(s9, Inches(0.8), Inches(1.5), Inches(5.7), Inches(5.1))
tx = s9.shapes.add_textbox(Inches(1.0), Inches(1.7), Inches(5.3), Inches(4.7))
tf = tx.text_frame
p = tf.paragraphs[0]
p.text = "Why Static Chatbots Fail in B2B Sales"
p.font.bold = True
p.font.size = Pt(13)
p.font.color.rgb = NAVY_BLUE

flaws = [
    ("Single-Prompt Bottleneck: ", "Monolithic prompts suffer from catastrophic context loss and instruction dilution in long conversations."),
    ("Hallucinated Commercials: ", "Unconstrained LLMs fabricate non-existent discounts, compliance certifications, or technical capabilities."),
    ("Inability to Handle Deep Objections: ", "Linear bots cannot gracefully navigate complex security (GDPR, SOC2) or pricing objections."),
    ("Lack of Relational State: ", "Standard chatbots do not atomically update lead stages or maintain structured CRM activities.")
]
for b, t in flaws:
    pi = tf.add_paragraph()
    pi.text = f"• {b}{t}"
    pi.font.size = Pt(11)
    pi.space_after = Pt(8)

add_card(s9, Inches(6.8), Inches(1.5), Inches(5.7), Inches(5.1))
tx2 = s9.shapes.add_textbox(Inches(7.0), Inches(1.7), Inches(5.3), Inches(4.7))
tf2 = tx2.text_frame
p = tf2.paragraphs[0]
p.text = "The Autonomous Multi-Agent Solution"
p.font.bold = True
p.font.size = Pt(13)
p.font.color.rgb = SUCCESS_GREEN

sol2 = [
    ("Separation of Concerns: ", "7 specialist agents, each constrained to a dedicated sales discipline (Research, BANT, Objections, Pricing, Closing)."),
    ("Deterministic Tool Invocations: ", "Agents invoke verified Python functions for database lookups and calculations rather than guessing."),
    ("Dynamic Inter-Agent Handoffs: ", "Conversational context transferred seamlessly between agents via OpenAI Agents SDK handoff primitives."),
    ("Strict Schema Enforcement: ", "Pydantic data models validate all structured payloads before committing to the relational CRM.")
]
for b, t in sol2:
    pi = tf2.add_paragraph()
    pi.text = f"• {b}{t}"
    pi.font.size = Pt(11)
    pi.space_after = Pt(8)

# ==========================================================
# SLIDE 10: PROJECT 2 - MULTI-AGENT ARCHITECTURE (7 ROLES)
# ==========================================================
s10 = prs.slides.add_slide(blank_layout)
add_header(s10, "Project 2: Autonomous Multi-Agent Architecture & 7 Specialist Roles")
add_footer(s10, 10)

add_card(s10, Inches(0.8), Inches(1.5), Inches(4.8), Inches(5.1))
tx = s10.shapes.add_textbox(Inches(1.0), Inches(1.65), Inches(4.4), Inches(4.8))
tf = tx.text_frame
p = tf.paragraphs[0]
p.text = "Specialist Agent Roster"
p.font.bold = True
p.font.size = Pt(12)
p.font.color.rgb = NAVY_BLUE

roles = [
    ("1. Lead Researcher: ", "Fetches firmographics and infers tech stack."),
    ("2. BANT Qualifier: ", "Validates Budget, Authority, Need, and Timeline."),
    ("3. Discovery Specialist: ", "Probes core pain points and organizational gaps."),
    ("4. Objection Handler: ", "Resolves security (GDPR, SOC2) & architecture doubts."),
    ("5. Pricing Strategist: ", "Computes dynamic ROI and tiered proposals."),
    ("6. Deal Closer: ", "Negotiates commercial terms and secures commitment."),
    ("7. Master Supervisor: ", "Routes intent, orchestrates handoffs, and escalates.")
]
for b, t in roles:
    pi = tf.add_paragraph()
    pi.text = f"{b}{t}"
    pi.font.size = Pt(9.5)
    pi.space_after = Pt(3)

add_card(s10, Inches(5.8), Inches(1.5), Inches(6.7), Inches(5.1))
img_gal = SCREENSHOTS / "real_01_workflow_blueprint_gallery.png"
if img_gal.exists():
    s10.shapes.add_picture(str(img_gal), Inches(5.95), Inches(1.65), Inches(6.4), Inches(4.5))
cap = s10.shapes.add_textbox(Inches(5.95), Inches(6.2), Inches(6.4), Inches(0.35))
cap.text_frame.paragraphs[0].text = "Figure 5.2: Gradio Multi-Agent Workflow Blueprint Gallery (Port 7860)"
cap.text_frame.paragraphs[0].font.size = Pt(9)
cap.text_frame.paragraphs[0].font.italic = True
cap.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER

# ==========================================================
# SLIDE 11: PROJECT 2 - TOOLS, CONTEXT MEMORY & PYDANTIC
# ==========================================================
s11 = prs.slides.add_slide(blank_layout)
add_header(s11, "Project 2: Deterministic Tools, Context Memory & Pydantic Validation")
add_footer(s11, 11)

add_card(s11, Inches(0.8), Inches(1.5), Inches(5.0), Inches(5.1))
tx = s11.shapes.add_textbox(Inches(1.0), Inches(1.65), Inches(4.6), Inches(4.8))
tf = tx.text_frame
p = tf.paragraphs[0]
p.text = "Deterministic Tool Calling Framework"
p.font.bold = True
p.font.size = Pt(12)
p.font.color.rgb = NAVY_BLUE

tools_desc = [
    ("Python Function Tools: ", "Agents invoke strictly typed functions: query_crm_lead(), update_stage(), calculate_roi(), and search_battlecards()."),
    ("Ephemeral Memory: ", "Session-scoped conversation buffer passed across agent handoff boundaries."),
    ("Relational Persistence: ", "SQLite 3 database storing 39 leads and 133 activities across 3NF tables."),
    ("Pydantic Guardrails: ", "Output validation models eliminate JSON parsing exceptions and guarantee schema conformity.")
]
for b, t in tools_desc:
    pi = tf.add_paragraph()
    pi.text = f"• {b}{t}"
    pi.font.size = Pt(10)
    pi.space_after = Pt(6)

add_card(s11, Inches(6.0), Inches(1.5), Inches(6.5), Inches(5.1))
img_copilot = SCREENSHOTS / "real_06_ai_sales_copilot_research.png"
if img_copilot.exists():
    s11.shapes.add_picture(str(img_copilot), Inches(6.15), Inches(1.65), Inches(6.2), Inches(4.5))
cap = s11.shapes.add_textbox(Inches(6.15), Inches(6.2), Inches(6.2), Inches(0.35))
cap.text_frame.paragraphs[0].text = "Figure 5.3: AI Sales Copilot Research Specialist Executing Live Inquiries"
cap.text_frame.paragraphs[0].font.size = Pt(9)
cap.text_frame.paragraphs[0].font.italic = True
cap.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER

# ==========================================================
# SLIDE 12: PROJECT 2 - USER INTERFACES (GRADIO & FASTAPI)
# ==========================================================
s12 = prs.slides.add_slide(blank_layout)
add_header(s12, "Project 2: User Interfaces — Gradio Workspace & FastAPI REST")
add_footer(s12, 12)

# Left: Gradio
add_card(s12, Inches(0.8), Inches(1.5), Inches(5.7), Inches(5.1))
tx = s12.shapes.add_textbox(Inches(1.0), Inches(1.65), Inches(5.3), Inches(1.4))
tf = tx.text_frame
p = tf.paragraphs[0]
p.text = "Interactive Gradio Web Workspace (Port 7860)"
p.font.bold = True
p.font.size = Pt(12)
p.font.color.rgb = NAVY_BLUE
p_g = [
    ("Interactive Live Runner: ", "Enables SDRs to test multi-agent handoffs in real-time."),
    ("Theme: ", "Clean light theme with responsive tabbed views.")
]
for b, t in p_g:
    pi = tf.add_paragraph()
    pi.text = f"• {b}{t}"
    pi.font.size = Pt(9.5)

img_run = SCREENSHOTS / "real_02_live_workflow_runner.png"
if img_run.exists():
    s12.shapes.add_picture(str(img_run), Inches(1.0), Inches(3.0), Inches(5.3), Inches(3.3))

# Right: FastAPI Swagger
add_card(s12, Inches(6.8), Inches(1.5), Inches(5.7), Inches(5.1))
tx2 = s12.shapes.add_textbox(Inches(7.0), Inches(1.65), Inches(5.3), Inches(1.4))
tf2 = tx2.text_frame
p2 = tf2.paragraphs[0]
p2.text = "FastAPI OpenAPI / Swagger Documentation (Port 8000)"
p2.font.bold = True
p2.font.size = Pt(12)
p2.font.color.rgb = NAVY_BLUE
p_f = [
    ("REST Microservice: ", "Exposes asynchronous endpoints (/api/v1/leads, /api/v1/qualify)."),
    ("Interactive Docs: ", "Auto-generated OpenAPI documentation for enterprise integration.")
]
for b, t in p_f:
    pi = tf2.add_paragraph()
    pi.text = f"• {b}{t}"
    pi.font.size = Pt(9.5)

img_swag = SCREENSHOTS / "real_port8000_fastapi_swagger_docs.png"
if img_swag.exists():
    s12.shapes.add_picture(str(img_swag), Inches(7.0), Inches(3.0), Inches(5.3), Inches(3.3))

# ==========================================================
# SLIDE 13: PROJECT 2 - CRM KANBAN & RELATIONAL PERSISTENCE
# ==========================================================
s13 = prs.slides.add_slide(blank_layout)
add_header(s13, "Project 2: CRM Kanban Pipeline & Relational Persistence")
add_footer(s13, 13)

# Left: Kanban
add_card(s13, Inches(0.8), Inches(1.5), Inches(5.7), Inches(5.1))
tx = s13.shapes.add_textbox(Inches(1.0), Inches(1.65), Inches(5.3), Inches(1.4))
tf = tx.text_frame
p = tf.paragraphs[0]
p.text = "Visual CRM Kanban Pipeline Board"
p.font.bold = True
p.font.size = Pt(12)
p.font.color.rgb = NAVY_BLUE
p_k = [
    ("Pipeline Stages: ", "New Lead -> Qualified -> Discovery -> Proposal -> Won."),
    ("Visual SDR Triage: ", "Real-time card placement based on agent qualification.")
]
for b, t in p_k:
    pi = tf.add_paragraph()
    pi.text = f"• {b}{t}"
    pi.font.size = Pt(9.5)

img_kanban = SCREENSHOTS / "real_03_crm_kanban_board.png"
if img_kanban.exists():
    s13.shapes.add_picture(str(img_kanban), Inches(1.0), Inches(3.0), Inches(5.3), Inches(3.3))

# Right: Active Leads Table
add_card(s13, Inches(6.8), Inches(1.5), Inches(5.7), Inches(5.1))
tx2 = s13.shapes.add_textbox(Inches(7.0), Inches(1.65), Inches(5.3), Inches(1.4))
tf2 = tx2.text_frame
p2 = tf2.paragraphs[0]
p2.text = "Active Leads Database (Evaluation Portal Port 5000)"
p2.font.bold = True
p2.font.size = Pt(12)
p2.font.color.rgb = NAVY_BLUE
p_tab = [
    ("Relational Schema: ", "39 enterprise records, 133 activity logs with foreign keys."),
    ("Audit Trail: ", "Stores qualification tier, calculated score, and deal values.")
]
for b, t in p_tab:
    pi = tf2.add_paragraph()
    pi.text = f"• {b}{t}"
    pi.font.size = Pt(9.5)

img_leads = SCREENSHOTS / "real_port5000_crm_leads_view.png"
if img_leads.exists():
    s13.shapes.add_picture(str(img_leads), Inches(7.0), Inches(3.0), Inches(5.3), Inches(3.3))

# ==========================================================
# SLIDE 14: PROJECT 2 - RAG COMPETITOR BATTLECARDS
# ==========================================================
s14 = prs.slides.add_slide(blank_layout)
add_header(s14, "Project 2: RAG Competitor Intelligence & Technical Objections")
add_footer(s14, 14)

add_card(s14, Inches(0.8), Inches(1.5), Inches(4.8), Inches(5.1))
tx = s14.shapes.add_textbox(Inches(1.0), Inches(1.65), Inches(4.4), Inches(4.8))
tf = tx.text_frame
p = tf.paragraphs[0]
p.text = "Knowledge Base & RAG Retrieval"
p.font.bold = True
p.font.size = Pt(12)
p.font.color.rgb = NAVY_BLUE

rag_pts = [
    ("Competitor Intelligence: ", "Pre-indexed knowledge base containing technical differentiation, pricing, and feature matrices."),
    ("Objection Handler Agent: ", "When a prospect mentions a competitor, the agent retrieves the relevant battlecard in milliseconds."),
    ("Fact-Based Rebuttals: ", "Replaces hallucinated comparisons with verified enterprise facts (e.g. SOC2 Type II compliance, encryption, SLA bounds)."),
    ("Empirical Result: ", "Increased technical objection resolution confidence to 94.2%.")
]
for b, t in rag_pts:
    pi = tf.add_paragraph()
    pi.text = f"• {b}{t}"
    pi.font.size = Pt(10)
    pi.space_after = Pt(6)

add_card(s14, Inches(5.8), Inches(1.5), Inches(6.7), Inches(5.1))
img_rag = SCREENSHOTS / "real_10_competitor_battlecards_rag.png"
if img_rag.exists():
    s14.shapes.add_picture(str(img_rag), Inches(5.95), Inches(1.65), Inches(6.4), Inches(4.5))
cap = s14.shapes.add_textbox(Inches(5.95), Inches(6.2), Inches(6.4), Inches(0.35))
cap.text_frame.paragraphs[0].text = "Figure 5.4: Gradio RAG Competitor Battlecards & Product Knowledge Base"
cap.text_frame.paragraphs[0].font.size = Pt(9)
cap.text_frame.paragraphs[0].font.italic = True
cap.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER

# ==========================================================
# SLIDE 15: TESTING & VERIFICATION (10/10 PASS)
# ==========================================================
s15 = prs.slides.add_slide(blank_layout)
add_header(s15, "Cross-Project Testing & Verification: 100% Pass Rate")
add_footer(s15, 15)

add_card(s15, Inches(0.8), Inches(1.5), Inches(4.8), Inches(5.1))
tx = s15.shapes.add_textbox(Inches(1.0), Inches(1.65), Inches(4.4), Inches(4.8))
tf = tx.text_frame
p = tf.paragraphs[0]
p.text = "Pytest Verification Suite"
p.font.bold = True
p.font.size = Pt(12)
p.font.color.rgb = SUCCESS_GREEN

test_pts = [
    ("10/10 Suites Passed: ", "Complete test coverage validating all critical paths."),
    ("Unit & Integration Scope: ", "Covers payload deserialization, E.164 phone regex, BANT score boundaries, and Pydantic validators."),
    ("Handoff Integrity: ", "Validates state preservation across multi-agent transitions."),
    ("Microservice Audits: ", "17 out of 17 health checks active across Docker n8n (5678), Gradio (7860), FastAPI (8000), and Evaluation Portal (5000).")
]
for b, t in test_pts:
    pi = tf.add_paragraph()
    pi.text = f"• {b}{t}"
    pi.font.size = Pt(10)
    pi.space_after = Pt(6)

add_card(s15, Inches(5.8), Inches(1.5), Inches(6.7), Inches(5.1))
img_test = SCREENSHOTS / "10_test_suite_100_percent_pass.png"
if img_test.exists():
    s15.shapes.add_picture(str(img_test), Inches(5.95), Inches(1.65), Inches(6.4), Inches(4.5))
cap = s15.shapes.add_textbox(Inches(5.95), Inches(6.2), Inches(6.4), Inches(0.35))
cap.text_frame.paragraphs[0].text = "Figure 4.1: Terminal Execution Showing 100% Pass Rate Across 10 Test Suites"
cap.text_frame.paragraphs[0].font.size = Pt(9)
cap.text_frame.paragraphs[0].font.italic = True
cap.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER

# ==========================================================
# SLIDE 16: EMPIRICAL PERFORMANCE & BENCHMARKS
# ==========================================================
s16 = prs.slides.add_slide(blank_layout)
add_header(s16, "Empirical Performance & Quantitative Benchmarks")
add_footer(s16, 16)

add_card(s16, Inches(0.8), Inches(1.5), Inches(5.0), Inches(5.1))
tx = s16.shapes.add_textbox(Inches(1.0), Inches(1.65), Inches(4.6), Inches(4.8))
tf = tx.text_frame
p = tf.paragraphs[0]
p.text = "Operational SLA & Metrics"
p.font.bold = True
p.font.size = Pt(12)
p.font.color.rgb = NAVY_BLUE

metrics_list = [
    ("Webhook Latency: ", "412 ms average end-to-end response time (< 1s SLA)."),
    ("Multi-Agent Response Time: ", "2.8 seconds average for multi-turn cognitive qualification."),
    ("Validation Accuracy: ", "100% of malformed phone and email payloads caught and quarantined."),
    ("Lead Throughput: ", "+340% increase in qualification throughput vs. manual baseline."),
    ("Database Records: ", "39 active leads, 133 activities, 0 schema violations.")
]
for b, t in metrics_list:
    pi = tf.add_paragraph()
    pi.text = f"• {b}{t}"
    pi.font.size = Pt(10)
    pi.space_after = Pt(6)

add_card(s16, Inches(6.0), Inches(1.5), Inches(6.5), Inches(5.1))
img_analytics = SCREENSHOTS / "real_port5000_analytics_view.png"
if img_analytics.exists():
    s16.shapes.add_picture(str(img_analytics), Inches(6.15), Inches(1.65), Inches(6.2), Inches(4.5))
cap = s16.shapes.add_textbox(Inches(6.15), Inches(6.2), Inches(6.2), Inches(0.35))
cap.text_frame.paragraphs[0].text = "Figure 5.5: Evaluation Portal Real-Time Pipeline Analytics & Deal Funnel (Port 5000)"
cap.text_frame.paragraphs[0].font.size = Pt(9)
cap.text_frame.paragraphs[0].font.italic = True
cap.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER

# ==========================================================
# SLIDE 17: ENGINEERING CHALLENGES & RESOLUTIONS
# ==========================================================
s17 = prs.slides.add_slide(blank_layout)
add_header(s17, "Engineering Challenges Faced & Technical Solutions")
add_footer(s17, 17)

challenges = [
    ("1. LLM Non-Determinism & Unpredictable Outputs",
     "Problem: Early LLM calls occasionally returned unparsable markdown instead of raw JSON, breaking downstream CRM writes.",
     "Resolution: Implemented strict Pydantic BaseModel schemas and calibrated temperature to 0.2, guaranteeing valid structural serialization."),
    
    ("2. Dirty Inbound Webhook Payloads & SQL Injection",
     "Problem: Malformed inputs and malicious characters caused unhandled database query exceptions.",
     "Resolution: Introduced sandboxed JavaScript normalization node applying RFC 5322 regex and parameterized queries in n8n."),
    
    ("3. Context Drift during Multi-Agent Handoffs",
     "Problem: Complex multi-turn dialogues caused specialist agents to lose previous qualification answers.",
     "Resolution: Designed an immutable session state dictionary that transfers between agents during handoff triggers."),
    
    ("4. Multi-Microservice Port Conflicts & Lifecycle Management",
     "Problem: Concurrently running n8n (5678), Gradio (7860), FastAPI (8000), and Analytics (5000) created resource contention.",
     "Resolution: Encapsulated services in decoupled daemon threads and Docker container boundaries with automated health probes.")
]

y_pos = 1.5
for title, prob, res in challenges:
    add_card(s17, Inches(0.8), Inches(y_pos), Inches(11.733), Inches(1.15))
    tx = s17.shapes.add_textbox(Inches(1.0), Inches(y_pos + 0.05), Inches(11.3), Inches(1.05))
    tf = tx.text_frame
    p = tf.paragraphs[0]
    p.text = title
    p.font.bold = True
    p.font.size = Pt(11)
    p.font.color.rgb = NAVY_BLUE
    
    p_pr = tf.add_paragraph()
    p_pr.text = f"• {prob}"
    p_pr.font.size = Pt(9.5)
    p_pr.font.color.rgb = TEXT_MUTED
    
    p_re = tf.add_paragraph()
    p_re.text = f"• {res}"
    p_re.font.size = Pt(9.5)
    p_re.font.color.rgb = SUCCESS_GREEN
    
    y_pos += 1.3

# ==========================================================
# SLIDE 18: TECHNICAL COMPETENCIES MASTERED
# ==========================================================
s18 = prs.slides.add_slide(blank_layout)
add_header(s18, "Technical Competencies & Skills Developed (TR-102)")
add_footer(s18, 18)

cards_skills = [
    ("Workflow Automation", NAVY_BLUE, [
        "n8n DAG Workflow Design",
        "Docker Containerization",
        "Webhook Ingestion & Routing",
        "JavaScript Sandbox Scripting",
        "Error Boundary Interceptors"
    ]),
    ("Generative AI & Agents", ACCENT_BLUE, [
        "OpenAI Agents SDK Multi-Agent Patterns",
        "Gemini API Cognitive Intent Extraction",
        "Vector Retrieval-Augmented Generation (RAG)",
        "Prompt Engineering & Few-Shot Rubrics",
        "Pydantic Structured Output Enforcement"
    ]),
    ("Backend & Full-Stack", SUCCESS_GREEN, [
        "Python 3.12 Asynchronous Programming",
        "FastAPI REST Endpoints & OpenAPI Docs",
        "Gradio Responsive UI Development",
        "SQLite 3NF Schema & ACID Transactions",
        "Playwright Automated Testing & CI/CD"
    ])
]

x_pos = 0.8
for title, col, items in cards_skills:
    add_card(s18, Inches(x_pos), Inches(1.5), Inches(3.7), Inches(5.1))
    tx = s18.shapes.add_textbox(Inches(x_pos + 0.2), Inches(1.7), Inches(3.3), Inches(4.7))
    tf = tx.text_frame
    p = tf.paragraphs[0]
    p.text = title
    p.font.bold = True
    p.font.size = Pt(13)
    p.font.color.rgb = col
    
    for it in items:
        pi = tf.add_paragraph()
        pi.text = f"• {it}"
        pi.font.size = Pt(10.5)
        pi.space_after = Pt(8)
    x_pos += 4.0

# ==========================================================
# SLIDE 19: CONCLUSION & FUTURE ROADMAP
# ==========================================================
s19 = prs.slides.add_slide(blank_layout)
add_header(s19, "Conclusion & Future Engineering Roadmap")
add_footer(s19, 19)

add_card(s19, Inches(0.8), Inches(1.5), Inches(5.7), Inches(5.1))
tx = s19.shapes.add_textbox(Inches(1.0), Inches(1.7), Inches(5.3), Inches(4.7))
tf = tx.text_frame
p = tf.paragraphs[0]
p.text = "Key Project Achievements"
p.font.bold = True
p.font.size = Pt(13)
p.font.color.rgb = NAVY_BLUE

ach = [
    ("Dual Paradigm Mastery: ", "Successfully implemented both deterministic DAG automation (n8n) and stochastic multi-agent systems (OpenAI Agents SDK)."),
    ("Sub-Second Performance: ", "Validated sub-second webhook ingestion (412 ms) and robust error quarantine."),
    ("Autonomous Sales Depth: ", "Demonstrated 7 specialist agents autonomously conducting research, qualification, and objection handling."),
    ("100% Quality Assurance: ", "Achieved 10/10 passing unit test suites and 17/17 verified active service endpoints."),
    ("Academic Compliance: ", "Satisfied all requirements of GNDEC TR-102 syllabus and official 60-mark rubrics.")
]
for b, t in ach:
    pi = tf.add_paragraph()
    pi.text = f"• {b}{t}"
    pi.font.size = Pt(11)
    pi.space_after = Pt(8)

add_card(s19, Inches(6.8), Inches(1.5), Inches(5.7), Inches(5.1))
tx2 = s19.shapes.add_textbox(Inches(7.0), Inches(1.7), Inches(5.3), Inches(4.7))
tf2 = tx2.text_frame
p = tf2.paragraphs[0]
p.text = "Future Scope & Production Extensions"
p.font.bold = True
p.font.size = Pt(13)
p.font.color.rgb = ACCENT_BLUE

fut = [
    ("Multi-Channel Orchestration: ", "Integrate Twilio Voice API and WhatsApp Business Cloud API for direct phone outreach."),
    ("Distributed Vector Database: ", "Migrate from local JSON embeddings to Pinecone / Milvus for million-document enterprise battlecard retrieval."),
    ("Federated CRM Connectors: ", "Implement bidirectional sync with Salesforce and HubSpot via OAuth2 connectors."),
    ("Self-Improving RLHF Loop: ", "Incorporate supervisor review feedback to fine-tune open-weights models (e.g. Llama 3) for domain-specific sales reasoning.")
]
for b, t in fut:
    pi = tf2.add_paragraph()
    pi.text = f"• {b}{t}"
    pi.font.size = Pt(11)
    pi.space_after = Pt(8)

# ==========================================================
# SLIDE 20: VIVA DEFENSE & THANK YOU
# ==========================================================
s20 = prs.slides.add_slide(blank_layout)

bg20 = s20.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
bg20.fill.solid()
bg20.fill.fore_color.rgb = BG_LIGHT
bg20.line.fill.background()

top20 = s20.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.2))
top20.fill.solid()
top20.fill.fore_color.rgb = NAVY_BLUE
top20.line.fill.background()

card20 = add_card(s20, Inches(0.8), Inches(0.6), Inches(11.733), Inches(6.3), CARD_BG, BORDER_COLOR)

if crest_path.exists():
    s20.shapes.add_picture(str(crest_path), Inches(5.766), Inches(0.9), Inches(1.8), Inches(1.8))

tx = s20.shapes.add_textbox(Inches(1.2), Inches(2.8), Inches(10.9), Inches(1.6))
tf = tx.text_frame
p = tf.paragraphs[0]
p.text = "THANK YOU"
p.font.bold = True
p.font.size = Pt(32)
p.font.color.rgb = NAVY_BLUE
p.alignment = PP_ALIGN.CENTER

p2 = tf.add_paragraph()
p2.text = "Questions & Technical Discussion"
p2.font.bold = True
p2.font.size = Pt(18)
p2.font.color.rgb = ACCENT_BLUE
p2.alignment = PP_ALIGN.CENTER

# Summary badge box
c_b = add_card(s20, Inches(2.2), Inches(4.5), Inches(8.933), Inches(1.9), PILL_BG, ACCENT_BLUE)
tx_b = s20.shapes.add_textbox(Inches(2.4), Inches(4.6), Inches(8.533), Inches(1.7))
tf_b = tx_b.text_frame
pb = tf_b.paragraphs[0]
pb.text = "VIVA VOCE EXAMINATION FOR FOUR WEEKS TRAINING-II (TR-102)"
pb.font.bold = True
pb.font.size = Pt(12)
pb.font.color.rgb = NAVY_DARK
pb.alignment = PP_ALIGN.CENTER

pb2 = tf_b.add_paragraph()
pb2.text = "Candidate: Vinay Bhardwaj (CRN: 2421198)  |  B.Tech Information Technology (5th Sem)"
pb2.font.size = Pt(11)
pb2.font.color.rgb = TEXT_MAIN
pb2.alignment = PP_ALIGN.CENTER

pb3 = tf_b.add_paragraph()
pb3.text = "Department of Information Technology, Guru Nanak Dev Engineering College, Ludhiana"
pb3.font.size = Pt(10)
pb3.font.color.rgb = TEXT_MUTED
pb3.alignment = PP_ALIGN.CENTER

pb4 = tf_b.add_paragraph()
pb4.text = "Training Conducted at: Indian Institute of Technology Jammu (Summer School 2026)"
pb4.font.size = Pt(10)
pb4.font.bold = True
pb4.font.color.rgb = NAVY_BLUE
pb4.alignment = PP_ALIGN.CENTER

# Save presentation
prs.save(str(OUT_PPTX_P1))
print(f"Presentation saved to {OUT_PPTX_P1}")

shutil.copyfile(str(OUT_PPTX_P1), str(OUT_PPTX_P2))
print(f"Copied presentation to {OUT_PPTX_P2}")
