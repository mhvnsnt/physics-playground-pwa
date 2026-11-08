"""Fix v2d (copy of fix_v2c, same proven deletion): delete the 32 stray
interior components (comps 5-36) from the throat sim mesh in work3, keep
comps 0-4 (3,333 verts), then REMOVE the throat Surface Deform modifier
and RE-ADD it (same vertex group 'throat', same target throat_sim) —
fix_v2c proved a plain re-bind on the already-bound modifier returns
with is_bound False — call view_layer.update() before binding, bind and
VERIFY is_bound True before saving. If the bind still fails, the op's
return value is logged and the script stops (no force). Save work4
UNCOMPRESSED. Progress to fix_v2d_progress.txt with explicit flush.
Usage: blender -b -t 1 -noaudio --python fix_v2d.py (quiet window only)."""
import bpy, os, json
from collections import deque
from mathutils import Vector

W = "/home/hatch/workspace/adri-deform-work"
PROG = open(os.path.join(W, "fix_v2d_progress.txt"), "w")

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

log("START fix_v2d")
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

# re-bind throat Surface Deform (face indices shifted after deletion).
# v2c proved: surfacedeform_bind on the ALREADY-BOUND modifier returns
# but leaves is_bound False. So REMOVE the modifier and RE-ADD it with
# the same vertex group + target, update the view layer, then bind.
body = bpy.data.objects["Adri Mesh"]
bpy.ops.object.select_all(action="DESELECT")
body.select_set(True)
bpy.context.view_layer.objects.active = body
sd = None
for m in body.modifiers:
    if m.type == "SURFACE_DEFORM" and m.vertex_group == "throat":
        sd = m
assert sd is not None, "throat SD modifier not found"
sd_name = sd.name
sd_vg = sd.vertex_group
sd_target = sd.target
log("SD_BEFORE remove is_bound", sd.is_bound, "name", sd_name,
    "vg", sd_vg, "target", sd_target.name if sd_target else None)
body.modifiers.remove(sd)
log("SD_REMOVED", sd_name)
sd2 = body.modifiers.new(name=sd_name, type="SURFACE_DEFORM")
sd2.target = sim
sd2.vertex_group = sd_vg
log("SD_READDED name", sd2.name, "vg", sd2.vertex_group,
    "target", sd2.target.name if sd2.target else None,
    "is_bound", sd2.is_bound)
bpy.context.view_layer.update()
log("VIEW_LAYER_UPDATED")
ret = bpy.ops.object.surfacedeform_bind(modifier=sd2.name)
log("BIND_OP_RETURN", ret, "is_bound", sd2.is_bound)
assert sd2.is_bound, f"throat SD re-bind failed, op returned {ret}"
log("REBIND_OK")

mem("before_save")
log("SAVING", OUT)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=False)
mem("after_save")
log("FIX_V2D_DONE", OUT)
PROG.close()
