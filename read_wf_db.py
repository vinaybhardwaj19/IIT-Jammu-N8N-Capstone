import sqlite3
import json

conn = sqlite3.connect('n8n_database.sqlite')
c = conn.cursor()
c.execute("SELECT id, name, nodes, connections, active FROM workflow_entity WHERE id = 'WF01_SalesFlow_Lead_Capture'")
row = c.fetchone()
print('ID:', row[0])
print('Name:', row[1])
print('Active:', row[4])
nodes = json.loads(row[2])
print('Nodes count:', len(nodes))
for n in nodes:
    print('  Node:', n.get('name'), '| Type:', n.get('type'))
conns = json.loads(row[3])
print('Connections count:', len(conns))
conn.close()
