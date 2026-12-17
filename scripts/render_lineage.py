"""Render the dbt lineage as a readable image (needs graphviz `dot`).
usage: python scripts/render_lineage.py retail_dbt/target/manifest.json out.jpg"""
import json, subprocess, sys
m = json.load(open(sys.argv[1])); out = sys.argv[2]
COL = {"source": "#9aa3ad", "seed": "#b5a27a", "staging": "#7db4dd", "intermediate": "#6cc197",
       "marts": "#f0a550", "metrics": "#a89bdf"}
def layer(n):
    t = n["resource_type"]
    if t in ("source", "seed"): return t
    p = n["path"].split("/")[0] if "/" in n["path"] else ""
    return p if p in COL else "metrics"
nodes = {k: v for k, v in {**m["nodes"], **m["sources"]}.items() if v["resource_type"] in ("model", "seed", "source")}
nodes = {k: v for k, v in nodes.items() if "time_spine" not in v["name"]}
lines = ['digraph G { rankdir=TB; bgcolor="white"; nodesep=0.15; ranksep=0.7; dpi=150;',
         'node [shape=box style="rounded,filled" fontname="Helvetica" fontsize=15 margin="0.14,0.07" penwidth=0];',
         'edge [color="#8a96a3" arrowsize=0.6];']
for k, v in nodes.items():
    l = layer(v); name = v["name"] if v["resource_type"] != "source" else f'{v["source_name"]}.{v["name"]}'
    fc = "white" if l in () else "#1b2733"
    lines.append(f'"{k}" [label="{name}" fillcolor="{COL[l]}" fontcolor="{fc}"];')
for k, v in nodes.items():
    for d in m["child_map"].get(k, []):
        if d in nodes: lines.append(f'"{k}" -> "{d}";')
lines.append('mf [label="MetricFlow\\n15 headline metrics" fillcolor="#a89bdf" shape=box fontsize=14];')
lines.append('ev [label="Evidence dashboards\\n(5 pages)" fillcolor="#e9edf1" fontsize=14];')
for k, v in nodes.items():
    if layer(v) == "marts" and v["name"].startswith(("fct_", "dim_")): lines.append(f'"{k}" -> mf [color="#c9c2e8"];')
lines.append('mf -> ev; }')
# legend
lines.insert(1, 'labelloc=t; fontname="Helvetica-Bold"; fontsize=20; label="Retail data stack: lineage from raw sources to dashboards\\n ";')
p = subprocess.run(["dot", "-Tpng"], input="\n".join(lines).encode(), capture_output=True, check=True)
open(out.replace(".jpg", ".png"), "wb").write(p.stdout)
from PIL import Image
im = Image.open(out.replace(".jpg", ".png")).convert("RGB"); im.save(out, quality=90)
print(im.size)
