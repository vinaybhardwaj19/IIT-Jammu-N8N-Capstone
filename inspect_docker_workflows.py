import json

with open('docker_workflows_exported.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

print(f"Total workflows exported: {len(data)}")
salesflow_wfs = []
other_wfs = []

for idx, wf in enumerate(data):
    name = wf.get('name', 'Unnamed')
    wf_id = wf.get('id', 'N/A')
    nodes = wf.get('nodes', [])
    active = wf.get('active', False)
    item = {
        'index': idx + 1,
        'id': wf_id,
        'name': name,
        'nodes_cnt': len(nodes),
        'active': active,
        'node_names': [n.get('name') for n in nodes]
    }
    if any(k in name.lower() for k in ['lead', 'score', 'rep', 'follow', 'proposal', 'dashboard', 'sales', 'bant', 'crm', 'enrich', 'outreach', 'slack']):
        salesflow_wfs.append(item)
    else:
        other_wfs.append(item)

print("\n--- Sales / SalesFlow Related Workflows in Docker ---")
for w in salesflow_wfs:
    print(f"#{w['index']} [{w['id']}] '{w['name']}' ({w['nodes_cnt']} nodes, active={w['active']})")

print("\n--- Other Workflows in Docker ---")
for w in other_wfs:
    print(f"#{w['index']} [{w['id']}] '{w['name']}' ({w['nodes_cnt']} nodes, active={w['active']})")
