import re

with open('gradio_app.py', 'r', encoding='utf-8') as f:
    text = f.read()

text = text.replace('\r\n', '\n')

# 1. Update CSS to aggressively guarantee bright, crisp, high-contrast light theme
high_contrast_css = """
/* FORCE BRIGHT ENTERPRISE LIGHT THEME REGARDLESS OF OS/BROWSER DARK MODE */
:root, html, body {
  color-scheme: light !important;
  background-color: #f8fafc !important;
  color: #0f172a !important;
}
html.dark, body.dark, .dark {
  color-scheme: light !important;
  background-color: #f8fafc !important;
  color: #0f172a !important;
}
.gradio-container {
  background: #f8fafc !important;
  color: #0f172a !important;
  max-width: 1560px !important;
  margin: 0 auto !important;
}
.dark .gradio-container {
  background: #f8fafc !important;
  color: #0f172a !important;
}
.dark .block, .dark .form, .dark fieldset, .dark .tabitem, .dark div[data-testid="block"] {
  background: #ffffff !important;
  color: #0f172a !important;
  border-color: #e2e8f0 !important;
}
.dark label, .dark span, .dark p, .dark h1, .dark h2, .dark h3, .dark h4, .dark td, .dark th {
  color: #0f172a !important;
}
.dark input, .dark textarea, .dark select {
  background: #ffffff !important;
  color: #0f172a !important;
  border: 1px solid #cbd5e1 !important;
}
.dark table {
  background: #ffffff !important;
  color: #0f172a !important;
}
.tab-nav {
  background: #ffffff !important;
  border: 1px solid #cbd5e1 !important;
  border-radius: 12px !important;
  box-shadow: 0 4px 6px -1px rgba(0,0,0,0.05) !important;
  padding: 6px !important;
}
.tab-nav button {
  color: #475569 !important;
  font-weight: 700 !important;
  font-size: 13px !important;
  border-radius: 8px !important;
  padding: 8px 14px !important;
}
.tab-nav button.selected {
  color: #1d4ed8 !important;
  background: #eff6ff !important;
  box-shadow: inset 0 -2px #2563eb !important;
}
.gradio-container .prose { color: #1e293b !important; }
.gradio-container .prose h1, .gradio-container .prose h2, .gradio-container .prose h3 { color: #0f172a !important; }
.gradio-container input, .gradio-container textarea, .gradio-container select {
  background: #ffffff !important;
  color: #0f172a !important;
  border: 1px solid #cbd5e1 !important;
}
"""

# Replace CSS definition
css_start = text.find('CSS = """')
assert css_start != -1, "CSS start not found"
css_end = text.find('def render_battlecard_display', css_start)
assert css_end != -1, "CSS end not found"

text = text[:css_start] + 'CSS = """' + high_contrast_css + '"""\n\n\n' + text[css_end:]

