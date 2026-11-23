import json

with open('docker_workflows_exported.json', 'r', encoding='utf-8') as f:
    docker_wfs = {w.get('id'): w for w in json.load(f)}

wf_keys = [
    'WF01_SalesFlow_Lead_Capture',
    'WF02_SalesFlow_AI_Scoring',
    'WF03_SalesFlow_Rep_Assignment',
    'WF04_SalesFlow_Followups_Scheduler',
    'WF05_SalesFlow_Proposal_Approval',
    'WF06_SalesFlow_Analytics_Dashboard',
    'WF07_Capstone_Master_Orchestrator',
    'WF14_Capstone_Full_Platform',
    'WF15_Capstone_Live_Gemini_AI',
]

for k in wf_keys:
    wf = docker_wfs.get(k)
    if not wf:
        print(f"NOT FOUND: {k}")
        continue
    print(f"\n==================== {k} : {wf.get('name')} ====================")
    nodes = {n['name']: n for n in wf.get('nodes', [])}
    conns = wf.get('connections', {})
    
    print(f"Total nodes: {len(nodes)}")
    for nname, n in nodes.items():
        print(f"  Node: '{nname}' | Type: {n.get('type')}")
        # check parameters
        params = n.get('parameters', {})
        if 'jsCode' in params:
            code_snippet = params['jsCode'].strip().split('\n')[0][:80]
            print(f"       Code: {code_snippet}...")
        elif 'path' in params:
            print(f"       Webhook path: {params.get('path')}")
        elif 'url' in params:
            print(f"       HTTP URL: {params.get('url')}")
    
    print("\n  Connections (Routing Flow):")
    for src, targets in conns.items():
        for out_type, out_list in targets.items():
            for branch_idx, branch in enumerate(out_list):
                for dest in branch:
                    print(f"    {src} --> [{out_type} #{branch_idx}] --> {dest.get('node')}")
