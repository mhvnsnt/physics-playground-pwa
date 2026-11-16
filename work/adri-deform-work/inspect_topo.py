"""Check sim-mesh topology: are the sim meshes real connected sheets or
loose verts / point clouds? Prints vert/edge/face counts, loose verts,
and connected-component count for both sim meshes and the body.
Writes to inspect_topo.txt with explicit flush.
Usage: blender -b -t 1 -noaudio --python inspect_topo.py"""
import bpy, os
from collections import deque

W = "/home/hatch/workspace/adri-deform-work"
PROG = open(os.path.join(W, "inspect_topo.txt"), "w")

def log(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    PROG.write(s + "\n"); PROG.flush()

log("START inspect_topo")
bpy.ops.wm.open_mainfile(filepath=os.path.join(W, "adri_deform_work3.blend"),
                         load_ui=False)
log("OPENED")
for name in ("Adri Mesh.throat_sim", "Adri Mesh.rear_sim", "Adri Mesh"):
    o = bpy.data.objects.get(name)
    if not o:
        log("MISSING", name); continue
    me = o.data
    used = set()
    for p in me.polygons:
        used.update(p.vertices)
    loose = len(me.vertices) - len(used)
    # connected components over edges
    adj = {i: set() for i in range(len(me.vertices))}
    for e in me.edges:
        adj[e.vertices[0]].add(e.vertices[1])
        adj[e.vertices[1]].add(e.vertices[0])
    seen = set(); comps = 0; biggest = 0
    for i in range(len(me.vertices)):
        if i in seen or not adj[i]:
            continue
        comps += 1
        q = deque([i]); seen.add(i); n = 0
        while q:
            u = q.popleft(); n += 1
            for nb in adj[u]:
                if nb not in seen:
                    seen.add(nb); q.append(nb)
        biggest = max(biggest, n)
    log("TOPO", name, "verts=", len(me.vertices), "edges=", len(me.edges),
        "faces=", len(me.polygons), "loose_verts=", loose,
        "components=", comps, "biggest_comp=", biggest)
log("INSPECT_TOPO_DONE")
PROG.close()
