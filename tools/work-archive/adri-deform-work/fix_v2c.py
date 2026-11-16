"""Fix v2c: delete the 32 stray interior components (comps 5-36) from the
throat sim mesh in work3, keep comps 0-4 (main skin + edge strips), re-bind
the throat Surface Deform (face indices shift after deletion), save work4
UNCOMPRESSED. Progress to fix_v2c_progress.txt with explicit flush.
Rationale (proven by diag_pins.py + diag_components.py): the 32 small
components (33-52 verts each, centroids 0.015-0.069 m from the throat
centre, all unpinned, interior geometry behind the front skin) are
disconnected from the main sheet, so they free-fall 16 m under gravity
while the pinned ring (max 0.005 m) holds. Deleting them from the SIM
duplicate only; the original body mesh is untouched.
Usage: blender -b -t 1 -noaudio --python fix_v2c.py (quiet window only)."""
import bpy, os, json
from collections import deque
from mathutils import Vector

W = "/home/hatch/workspace/adri-deform-work"
PROG = open(os.path.join(W, "fix_v2c_progress.txt"), "w")

def log(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    PROG.write(s + "\n"); PROG.flush()

def mem(tag):
    try:
        for line in open("/proc/self/status"):
            if line.startswith("VmRSS:"):
                log("MEM", tag, line.split()[1], "kB"); return
    except Exception:
        pass
    log("MEM", tag, "unknown")

log("START fix_v2c")
mem("startup")
bpy.context.preferences.edit.use_global_undo = False
bpy.context.preferences.edit.undo_steps = 0
SRC = os.path.join(W, "adri_deform_work3.blend")
OUT = os.path.join(W, "adri_deform_work4.blend")
log("OPEN", SRC)
bpy.ops.wm.open_mainfile(filepath=SRC, load_ui=False)
mem("after_open")
log("OPENED")

sim = bpy.data.objects["Adri Mesh.throat_sim"]
# connected components over edges
adj = {i: set() for i in range(len(sim.data.vertices))}
for e in sim.data.edges:
    adj[e.vertices[0]].add(e.vertices[1])
    adj[e.vertices[1]].add(e.vertices[0])
seen = set(); comps = []
for i in range(len(sim.data.vertices)):
    if i in seen:
        continue
    if not adj[i]:
        seen.add(i); comps.append([i]); continue
    q = deque([i]); seen.add(i); comp = []
    while q:
        u = q.popleft(); comp.append(u)
        for nb in adj[u]:
            if nb not in seen:
                seen.add(nb); q.append(nb)
    comps.append(comp)
comps.sort(key=len, reverse=True)
log("COMPONENTS", len(comps), "sizes", [len(c) for c in comps[:6]], "...")
assert len(comps) == 37, f"expected 37 components, got {len(comps)}"
keep = set()
for c in comps[:5]:
    keep.update(c)
delete = [i for i in range(len(sim.data.vertices)) if i not in keep]
log("KEEP", len(keep), "DELETE", len(delete))
assert len(delete) == 1258, f"expected 1258 to delete, got {len(delete)}"

# delete verts (edit-mode op on the sim object)
bpy.context.view_layer.objects.active = sim
sim.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="DESELECT")
bpy.ops.object.mode_set(mode="OBJECT")
for i in delete:
    sim.data.vertices[i].select = True
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.delete(type="VERT")
bpy.ops.object.mode_set(mode="OBJECT")
log("DELETED", "throat_sim verts now", len(sim.data.vertices))
assert len(sim.data.vertices) == 3333, f"expected 3333 verts, got {len(sim.data.vertices)}"
mem("after_delete")

# re-bind throat Surface Deform (face indices shifted after deletion)
body = bpy.data.objects["Adri Mesh"]
bpy.ops.object.select_all(action="DESELECT")
body.select_set(True)
bpy.context.view_layer.objects.active = body
sd = None
for m in body.modifiers:
    if m.type == "SURFACE_DEFORM" and m.vertex_group == "throat":
        sd = m
assert sd is not None, "throat SD modifier not found"
log("SD_BEFORE rebind is_bound", sd.is_bound)
bpy.ops.object.surfacedeform_bind(modifier=sd.name)
log("SD_AFTER rebind is_bound", sd.is_bound)
assert sd.is_bound, "throat SD re-bind failed"
log("REBIND_OK")

mem("before_save")
log("SAVING", OUT)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=False)
mem("after_save")
log("FIX_V2C_DONE", OUT)
PROG.close()
