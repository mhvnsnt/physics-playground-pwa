"""Rear fix (Worker A2b): the prop's rotation keyframes are dead because
rotation_mode is QUATERNION while the action keys rotation_euler.
Fix = set rotation_mode to 'XYZ' so the existing -90/+90 deg Z fcurves
apply (tip-first, local -X end contacts in both segments). NOTHING else
changes: no pin-ring edit, no SD re-bind, throat untouched.
Verifies evaluated orientation + tip positions at f84/f204 BEFORE saving;
aborts with no save if verification fails. Saves work5 (uncompressed).
Also clears the stale embedded point cache (pre-deletion 4,591-vert mesh)
so work5 opens clean. Writes fix_rear_rot.txt with explicit flush.
Usage: blender -b -t 1 -noaudio --python fix_rear_rot.py (quiet window)."""
import bpy, json, os
from mathutils import Vector

W = "/home/hatch/workspace/adri-deform-work"
PROG = open(os.path.join(W, "fix_rear_rot.txt"), "w")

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

log("START fix_rear_rot (work4 -> work5)")
mem("startup")
bpy.context.preferences.edit.use_global_undo = False
bpy.context.preferences.edit.undo_steps = 0
SRC = os.path.join(W, "adri_deform_work4.blend")
OUT = os.path.join(W, "adri_deform_work5.blend")
lm = json.load(open(os.path.join(W, "landmarks.json")))
log("OPEN", SRC)
bpy.ops.wm.open_mainfile(filepath=SRC, load_ui=False)
mem("after_open")
scene = bpy.context.scene
prop = bpy.data.objects["Prop_DoubleEnder"]
body = bpy.data.objects["Adri Mesh"]

log("PROP rotation_mode BEFORE", prop.rotation_mode)
assert prop.rotation_mode == "QUATERNION", \
    f"expected QUATERNION, got {prop.rotation_mode}"
prop.rotation_mode = "XYZ"
log("PROP rotation_mode AFTER", prop.rotation_mode)

# --- verify evaluated orientation + tip positions BEFORE saving ---
def orient(frame):
    scene.frame_set(frame)
    dg = bpy.context.evaluated_depsgraph_get()
    eo = dg.objects.get(prop.name)
    mw = eo.matrix_world
    xax = Vector((mw[0][0], mw[1][0], mw[2][0]))
    tip_minus_x = mw.translation + xax * (-0.1565)
    return [round(v, 3) for v in mw.translation], \
        [round(v, 2) for v in xax], \
        [round(v, 3) for v in tip_minus_x]

loc84, x84, tip84 = orient(84)
log("VERIFY f84 throat loc", loc84, "localX->world", x84, "tip-X", tip84)
loc204, x204, tip204 = orient(204)
log("VERIFY f204 rear loc", loc204, "localX->world", x204, "tip-X", tip204)

# throat: local X must map to world -Y, tip-X y must pass throat surface (-0.103)
assert abs(x84[0]) < 0.05 and abs(x84[1] + 1.0) < 0.05 and abs(x84[2]) < 0.05, \
    f"f84 localX not [0,-1,0]: {x84}"
assert tip84[1] > -0.103, f"f84 tip-X y {tip84[1]} did not pass throat surface -0.103"
# rear: local X must map to world +Y, tip-X y must pass rear surface (0.188)
assert abs(x204[0]) < 0.05 and abs(x204[1] - 1.0) < 0.05 and abs(x204[2]) < 0.05, \
    f"f204 localX not [0,1,0]: {x204}"
assert tip204[1] < 0.188, f"f204 tip-X y {tip204[1]} did not pass rear surface 0.188"
log("ORIENT_VERIFY_OK throat tip-X y", tip84[1], "past surface -0.103;",
    "rear tip-X y", tip204[1], "past surface 0.188")

# --- SD binds must still be True (untouched) ---
for m in body.modifiers:
    if m.type == "SURFACE_DEFORM":
        log("SD_BIND", m.vertex_group, "is_bound", bool(m.is_bound))
        assert m.is_bound, f"SD {m.vertex_group} unbound!"

# --- clear the stale embedded point cache, then save work5 ---
bpy.ops.ptcache.free_bake_all()
log("STALE_CACHE_FREED")
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=False)
mem("after_save")
log("FIX_REAR_ROT_DONE", OUT)
PROG.close()
