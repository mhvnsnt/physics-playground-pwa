"""Fix pass v2 on the v1 work blend (saves as adri_deform_work3.blend).
Deliberately NO image work here (cloth bake loads no pixels; image repoint
belongs to the render step, metadata-only). Steps:
 0. inventory prints (images packed/file + big counts, prop mods, sim pins,
    Surface Deform binds) — for the record, no changes;
 1. save_as work3 FIRST so the point-cache dir matches the output blend
    (fix_v1.py baked before saving, so its cache would land in the wrong dir);
 2. strip the broken Armature modifier from Prop_DoubleEnder, keep Collision;
 3. rebuild both pin groups as a real ring (0 inside 0.5r, ramp 0.5-0.75r,
    1.0 outside) — v1's ramp left only 3 fully-pinned throat verts and the
    patch free-fell 49 m;
 4. render settings 720x405, 32 samples, denoise, persistent data;
 5. free + re-bake cloth 1-240, measure displacement vs stored rest, gate
    contact max in [0.005, 0.5] m;
 6. write MEASURE3.json, save work3.
Usage: blender -b -t 1 -noaudio --python fix_v2.py (quiet window only)."""
import bpy, json, os
from mathutils import Vector

# MEMORY: disable global undo FIRST — every bpy.ops call pushes an undo step
# duplicating the 400 MB database; that is the prime suspect for the 4.9 GB
# RSS spike that OOM-killed the fix run (and the sibling) twice. Also print
# our own RSS at each stage so the spike (if any) is measured, not guessed.
def mem(tag):
    try:
        for line in open("/proc/self/status"):
            if line.startswith("VmRSS:"):
                print("MEM", tag, line.split()[1], "kB")
                return
    except Exception:
        pass
    print("MEM", tag, "unknown")

mem("startup")
bpy.context.preferences.edit.use_global_undo = False
bpy.context.preferences.edit.undo_steps = 0
print("UNDO_OFF", bpy.context.preferences.edit.use_global_undo)

W = "/home/hatch/workspace/adri-deform-work"
SRC = os.path.join(W, "adri_deform_work.blend")
OUT = os.path.join(W, "adri_deform_work3.blend")
lm = json.load(open(os.path.join(W, "landmarks.json")))

bpy.ops.wm.open_mainfile(filepath=SRC)
mem("after_open")
body = bpy.data.objects["Adri Mesh"]
rig = bpy.data.objects["Adri Rig"]
scene = bpy.context.scene

# 0. inventory (prints only)
n_packed_big = n_file_big = 0
for img in list(bpy.data.images):
    try:
        packed = img.packed_file is not None
        big = max(img.size[0], img.size[1]) > 1024
        if packed and big:
            n_packed_big += 1
        if (not packed) and big:
            n_file_big += 1
    except Exception:
        pass
print("IMG_INVENTORY total", len(bpy.data.images),
      "packed_big", n_packed_big, "file_big", n_file_big)
prop = bpy.data.objects.get("Prop_DoubleEnder")
print("PROP_MODS_BEFORE", [(m.type, m.name) for m in prop.modifiers])
for o in bpy.data.objects:
    if o.name.endswith("_sim"):
        vg = o.vertex_groups.get("pin")
        ws = []
        if vg:
            for v in o.data.vertices:
                try:
                    ws.append(vg.weight(v.index))
                except Exception:
                    ws.append(0.0)
        print("PIN_BEFORE", o.name, "n1", sum(1 for w in ws if w >= 0.99),
              "n0", sum(1 for w in ws if w <= 0.01))
if body:
    for m in body.modifiers:
        if m.type == "SURFACE_DEFORM":
            print("SD_BEFORE", m.name, "is_bound", m.is_bound)

# 1. save_as work3 FIRST (cache dir must match the output blend name)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
mem("after_save_as")
print("SAVED_EARLY", OUT)

# 2. prop: strip Armature modifier, keep Collision
for m in list(prop.modifiers):
    if m.type == "ARMATURE":
        prop.modifiers.remove(m)
print("PROP_MODS_AFTER", [(m.type, m.name) for m in prop.modifiers])
assert any(m.type == "COLLISION" for m in prop.modifiers), "prop lost Collision"

# 3. pin rings
mw = body.matrix_world
for a in lm["areas"]:
    sim = bpy.data.objects.get(f"Adri Mesh.{a['name']}_sim")
    c = Vector(a["centre"]); rad = a["radius"]
    world = [mw @ v.co for v in sim.data.vertices]
    pin = sim.vertex_groups.get("pin")
    if pin is None:
        pin = sim.vertex_groups.new(name="pin")
    npin = 0
    for i, co in enumerate(world):
        d = (co - c).length
        if d < 0.5 * rad:
            w = 0.0
        elif d < 0.75 * rad:
            w = (d - 0.5 * rad) / (0.25 * rad)
        else:
            w = 1.0
        if w >= 0.99:
            npin += 1
        pin.add([i], w, "REPLACE")
    print("PINRING", a["name"], "fully_pinned", npin, "of", len(world))
    assert npin >= 20, f"pin ring too small for {a['name']}: {npin}"

# 4. render settings
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 32
scene.cycles.use_denoising = True
scene.render.use_persistent_data = True
scene.render.resolution_x = 720; scene.render.resolution_y = 405
scene.render.resolution_percentage = 100

# 5. free + re-bake cloth 1-240, then measure vs stored rest
print("REBAKING cloth ...")
for _o in bpy.data.objects:
    for _m in _o.modifiers:
        if _m.type == "CLOTH":
            _m.point_cache.frame_start = 1
            _m.point_cache.frame_end = 240
bpy.ops.ptcache.free_bake_all()
bpy.ops.ptcache.bake_all(bake=True)
mem("after_bake")
print("BAKE_DONE")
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
        print("DISP", a["name"], label, fr, meas["areas"][a["name"]][label])
    cmax = meas["areas"][a["name"]]["contact"]["max_m"]
    assert 0.005 <= cmax <= 0.5, \
        f"area {a['name']} contact max {cmax} m out of range"
meas["binds"] = {}
if body:
    for m in body.modifiers:
        if m.type == "SURFACE_DEFORM":
            meas["binds"][m.vertex_group] = bool(m.is_bound)
json.dump(meas, open(os.path.join(W, "MEASURE3.json"), "w"), indent=1)
mem("after_measure")
bpy.ops.wm.save_as_mainfile(filepath=OUT)
mem("after_final_save")
print("FIX_DONE", OUT, json.dumps(meas))
