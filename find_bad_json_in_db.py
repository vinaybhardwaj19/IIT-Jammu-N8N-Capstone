import sqlite3
import json

conn = sqlite3.connect('n8n_database.sqlite')
cursor = conn.cursor()

cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = [r[0] for r in cursor.fetchall()]

print(f"Scanning {len(tables)} tables for JSON parse errors around position 3289...")

for tbl in tables:
    try:
        cursor.execute(f"PRAGMA table_info({tbl})")
        cols = [r[1] for r in cursor.fetchall()]
        cursor.execute(f"SELECT rowid, * FROM {tbl}")
        rows = cursor.fetchall()
        for r in rows:
            rowid = r[0]
            for col_idx, col_name in enumerate(cols):
                val = r[col_idx + 1]
                if isinstance(val, str) and len(val) >= 3200:
                    try:
                        json.loads(val)
                    except json.JSONDecodeError as err:
                        if abs(err.pos - 3289) < 20 or err.pos == 3289:
                            print(f"\n🚨 FOUND EXACT MATCH!")
                            print(f"Table: {tbl}, Column: {col_name}, RowId: {rowid}, Error pos: {err.pos}")
                            print(f"Message: {err.msg}")
                            print("Context around pos 3289:")
                            start = max(0, 3289 - 50)
                            end = min(len(val), 3289 + 50)
                            print(val[start:end])
                        elif "double-quoted" in str(err):
                            print(f"Candidate: Table {tbl}, Col {col_name}, RowId {rowid}, pos {err.pos}: {err}")
    except Exception as e:
        pass

conn.close()
print("\nScan complete.")
