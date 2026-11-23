import sqlite3
import datetime

conn = sqlite3.connect('salesai.db')
conn.row_factory = sqlite3.Row
cur = conn.cursor()

leads = cur.execute('SELECT * FROM leads').fetchall()
print(f'Total leads to seed history for: {len(leads)}')

for l in leads:
    lid = l['lead_id']
    name = l['full_name']
    company = l['company']
    stage = l['pipeline_stage']
    score = l['composite_score'] or 75
    rep = l['assigned_to'] or 'Sarah Jenkins (Senior AE)'
    
    existing = cur.execute('SELECT COUNT(*) FROM activities WHERE lead_id = ?', (lid,)).fetchone()[0]
    if existing < 2:
        t0 = (datetime.datetime.now() - datetime.timedelta(hours=48)).isoformat()
        cur.execute('''
            INSERT INTO activities (lead_id, activity_type, description, outcome, performed_by, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (lid, 'lead_created', f'Inbound inquiry captured for {name} ({company}) via N8N Webhook', 'success', 'WF-01 Lead Capture', t0))
        
        t1 = (datetime.datetime.now() - datetime.timedelta(hours=47, minutes=58)).isoformat()
        cur.execute('''
            INSERT INTO activities (lead_id, activity_type, description, outcome, performed_by, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (lid, 'bant_scored', f'AI BANT Qualification completed: Score {score}/100. Deal size estimated.', 'qualified' if score >= 60 else 'nurture', 'WF-02 BANT Engine', t1))
        
        t2 = (datetime.datetime.now() - datetime.timedelta(hours=47, minutes=55)).isoformat()
        cur.execute('''
            INSERT INTO activities (lead_id, activity_type, description, outcome, performed_by, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (lid, 'rep_assigned', f'High-value account routed to {rep}. Slack alert emitted to #hot-leads.', 'assigned', 'WF-03 Rep Routing', t2))
        
        t3 = (datetime.datetime.now() - datetime.timedelta(hours=24)).isoformat()
        cur.execute('''
            INSERT INTO activities (lead_id, activity_type, description, outcome, performed_by, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (lid, 'email_sent', f'5-Touch Cadence Step 1 sent to {l["email"]}: Personalized Pitch + Calendar Link', 'delivered', 'WF-04 Outreach Cadence', t3))
        
        if stage in ('Qualified', 'Proposal Sent', 'Closed Won'):
            t4 = (datetime.datetime.now() - datetime.timedelta(hours=12)).isoformat()
            cur.execute('''
                INSERT INTO activities (lead_id, activity_type, description, outcome, performed_by, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (lid, 'stage_transition', f'Deal advanced to stage "{stage}". RevOps pipeline updated.', 'updated', 'CRM Visual Kanban', t4))
            
        if stage in ('Proposal Sent', 'Closed Won'):
            t5 = (datetime.datetime.now() - datetime.timedelta(hours=4)).isoformat()
            cur.execute('''
                INSERT INTO activities (lead_id, activity_type, description, outcome, performed_by, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (lid, 'hitl_approved', f'Proposal commercial terms & 10% volume discount reviewed and signed off by Sales Manager', 'approved', 'WF-05 HITL Gate', t5))

conn.commit()
total_act = cur.execute('SELECT COUNT(*) FROM activities').fetchone()[0]
print(f'Total activities in database after seeding: {total_act}')
conn.close()