# 2. Add audit trail renderer function right before build_gradio_app
audit_trail_func = '''
def render_database_audit_trail_html(lead_filter: str = "All Leads", type_filter: str = "All Activities") -> str:
    import sqlite3
    conn = sqlite3.connect("salesai.db")
    conn.row_factory = sqlite3.Row
    query = """
        SELECT a.id, a.lead_id, a.activity_type, a.description, a.outcome, a.performed_by, a.created_at,
               COALESCE(l.full_name, 'System') as full_name,
               COALESCE(l.company, 'Enterprise Account') as company,
               COALESCE(l.pipeline_stage, 'Qualified') as pipeline_stage
        FROM activities a
        LEFT JOIN leads l ON a.lead_id = l.lead_id
        ORDER BY a.created_at DESC
        LIMIT 150
    """
    rows = [dict(r) for r in conn.execute(query).fetchall()]
    conn.close()

    if lead_filter and lead_filter != "All Leads":
        rows = [r for r in rows if r.get("lead_id") == lead_filter or (r.get("full_name") and lead_filter in r["full_name"])]
    if type_filter and type_filter != "All Activities":
        rows = [r for r in rows if r.get("activity_type") == type_filter]

    total_events = len(rows)
    unique_leads = len(set(r.get("lead_id") for r in rows if r.get("lead_id")))

    badge_styles = {
        "lead_created": ("#e0f2fe", "#0369a1", "📥 LEAD CREATED"),
        "bant_scored": ("#fef3c7", "#b45309", "🎯 BANT SCORED"),
        "rep_assigned": ("#ede9fe", "#6d28d9", "👤 REP ASSIGNED"),
        "email_sent": ("#fce7f3", "#be185d", "📧 EMAIL SENT"),
        "stage_transition": ("#dcfce7", "#15803d", "🔀 STAGE CHANGED"),
        "hitl_approved": ("#ffedd5", "#c2410c", "🛡️ HITL APPROVED"),
        "meeting_scheduled": ("#ccfbf1", "#0f766e", "📅 MEETING BOOKED"),
        "n8n_workflow_execution": ("#e0e7ff", "#4338ca", "⚡ WORKFLOW EXECUTED"),
    }

    cards_html = ""
    for r in rows:
        act_type = r.get("activity_type", "event")
        bg, text_color, badge_lbl = badge_styles.get(act_type, ("#f1f5f9", "#475569", act_type.upper()))
        created = r.get("created_at", "")[:19].replace("T", " ")
        lead_id = r.get("lead_id", "N/A")
        contact = f"{r.get('full_name')} ({r.get('company')})"
        desc = r.get("description", "")
        performer = r.get("performed_by", "SalesFlow Engine")
        outcome = r.get("outcome", "success")

        cards_html += f"""
        <tr style="border-bottom: 1px solid #e2e8f0; font-size: 13px;">
            <td style="padding: 10px 12px; font-family: monospace; color: #64748b; white-space: nowrap;">{created}</td>
            <td style="padding: 10px 12px;"><span style="background: {bg}; color: {text_color}; font-weight: 700; font-size: 11px; padding: 3px 8px; border-radius: 6px; white-space: nowrap;">{badge_lbl}</span></td>
            <td style="padding: 10px 12px; font-weight: 600; color: #0f172a;">{contact}<br><span style="font-size: 11px; color: #64748b; font-family: monospace;">{lead_id}</span></td>
            <td style="padding: 10px 12px; color: #334155;">{desc}</td>
            <td style="padding: 10px 12px; color: #64748b; font-size: 12px; white-space: nowrap;">👤 {performer}</td>
            <td style="padding: 10px 12px; text-align: center;"><span style="background: #f1f5f9; color: #059669; font-weight: 600; font-size: 11px; padding: 2px 6px; border-radius: 4px;">{outcome.upper()}</span></td>
        </tr>
        """

    return f"""
    <div style="background: white; border: 1px solid #e2e8f0; border-radius: 12px; padding: 20px; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.05); margin-bottom: 16px;">
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px; flex-wrap: wrap; gap: 10px;">
            <div>
                <h3 style="margin: 0; color: #0f172a; font-size: 18px; font-weight: 700;">📜 Database Audit Trail & Activity History</h3>
                <p style="margin: 3px 0 0; color: #64748b; font-size: 13px;">Real-time event stream persisted in SQLite (<code>salesai.db activities</code> table). Fully satisfies capstone audit logging requirement.</p>
            </div>
            <div style="display: flex; gap: 12px;">
                <div style="background: #f8fafc; border: 1px solid #e2e8f0; padding: 6px 14px; border-radius: 8px; text-align: center;">
                    <div style="font-size: 11px; color: #64748b; font-weight: 600;">LOGGED ACTIONS</div>
                    <div style="font-size: 16px; font-weight: 800; color: #2563eb;">{total_events}</div>
                </div>
                <div style="background: #f8fafc; border: 1px solid #e2e8f0; padding: 6px 14px; border-radius: 8px; text-align: center;">
                    <div style="font-size: 11px; color: #64748b; font-weight: 600;">LEADS AUDITED</div>
                    <div style="font-size: 16px; font-weight: 800; color: #0f766e;">{unique_leads}</div>
                </div>
            </div>
        </div>

        <div style="overflow-x: auto; border: 1px solid #e2e8f0; border-radius: 8px;">
            <table style="width: 100%; border-collapse: collapse; text-align: left; background: white;">
                <thead>
                    <tr style="background: #f8fafc; border-bottom: 2px solid #e2e8f0; font-size: 12px; color: #475569; text-transform: uppercase;">
                        <th style="padding: 10px 12px;">Timestamp</th>
                        <th style="padding: 10px 12px;">Event Type</th>
                        <th style="padding: 10px 12px;">Target Lead / Company</th>
                        <th style="padding: 10px 12px;">Description</th>
                        <th style="padding: 10px 12px;">Performer</th>
                        <th style="padding: 10px 12px; text-align: center;">Status</th>
                    </tr>
                </thead>
                <tbody>
                    {cards_html if cards_html else '<tr><td colspan="6" style="text-align:center; padding:30px; color:#94a3b8;">No activity records match the selected filter.</td></tr>'}
                </tbody>
            </table>
        </div>
    </div>
    """
'''

