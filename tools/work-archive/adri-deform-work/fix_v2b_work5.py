"""Fix v2b (split of fix_v2.py, BAKE + MEASURE only): open work3, free +
re-bake cloth 1-240, measure displacement vs stored rest with the
0.005-0.5 m gate, write MEASURE3.json, save work3. Progress is written to
fix_v2b5_progress.txt with an explicit flush after every line, so a SIGKILL
leaves an exact trail.
Usage: blender -b -t 1 -noaudio --python fix_v2b.py (quiet window only).
Requires adri_deform_work5.blend from fix_v2a.py."""
import bpy, json, os
from mathutils import Vector

W = "/home/hatch/workspace/adri-deform-work"
PROG = open(os.path.join(W, "fix_v2b5_progress.txt"), "w")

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

log("START fix_v2b5 (work5)")
mem("startup")
bpy.context.preferences.edit.use_global_undo = False
bpy.context.preferences.edit.undo_steps = 0
SRC = os.path.join(W, "adri_deform_work5.blend")
OUT = SRC
lm = json.load(open(os.path.join(W, "landmarks.json")))
log("OPEN", SRC)
bpy.ops.wm.open_mainfile(filepath=SRC, load_ui=False)
mem("after_open")
log("OPENED")
scene = bpy.context.scene
body = bpy.data.objects["Adri Mesh"]

log("REBAKING cloth 1-240 ...")
for _o in bpy.data.objects:
    for _m in _o.modifiers:
        if _m.type == "CLOTH":
            _m.point_cache.frame_start = 1
            _m.point_cache.frame_end = 240
bpy.ops.ptcache.free_bake_all()
bpy.ops.ptcache.bake_all(bake=True)
mem("after_bake")
log("BAKE_DONE")

meas = {"areas": {}}
for a in lm["areas"]:
    sim = bpy.data.objects.get(f"Adri Mesh.{a['name']}_sim")
    rest = [Vector(v.co) for v in sim.data.vertices]
    def positions(frame):
        scene.frame_set(frame)
        dg2 = bpy.context.evaluated_depsgraph_get()
        eo = dg2.objects.get(sim.name)
        m = eo.to_mesh() if eo else sim.data
        pos = [Vector(v.co) for v in m.vertices]
        if eo:
            eo.to_mesh_clear()
        return pos
    for label, fr in (("contact", 84 if a["name"] == "throat" else 204),
                      ("hold", 60 if a["name"] == "throat" else 186)):
        cur = positions(fr)
        ds = [(cur[i] - rest[i]).length for i in range(min(len(rest), len(cur)))]
        meas["areas"].setdefault(a["name"], {})[label] = {
            "frame": fr, "max_m": round(max(ds), 4) if ds else 0,
            "mean_m": round(sum(ds) / len(ds), 4) if ds else 0,
            "n_verts": len(ds)}
        log("DISP", a["name"], label, fr, meas["areas"][a["name"]][label])
    cmax = meas["areas"][a["name"]]["contact"]["max_m"]
    assert 0.005 <= cmax <= 0.5, \
        f"area {a['name']} contact max {cmax} m out of range"
log("GATE_OK")
meas["binds"] = {}
if body:
    for m in body.modifiers:
        if m.type == "SURFACE_DEFORM":
            meas["binds"][m.vertex_group] = bool(m.is_bound)
json.dump(meas, open(os.path.join(W, "MEASURE3.json"), "w"), indent=1)
log("MEASURE3_WRITTEN", json.dumps(meas))
mem("after_measure")
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=False)
mem("after_final_save")
log("FIX_V2B_DONE", OUT, json.dumps(meas))
PROG.close()
