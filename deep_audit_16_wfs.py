import json

with open('docker_workflows_exported.json', 'r', encoding='utf-8') as f:
    wfs = {w.get('id'): w for w in json.load(f)}

wf_ids = [
    'WF01_SalesFlow_Lead_Capture',
    'WF02_SalesFlow_AI_Scoring',
    'WF03_SalesFlow_Rep_Assignment',
    'WF04_SalesFlow_Followups_Scheduler',
    'WF05_SalesFlow_Proposal_Approval',
    'WF06_SalesFlow_Analytics_Dashboard',
    'WF07_Capstone_Master_Orchestrator',
    'WF08_Capstone_Lead_Capture',
    'WF09_Capstone_Gemini_BANT',
    'WF10_Capstone_Rep_Routing',
    'WF11_Capstone_Nurture_Cadence',
    'WF12_Capstone_HITL_Approval',
    'WF13_Capstone_Executive_Analytics',
    'WF14_Capstone_Full_Platform',
    'WF15_Capstone_Live_Gemini_AI',
    'wswQhtAFsV2V3cI1'
]

print("AUDITING ALL 16 SALESFLOW & CAPSTONE WORKFLOWS:")
for wid in wf_ids:
    wf = wfs.get(wid)
    if not wf:
        print(f"MISSING: {wid}")
        continue
    name = wf.get('name')
    nodes = wf.get('nodes', [])
    conns = wf.get('connections', {})
    
    print(f"\n--- [{wid}] \"{name}\" ({len(nodes)} nodes) ---")
    
    # Check trigger
    triggers = [n['name'] for n in nodes if 'trigger' in n.get('type', '').lower() or 'webhook' in n.get('type', '').lower() or 'schedule' in n.get('type', '').lower()]
    print(f"Triggers: {triggers}")
    
    # Check responses
    responses = [n['name'] for n in nodes if 'respond' in n.get('type', '').lower() or 'response' in n.get('name', '').lower()]
    print(f"Responses: {responses}")
    
    # Check error handlers
    errors = [n['name'] for n in nodes if 'error' in n.get('type', '').lower() or 'error' in n.get('name', '').lower()]
    print(f"Error handling: {errors}")
    
    # Check node types
    types = [f"{n['name']} ({n['type']})" for n in nodes]
    print(f"Nodes & Types:\n  " + "\n  ".join(types))
