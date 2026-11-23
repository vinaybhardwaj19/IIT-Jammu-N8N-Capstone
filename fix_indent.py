with open('gradio_app.py', 'r', encoding='utf-8') as f:
    text = f.read()

text = text.replace('\r\n', '\n')

old_line = '\nwith gr.TabItem("🤖 AI Sales Copilot & Tools"):'
new_line = '\n            with gr.TabItem("🤖 AI Sales Copilot & Tools"):'

assert old_line in text, "old_line not found"
text = text.replace(old_line, new_line, 1)

old_dup = '''            # ────────────────────────────────────────────────────
            # TAB 5: AI SALES COPILOT & TOOLS
            # ────────────────────────────────────────────────────
                        # ────────────────────────────────────────────────────
            # TAB: DATABASE HISTORY & AUDIT TRAIL
            # ────────────────────────────────────────────────────'''

new_dup = '''            # ────────────────────────────────────────────────────
            # TAB: DATABASE HISTORY & AUDIT TRAIL
            # ────────────────────────────────────────────────────'''

if old_dup in text:
    text = text.replace(old_dup, new_dup, 1)

with open('gradio_app.py', 'w', encoding='utf-8') as f:
    f.write(text)

print("Indentation fixed successfully!")
