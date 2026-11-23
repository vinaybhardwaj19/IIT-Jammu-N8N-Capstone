import json

with open('docker_workflows_exported.json', 'r', encoding='utf-8') as f:
    wfs = {w.get('id'): w for w in json.load(f)}

for i in range(7, 14):
    wid = f"WF{i:02d}_Capstone_"
    # find matching
    matched = [k for k in wfs.keys() if wid in k]
    if not matched:
        continue
    k = matched[0]
    wf = wfs[k]
    print(f"\n================ {k} ({wf.get('name')}) ================")
    nodes = {n['name']: n for n in wf.get('nodes', [])}
    print(f"Nodes ({len(nodes)}): {list(nodes.keys())}")
    conns = wf.get('connections', {})
    print("Connections:")
    for src, outs in conns.items():
        print(" ", src, "->", outs)
