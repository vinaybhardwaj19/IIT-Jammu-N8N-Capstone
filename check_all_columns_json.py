import sqlite3
import json

conn = sqlite3.connect('n8n_database.sqlite')
c = conn.cursor()
c.execute("PRAGMA table_info(workflow_entity)")
cols = [r[1] for r in c.fetchall()]

c.execute("SELECT * FROM workflow_entity")
rows = c.fetchall()

for row in rows:
    wid = row[0]
    name = row[1]
    for col_idx, col_name in enumerate(cols):
        val = row[col_idx]
        if isinstance(val, str) and (val.startswith('{') or val.startswith('[')):
            try:
                json.loads(val)
            except Exception as e:
                print(f"❌ WF [{wid}] '{name}' column '{col_name}' INVALID JSON: {e}")
                print("   Value snippet around error:", val[max(0, 3250):3350])

conn.close()
