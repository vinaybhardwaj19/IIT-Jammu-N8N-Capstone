import re
import sys

sys.stdout.reconfigure(encoding='utf-8')

with open('gradio_app.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

print("ALL TABS, SUBTABS, AND ACCORDIONS:")
for i, line in enumerate(lines):
    if any(k in line for k in ['gr.Accordion', 'gr.TabItem', 'gr.Tab(']):
        print(f"Line {i+1}: {line.strip()}")
