# 1. Fix revops_engine.py line 214 indentation
revops_path = 'Tab2_SalesAI_Agents/src/tools/revops_engine.py'
with open(revops_path, 'r', encoding='utf-8') as f:
    text = f.read()

text = text.replace('\r\n', '\n')
old_line = '        html_card = f"""'
new_line = '    html_card = f"""'

assert old_line in text, "old_line in revops_engine not found"
text = text.replace(old_line, new_line, 1)

with open(revops_path, 'w', encoding='utf-8') as f:
    f.write(text)

print("revops_engine.py indentation fixed!")

# 2. Fix imports in gradio_app.py
with open('gradio_app.py', 'r', encoding='utf-8') as f:
    app_text = f.read()

app_text = app_text.replace('\r\n', '\n')

old_import = 'from tools.crm_database import get_all_leads, get_pipeline_stats, upsert_lead, get_lead, init_database, mark_email_sent, estimate_deal_amount'
new_import = 'from tools.crm_database import get_all_leads, get_pipeline_stats, upsert_lead, get_lead, init_database, mark_email_sent, estimate_deal_amount, log_activity, get_activities, update_lead_stage'

assert old_import in app_text, "old_import in gradio_app not found"
app_text = app_text.replace(old_import, new_import, 1)

with open('gradio_app.py', 'w', encoding='utf-8') as f:
    f.write(app_text)

print("gradio_app.py imports fixed!")
