import sqlite3
import json

conn = sqlite3.connect('n8n_database.sqlite')
c = conn.cursor()
c.execute("SELECT id, name, nodes, connections, settings FROM workflow_entity")

for row in c.fetchall():
    wid, name, nodes, conns, settings = row
    for field_name, val in [('nodes', nodes), ('connections', conns), ('settings', settings)]:
        if val is not None:
            try:
                json.loads(val)
            except Exception as e:
                print(f"❌ Workflow [{wid}] '{name}' has INVALID JSON in {field_name}: {e}")

print("Validation of all workflows in n8n_database.sqlite finished.")
conn.close()