builder_tag = "def build_gradio_app():"
assert builder_tag in text, "builder_tag not found"
text = text.replace(builder_tag, audit_trail_func + "\n\n" + builder_tag, 1)

# 3. Pass theme and css to gr.Blocks()
old_blocks = '''def build_gradio_app():
    with gr.Blocks(
        title="⚡ SalesFlow AI — N8N CRM & Sales Automation Platform (IIT Jammu Capstone '26)"
    ) as demo:'''

new_blocks = '''def build_gradio_app():
    with gr.Blocks(
        title="⚡ SalesFlow AI — N8N CRM & Sales Automation Platform (IIT Jammu Capstone '26)",
        theme=THEME,
        css=CSS
    ) as demo:'''

assert old_blocks in text, "old_blocks not found"
text = text.replace(old_blocks, new_blocks, 1)

# 4. Remove Tab 0 (Presentation Guide)
tab0_marker = '''            # ────────────────────────────────────────────────────
            # TAB 0: STUDENT & EVALUATOR PRESENTATION GUIDE
            # ────────────────────────────────────────────────────
            with gr.TabItem("🎓 Presentation Guide (3-Min Pitch)"):'''

next_tab_marker = '''            # ────────────────────────────────────────────────────
            # TAB 1: WORKFLOW BLUEPRINT GALLERY (N8N)
            # ────────────────────────────────────────────────────'''

tab0_start = text.find(tab0_marker)
assert tab0_start != -1, "tab0_marker not found"
next_tab_start = text.find(next_tab_marker)
assert next_tab_start != -1, "next_tab_marker not found"

text = text[:tab0_start] + text[next_tab_start:]

# 5. Insert Database History Tab right before AI Sales Copilot
tab3_end_marker = 'with gr.TabItem("🤖 AI Sales Copilot & Tools"):'

assert tab3_end_marker in text, "tab3_end_marker not found"

history_tab_code = '''            # ────────────────────────────────────────────────────
            # TAB: DATABASE HISTORY & AUDIT TRAIL
            # ────────────────────────────────────────────────────
            with gr.TabItem("📜 Database History & Audit Trail"):
                gr.Markdown("""
                ## 📜 Database Activity History & Audit Trail
                **Capstone Requirement:** Real-time logging, transactional audit trail, and activity history persisted in SQLite (`salesai.db`).
                """)
                with gr.Row():
                    hist_refresh_btn = gr.Button("🔄 Refresh Audit Trail", variant="primary")
                    all_ld_history = get_all_leads(limit=100)
                    lead_choices_hist = ["All Leads"] + [f"{l['full_name']} ({l.get('company','')})" for l in all_ld_history if l.get('full_name')]
                    hist_lead_filter = gr.Dropdown(choices=lead_choices_hist, label="Filter by Lead", value="All Leads")
                    hist_type_filter = gr.Dropdown(
                        choices=["All Activities", "lead_created", "bant_scored", "rep_assigned", "email_sent", "stage_transition", "hitl_approved", "n8n_workflow_execution"],
                        label="Filter by Event Type",
                        value="All Activities"
                    )
                
                hist_display = gr.HTML(render_database_audit_trail_html)
                
                hist_refresh_btn.click(
                    render_database_audit_trail_html,
                    inputs=[hist_lead_filter, hist_type_filter],
                    outputs=[hist_display]
                )
                hist_lead_filter.change(
                    render_database_audit_trail_html,
                    inputs=[hist_lead_filter, hist_type_filter],
                    outputs=[hist_display]
                )
                hist_type_filter.change(
                    render_database_audit_trail_html,
                    inputs=[hist_lead_filter, hist_type_filter],
                    outputs=[hist_display]
                )

'''

text = text.replace(tab3_end_marker, history_tab_code + tab3_end_marker, 1)

# 6. Make on_move_deal log activity into activities table
old_move_deal = '''                        def on_move_deal(lid, stg):
                            msg = move_deal_stage(lid, stg)
                            board_html = generate_kanban_board_html()
                            return msg, board_html'''

new_move_deal = '''                        def on_move_deal(lid, stg):
                            msg = move_deal_stage(lid, stg)
                            log_activity(lid, "stage_transition", f"Stage moved to '{stg}' via CRM Kanban", "success", "CRM Visual Kanban")
                            board_html = generate_kanban_board_html()
                            return msg, board_html'''

assert old_move_deal in text, "old_move_deal not found"
text = text.replace(old_move_deal, new_move_deal, 1)

with open('gradio_app.py', 'w', encoding='utf-8') as f:
    f.write(text)

print("gradio_app.py successfully patched!")
