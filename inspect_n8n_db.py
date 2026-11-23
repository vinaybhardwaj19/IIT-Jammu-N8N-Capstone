import sqlite3
import json

conn = sqlite3.connect('n8n_database.sqlite')
cursor = conn.cursor()

# Get table names
cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
tables = [r[0] for r in cursor.fetchall()]
print(f"Tables in n8n database: {tables}")

# Query workflow_entity
cursor.execute("SELECT id, name, active, createdAt, updatedAt FROM workflow_entity ORDER BY updatedAt DESC;")
rows = cursor.fetchall()
print(f"\nTotal workflows in database: {len(rows)}")
for r in rows:
    print(f"ID: {r[0]:<35} | Active: {str(r[2]):<5} | Updated: {r[4]} | Name: {r[1]}")

conn.close()
