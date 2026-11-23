import sqlite3

conn = sqlite3.connect('n8n_database.sqlite')
c = conn.cursor()
c.execute("SELECT * FROM shared_workflow WHERE workflowId = 'WF01_SalesFlow_Lead_Capture'")
print('Shared workflow WF01:', c.fetchall())

c.execute("PRAGMA table_info(shared_workflow)")
print('shared_workflow cols:', [r[1] for r in c.fetchall()])

conn.close()
