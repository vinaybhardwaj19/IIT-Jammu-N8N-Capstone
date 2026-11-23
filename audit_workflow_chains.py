import json

with open('docker_workflows_exported.json', 'r', encoding='utf-8') as f:
    workflows = json.load(f)

# Focus on SalesFlow and Capstone workflows
target_ids = [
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

wf_dict = {w.get('id'): w for w in workflows if w.get('id') in target_ids}

report = []

for wid in target_ids:
    w = wf_dict.get(wid)
    if not w:
        report.append(f"Workflow {wid} NOT FOUND")
        continue
    
    name = w.get('name')
    nodes = w.get('nodes', [])
    conns = w.get('connections', {})
    
    node_names = set(n.get('name') for n in nodes)
    
    # Identify incoming and outgoing connections
    outgoing = {n.get('name'): [] for n in nodes}
    incoming = {n.get('name'): [] for n in nodes}
    
    for src, outs in conns.items():
        for o_type, o_branches in outs.items():
            for b_idx, b in enumerate(o_branches):
                for target in b:
                    t_name = target.get('node')
                    if src in outgoing:
                        outgoing[src].append((t_name, o_type, b_idx))
                    if t_name in incoming:
                        incoming[t_name].append((src, o_type, b_idx))
                    elif t_name not in node_names:
                        report.append(f"[{wid}] BROKEN CONNECTION: '{src}' connects to non-existent node '{t_name}'!")

    # Check triggers
    trigger_nodes = [n for n in nodes if 'trigger' in n.get('type', '').lower() or 'webhook' in n.get('type', '').lower() or 'schedule' in n.get('type', '').lower()]
    
    # Check disconnected nodes (not a trigger and no incoming, or intermediate node with no outgoing)
    orphaned_nodes = []
    dead_end_nodes = []
    
    for n in nodes:
        nname = n.get('name')
        ntype = n.get('type', '')
        is_trigger = 'trigger' in ntype.lower() or 'webhook' in ntype.lower() or 'schedule' in ntype.lower()
        is_end_node = any(e in nname.lower() or e in ntype.lower() for e in ['respond', 'response', 'alert', 'notification', 'slack', 'email', 'gmail', 'logger', 'stop', 'dispatcher'])
        
        if not incoming[nname] and not is_trigger:
            orphaned_nodes.append(nname)
        if not outgoing[nname] and not is_end_node:
            dead_end_nodes.append(nname)

    # Check error handling
    has_error_trigger = any('errortrigger' in n.get('type', '').lower() or 'error' in n.get('name', '').lower() for n in nodes)

    report.append(f"\n=======================================================")
    report.append(f"Workflow ID: {wid}")
    report.append(f"Name: {name} (Active: {w.get('active')})")
    report.append(f"Total Nodes: {len(nodes)} | Connections: {len(conns)}")
    report.append(f"Triggers: {[t.get('name') for t in trigger_nodes]}")
    if orphaned_nodes:
        report.append(f"⚠️ ORPHANED NODES (no incoming): {orphaned_nodes}")
    if dead_end_nodes:
        report.append(f"⚠️ DEAD END NODES (unexpected terminal): {dead_end_nodes}")
    report.append(f"Error handling present: {has_error_trigger}")
    
    # List node execution chain
    report.append("Nodes List:")
    for idx, n in enumerate(nodes):
        pos = n.get('position', [0, 0])
        report.append(f"  {idx+1}. [{n.get('type')}] '{n.get('name')}' @ pos {pos}")

print("\n".join(report))
