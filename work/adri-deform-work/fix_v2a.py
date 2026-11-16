"""Fix v2a (split of fix_v2.py, NO BAKE): open v1 work blend, strip the
broken prop Armature modifier, rebuild both pin rings, save work3
UNCOMPRESSED (avoids the Zstd save spike), quit. Progress is written to
fix_v2a_progress.txt with an explicit flush after every line, so a SIGKILL
leaves an exact trail (Blender's buffered stdout does not survive a kill).
Usage: blender -b -t 1 -noaudio --python fix_v2a.py (quiet window only)."""
import bpy, json, os, sys
from mathutils import Vector

W = "/home/hatch/workspace/adri-deform-work"
PROG = open(os.path.join(W, "fix_v2a_progress.txt"), "w")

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

log("START fix_v2a")
mem("startup")
bpy.context.preferences.edit.use_global_undo = False
bpy.context.preferences.edit.undo_steps = 0
SRC = os.path.join(W, "adri_deform_work.blend")
OUT = os.path.join(W, "adri_deform_work3.blend")
lm = json.load(open(os.path.join(W, "landmarks.json")))
log("OPEN", SRC)
bpy.ops.wm.open_mainfile(filepath=SRC, load_ui=False)
mem("after_open")
log("OPENED")

body = bpy.data.objects["Adri Mesh"]
prop = bpy.data.objects.get("Prop_DoubleEnder")
log("PROP_MODS_BEFORE", [(m.type, m.name) for m in prop.modifiers])
for o in bpy.data.objects:
    if o.name.endswith("_sim"):
        vg = o.vertex_groups.get("pin")
        n1 = 0
        if vg:
            for v in o.data.vertices:
                try:
                    if vg.weight(v.index) >= 0.99:
                        n1 += 1
                except Exception:
                    pass
        log("PIN_BEFORE", o.name, "fully_pinned", n1)
if body:
    for m in body.modifiers:
        if m.type == "SURFACE_DEFORM":
            log("SD_BEFORE", m.name, "is_bound", m.is_bound)

# strip broken Armature modifier from prop, keep Collision
for m in list(prop.modifiers):
    if m.type == "ARMATURE":
        prop.modifiers.remove(m)
log("PROP_MODS_AFTER", [(m.type, m.name) for m in prop.modifiers])
assert any(m.type == "COLLISION" for m in prop.modifiers), "prop lost Collision"
log("PROP_OK")

# rebuild pin rings (0 inside 0.5r, ramp 0.5-0.75r, 1.0 outside)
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
    log("PINRING", a["name"], "fully_pinned", npin, "of", len(world))
    assert npin >= 20, f"pin ring too small for {a['name']}: {npin}"
log("PINRINGS_OK")

# render settings (as fix_v2.py)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 32
scene.cycles.use_denoising = True
scene.render.use_persistent_data = True
scene.render.resolution_x = 720; scene.render.resolution_y = 405
scene.render.resolution_percentage = 100
log("SETTINGS_OK")

# save work3 UNCOMPRESSED (no Zstd spike), quit — bake is fix_v2b.py
mem("before_save")
log("SAVING", OUT)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=False)
mem("after_save")
log("FIX_V2A_DONE", OUT)
PROG.close()
