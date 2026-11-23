import os
import json

folder = os.path.join("Tab1_SalesFlow_N8N", "workflows")
files = os.listdir(folder)
print(f"Files in {folder}:")
for f in sorted(files):
    if f.endswith('.json'):
        p = os.path.join(folder, f)
        with open(p, 'r', encoding='utf-8') as fp:
            d = json.load(fp)
        nodes = d.get('nodes', [])
        connections = d.get('connections', {})
        print(f"File: {f} | Name: '{d.get('name')}' | Nodes: {len(nodes)} | Connections: {len(connections)}")
        for n in nodes:
            print(f"   - {n.get('name')} ({n.get('type')})")
