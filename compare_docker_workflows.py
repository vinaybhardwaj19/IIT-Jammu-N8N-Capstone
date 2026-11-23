import json

with open('docker_workflows_exported.json', 'r', encoding='utf-8') as f:
    docker_wfs = json.load(f)

salesflow_ids = [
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
    'WF16_Interactive_AI_Agent',
    'wswQhtAFsV2V3cI1',
    'mWTqaeU0jAzRZokO'
]

print("=== INSPECTING KEY SALESFLOW WORKFLOWS IN DOCKER ===")
for wf in docker_wfs:
    if wf.get('id') in salesflow_ids:
        print(f"\nWorkflow ID: {wf.get('id')} | Name: '{wf.get('name')}' | Active: {wf.get('active')}")
        nodes = wf.get('nodes', [])
        conns = wf.get('connections', {})
        print(f"Total Nodes: {len(nodes)} | Connections: {len(conns)}")
        for n in nodes:
            ntype = n.get('type')
            nname = n.get('name')
            # check parameters
            params = n.get('parameters', {})
            print(f"  - [{n.get('id')}] {nname} ({ntype})")
