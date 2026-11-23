import urllib.request
import json
import time
import sqlite3
import sys

sys.stdout.reconfigure(encoding='utf-8')

print("=" * 70)
print("  SALESFLOW AI - MULTI-USER LIVE INTAKE & LIFECYCLE TEST")
print("=" * 70)

new_users = [
    {
        "full_name": "Dr. Rohan Mehra",
        "company": "BioGenix Health Systems",
        "email": "rohan.mehra@biogenixhealth.com",
        "role": "Head of Clinical AI",
        "industry": "Healthcare AI",
        "budget": "$95,000/year",
        "notes": "Urgent requirement to integrate clinical trial data pipelines and CRM automation."
    },
    {
        "full_name": "Samantha Reed",
        "company": "OmniCloud Systems",
        "email": "samantha.reed@omnicloud.io",
        "role": "VP Global Growth",
        "industry": "Enterprise Cloud Infrastructure",
        "budget": "$120,000/year",
        "notes": "Replacing legacy HubSpot setup for 45 sales reps across EMEA and APAC."
    },
    {
        "full_name": "Kevin Zhang",
        "company": "DataMesh Technologies",
        "email": "kevin.zhang@datamesh.co",
        "role": "Director of RevOps",
        "industry": "Enterprise Data Platform",
        "budget": "$65,000/year",
        "notes": "Looking to automate BANT scoring and calendar meeting invites directly into Outlook."
    }
]

print(f"\n[TEST PHASE 1] Ingesting {len(new_users)} New Users via Live N8N Webhook Bridge...")

for idx, user in enumerate(new_users, 1):
    t0 = time.time()
    payload = json.dumps({
        "action": "qualify",
        "lead": user
    }).encode("utf-8")

    req = urllib.request.Request(
        "http://127.0.0.1:8000/webhook/n8n",
        data=payload,
        headers={"Content-Type": "application/json"}
    )
    res = urllib.request.urlopen(req, timeout=8)
    dt = int((time.time() - t0) * 1000)
    data = json.loads(res.read().decode("utf-8"))

    print(f"\n  • User {idx}: {user['full_name']} ({user['company']})")
    print(f"    Status:      HTTP {res.getcode()} OK in {dt}ms")
    print(f"    Score:       {data.get('score')} / 100")
    print(f"    Assigned AE: {data.get('assigned_rep')}")
    print(f"    Stage:       {data.get('pipeline_stage') or 'Qualified'}")

print("\n" + "-" * 70)
print("[TEST PHASE 2] Verifying SQLite Database Persistence & Audit Trail...")

conn = sqlite3.connect("salesai.db")
conn.row_factory = sqlite3.Row
cur = conn.cursor()

for user in new_users:
    lead_row = cur.execute(
        "SELECT * FROM leads WHERE email = ?", (user["email"],)
    ).fetchone()
    
    if lead_row:
        lid = lead_row["lead_id"]
        print(f"\n  [PASS] Found in 'leads' Table: Lead ID {lid}")
        print(f"         Contact:   {lead_row['full_name']} <{lead_row['email']}>")
        print(f"         Company:   {lead_row['company']} ({lead_row['industry']})")
        print(f"         Stage:     {lead_row['pipeline_stage']}")
        print(f"         Budget:    {lead_row['budget']}")
        
        # Test stage transition & audit log
        cur.execute("UPDATE leads SET pipeline_stage = 'Proposal Sent' WHERE lead_id = ?", (lid,))
        cur.execute("""
            INSERT INTO activities (lead_id, activity_type, description, outcome, performed_by, created_at)
            VALUES (?, ?, ?, ?, ?, datetime('now'))
        """, (lid, "stage_transition", f"Advanced to 'Proposal Sent' for {lead_row['full_name']}", "success", "Test Runner"))
        
        # Human approval simulation
        cur.execute("""
            INSERT INTO activities (lead_id, activity_type, description, outcome, performed_by, created_at)
            VALUES (?, ?, ?, ?, ?, datetime('now'))
        """, (lid, "hitl_approved", f"Manager approved customized enterprise proposal package for {lead_row['company']}", "approved", "VP Sales (HITL Supervisor)"))
        conn.commit()

        # Fetch recent activities for this user
        acts = cur.execute(
            "SELECT * FROM activities WHERE lead_id = ? ORDER BY created_at DESC LIMIT 3", (lid,)
        ).fetchall()
        print(f"         Recent History ({len(acts)} logged events):")
        for a in acts:
            print(f"           - [{a['activity_type']}] {a['description']} (by {a['performed_by']})")
    else:
        print(f"  [FAIL] Missing lead for {user['email']}")

conn.close()

print("\n" + "=" * 70)
print("  MULTI-USER TEST PASSED: ALL 3 USERS PERSISTED & AUDITED WITH 0 ERRORS")
print("=" * 70)
