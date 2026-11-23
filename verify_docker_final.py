import json

with open('docker_workflows_final_check.json', 'r', encoding='utf-8') as f:
    wfs = {w.get('id'): w for w in json.load(f)}

print("================ FINAL AUDIT OF DOCKER WORKFLOWS ================")
for wid in ['WF01_SalesFlow_Lead_Capture', 'WF02_SalesFlow_AI_Scoring', 'WF03_SalesFlow_Rep_Assignment', 'WF04_SalesFlow_Followups_Scheduler', 'WF05_SalesFlow_Proposal_Approval', 'WF06_SalesFlow_Analytics_Dashboard']:
    wf = wfs.get(wid)
    nodes = wf.get('nodes', [])
    conns = wf.get('connections', {})
    print(f"\nWorkflow: [{wid}] \"{wf.get('name')}\"")
    print(f"Active: {wf.get('active')} | Nodes: {len(nodes)} | Connections: {len(conns)}")
    for idx, n in enumerate(nodes):
        print(f"   {idx+1}. {n.get('name')} ({n.get('type')}) @ pos {n.get('position')}")
