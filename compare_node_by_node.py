import json
import os

with open('docker_workflows_exported.json', 'r', encoding='utf-8') as f:
    docker_wfs = {w.get('id'): w for w in json.load(f)}

pairs = [
    ('WF01_SalesFlow_Lead_Capture', '01_lead_capture_registration.json'),
    ('WF02_SalesFlow_AI_Scoring', '02_ai_lead_scoring_qualification.json'),
    ('WF03_SalesFlow_Rep_Assignment', '03_sales_rep_assignment_crm.json'),
    ('WF04_SalesFlow_Followups_Scheduler', '04_automated_followup_meeting_scheduler.json'),
    ('WF05_SalesFlow_Proposal_Approval', '05_proposal_generation_human_approval.json'),
    ('WF06_SalesFlow_Analytics_Dashboard', '06_sales_dashboard_analytics_report.json'),
]

folder = os.path.join("Tab1_SalesFlow_N8N", "workflows")

for d_id, l_file in pairs:
    d_wf = docker_wfs.get(d_id, {})
    l_path = os.path.join(folder, l_file)
    with open(l_path, 'r', encoding='utf-8') as f:
        l_wf = json.load(f)
    
    print("=" * 60)
    print(f"COMPARING: {d_id} vs {l_file}")
    print(f"Docker Name: '{d_wf.get('name')}' (Nodes: {len(d_wf.get('nodes', []))})")
    print(f"Local Name:  '{l_wf.get('name')}' (Nodes: {len(l_wf.get('nodes', []))})")
    
    d_nodes = {n.get('name'): n for n in d_wf.get('nodes', [])}
    l_nodes = {n.get('name'): n for n in l_wf.get('nodes', [])}
    
    only_in_docker = set(d_nodes.keys()) - set(l_nodes.keys())
    only_in_local = set(l_nodes.keys()) - set(d_nodes.keys())
    common = set(d_nodes.keys()) & set(l_nodes.keys())
    
    print(f"Common nodes ({len(common)}): {sorted(list(common))}")
    if only_in_docker:
        print(f"Only in Docker ({len(only_in_docker)}): {sorted(list(only_in_docker))}")
    if only_in_local:
        print(f"Only in Local  ({len(only_in_local)}): {sorted(list(only_in_local))}")
    
    # Check node types and connections in both
    print("\nLocal nodes detail:")
    for n in l_wf.get('nodes', []):
        print(f"  [Local] {n.get('name')} | Type: {n.get('type')}")
    print("\nDocker nodes detail:")
    for n in d_wf.get('nodes', []):
        print(f"  [Docker] {n.get('name')} | Type: {n.get('type')}")
