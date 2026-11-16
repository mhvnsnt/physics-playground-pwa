"""List all connected components of the throat sim mesh: size, centroid,
distance from the throat centre, and pin-weight stats per component.
Writes to diag_components.txt with explicit flush.
Usage: blender -b -t 1 -noaudio --python diag_components.py"""
import bpy, os, json
from collections import deque
from mathutils import Vector

W = "/home/hatch/workspace/adri-deform-work"
PROG = open(os.path.join(W, "diag_components.txt"), "w")

def log(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    PROG.write(s + "\n"); PROG.flush()

log("START diag_components")
bpy.ops.wm.open_mainfile(filepath=os.path.join(W, "adri_deform_work3.blend"),
                         load_ui=False)
log("OPENED")
lm = json.load(open(os.path.join(W, "landmarks.json")))
centre = Vector(lm["areas"][0]["centre"]) if lm["areas"][0]["name"] == "throat" else None
for a in lm["areas"]:
    if a["name"] == "throat":
        centre = Vector(a["centre"]); rad = a["radius"]
log("THROAT_CENTRE", tuple(round(v, 4) for v in centre), "radius", rad)
sim = bpy.data.objects["Adri Mesh.throat_sim"]
pin = sim.vertex_groups["pin"]
adj = {i: set() for i in range(len(sim.data.vertices))}
for e in sim.data.edges:
    adj[e.vertices[0]].add(e.vertices[1])
    adj[e.vertices[1]].add(e.vertices[0])
seen = set(); comps = []
for i in range(len(sim.data.vertices)):
    if i in seen or not adj[i]:
        if i not in seen and not adj[i]:
            seen.add(i)
            comps.append([i])
        continue
    q = deque([i]); seen.add(i); comp = []
    while q:
        u = q.popleft(); comp.append(u)
        for nb in adj[u]:
            if nb not in seen:
                seen.add(nb); q.append(nb)
    comps.append(comp)
comps.sort(key=len, reverse=True)
log("COMPONENTS", len(comps))
for ci, comp in enumerate(comps):
    pts = [Vector(sim.data.vertices[i].co) for i in comp]
    cen = sum(pts, Vector()) / len(pts)
    dist = (cen - centre).length
    ws = []
    for i in comp:
        try:
            ws.append(pin.weight(i))
        except Exception:
            ws.append(0.0)
    n1 = sum(1 for w in ws if w >= 0.99)
    n0 = sum(1 for w in ws if w <= 0.01)
    log(f"COMP {ci} size={len(comp)} centroid=({cen.x:.3f},{cen.y:.3f},{cen.z:.3f}) "
        f"dist_centre={dist:.3f} pinned={n1} unpinned={n0} mean_w={sum(ws)/len(ws):.3f}")
log("DIAG_COMPONENTS_DONE")
PROG.close()
