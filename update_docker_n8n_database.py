"""
update_docker_n8n_database.py
Updates WF01 through WF06 directly in n8n_database.sqlite with full nodes, connections, and metadata,
then copies it back to the Docker container and restarts n8n.
"""

import sqlite3
import json
import os
from datetime import datetime

from build_updated_workflows import (
    build_wf01, build_wf02, build_wf03,
    build_wf04, build_wf05, build_wf06
)

def update_database():
    db_path = "n8n_database.sqlite"
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    
    workflows = [
        build_wf01(),
        build_wf02(),
        build_wf03(),
        build_wf04(),
        build_wf05(),
        build_wf06()
    ]
    
    now_str = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
    
    for wf in workflows:
        wf_id = wf["id"]
        name = wf["name"]
        nodes_json = json.dumps(wf["nodes"])
        conns_json = json.dumps(wf["connections"])
        settings_json = json.dumps(wf.get("settings", {"executionOrder": "v1"}))
        active = 1 if wf.get("active", True) else 0
        
        # Check if exists
        c.execute("SELECT id FROM workflow_entity WHERE id = ?", (wf_id,))
        exists = c.fetchone()
        
        if exists:
            c.execute("""
                UPDATE workflow_entity
                SET name = ?, active = ?, nodes = ?, connections = ?, settings = ?, updatedAt = ?
                WHERE id = ?
            """, (name, active, nodes_json, conns_json, settings_json, now_str, wf_id))
            print(f"✓ Updated existing workflow in DB: [{wf_id}] '{name}' ({len(wf['nodes'])} nodes)")
        else:
            c.execute("""
                INSERT INTO workflow_entity (id, name, active, nodes, connections, settings, createdAt, updatedAt)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (wf_id, name, active, nodes_json, conns_json, settings_json, now_str, now_str))
            print(f"✓ Inserted new workflow in DB: [{wf_id}] '{name}' ({len(wf['nodes'])} nodes)")
            
            # Ensure shared_workflow entry
            c.execute("""
                INSERT OR IGNORE INTO shared_workflow (workflowId, projectId, role, createdAt, updatedAt)
                VALUES (?, '6yixYzPgIhVbjOg0', 'workflow:owner', ?, ?)
            """, (wf_id, now_str, now_str))
    
    conn.commit()
    conn.close()
    print("Database updates committed successfully.")

if __name__ == "__main__":
    update_database()
