"""Adri probe 2 (read-only, never saves): fix probe-1's flaw.
Probe 1 evaluated shape-key values while drivers were still live, so the
drivers forced every value back to 0.0 and all EVAL deltas read 0.
Here drivers for the tested keys are removed in-memory first (no save),
then:
  (a) morph value scale test: jaw/blink/tongue at 0.5 / 1.0 / 2.0;
  (b) driver expressions for those keys on Adri Mesh + Eyelashes
      (what natively drives them — bone? another key?);
  (c) armature modifier on Adri Mesh + bone-drive test: lowerJaw rotation,
      eye.L/eye.R rotation, browInner.L location, eyelidUpper.L rotation —
      measured on the evaluated mesh, to decide whether the real jaw /
      eye-look / brow / blink route is morph, bone, or both.
Run: blender -b --python probe2_adri.py  (opens source itself)
"""
import bpy
from mathutils import Vector

SRC = "/home/hatch/workspace/real-model-demo-v2/_adri/Adrii_v5.2.blend"
MESH = "Adri Mesh"
RIG = "Adri Rig"

bpy.ops.wm.open_mainfile(filepath=SRC)
ob = bpy.data.objects[MESH]
rig = bpy.data.objects[RIG]
sk = ob.data.shape_keys
keys = {k.name: k for k in sk.key_blocks}

TEST = ["facs_cbs_JawOpen_div2", "facs_cbs_EyeBlinkLeft_div2",
        "facs_bs_TongueOut", "facs_bs_MouthPucker_div2",
        "facs_bs_MouthSmileLeft_div2", "facs_bs_BrowInnerUpLeft_div2"]

# (b) driver expressions before removal
if sk.animation_data and sk.animation_data.drivers:
    for dr in sk.animation_data.drivers:
        if any(t in dr.data_path for t in TEST):
            vars_ = [(v.name, v.type, getattr(v.targets[0], "data_path", "?") if v.targets else "?")
                     for v in dr.driver.variables]
            print(f"DRIVER {dr.data_path} expr={dr.driver.expression!r} vars={vars_}")
lash = bpy.data.objects.get("Eyelashes")
if lash and lash.data.shape_keys and lash.data.shape_keys.animation_data:
    for dr in lash.data.shape_keys.animation_data.drivers:
        if "EyeBlink" in dr.data_path:
            vars_ = [(v.name, getattr(v.targets[0], "data_path", "?") if v.targets else "?")
                     for v in dr.driver.variables]
            print(f"LASH_DRIVER {dr.data_path} expr={dr.driver.expression!r} vars={vars_}")

# (c) armature modifier?
for m in ob.modifiers:
    print(f"MODIFIER {m.type} {m.name} obj={getattr(m, 'object', None)}")
print("RIG pose bones sample:",
      [b for b in ("head", "lowerJaw", "eye.L", "eye.R", "browInner.L",
                   "eyelidUpper.L", "tongue01") if b in rig.pose.bones])

# Remove drivers for tested keys (in-memory only, never saved).
if sk.animation_data and sk.animation_data.drivers:
    targets = {f'key_blocks["{n}"].value' for n in TEST}
    for dr in list(sk.animation_data.drivers):
        if dr.data_path in targets:
            sk.animation_data.drivers.remove(dr)
    print("DRIVERS_REMOVED for tested keys")

def eval_verts():
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    eo = ob.evaluated_get(deps)
    return [eo.matrix_world @ v.co for v in eo.data.vertices]

def reset_all():
    for k in keys.values():
        k.value = 0.0
    for b in rig.pose.bones:
        b.location = (0, 0, 0)
        b.rotation_quaternion = (1, 0, 0, 0)
        b.rotation_euler = (0, 0, 0)
        b.scale = (1, 1, 1)

def report(label, ref):
    cur = eval_verts()
    deltas = [(c - r) for c, r in zip(cur, ref)]
    mags = sorted((d.length for d in deltas), reverse=True)
    moved = [i for i, d in enumerate(deltas) if d.length > 0.005]
    mean_d = Vector((0, 0, 0))
    for i in moved:
        mean_d += deltas[i]
    if moved:
        mean_d /= len(moved)
    # mean position of strongly moved verts (which face region?)
    strong = [cur[i] for i, d in enumerate(deltas) if d.length > 0.01]
    mp = None
    if strong:
        mp = (round(sum(v.x for v in strong) / len(strong), 3),
              round(sum(v.y for v in strong) / len(strong), 3),
              round(sum(v.z for v in strong) / len(strong), 3))
    print(f"RESULT {label} max={mags[0]:.5f} mean_top100={sum(mags[:100])/100:.5f} "
          f"n_gt5mm={len(moved)} mean_delta={[round(c,5) for c in mean_d]} strong_mean_pos={mp}")

reset_all()
ref = eval_verts()
# (a) morph scale test
for kn in TEST:
    for tv in (0.5, 1.0, 2.0):
        reset_all()
        keys[kn].value = tv
        print(f"  stored check {kn} set {tv} -> stored {keys[kn].value}")
        report(f"morph {kn}@{tv}", ref)
# (c) bone tests
from mathutils import Quaternion
reset_all()
rig.pose.bones["lowerJaw"].rotation_quaternion = Quaternion((1, 0, 0), 0.35)
report("bone lowerJaw rotX 0.35", ref)
reset_all()
rig.pose.bones["lowerJaw"].rotation_quaternion = Quaternion((1, 0, 0), -0.35)
report("bone lowerJaw rotX -0.35", ref)
reset_all()
for bn in ("eye.L", "eye.R"):
    rig.pose.bones[bn].rotation_euler = (0, 0, 0.3)
report("bone eyes rotZ 0.3 (look sideways?)", ref)
reset_all()
for bn in ("eye.L", "eye.R"):
    rig.pose.bones[bn].rotation_euler = (0.3, 0, 0)
report("bone eyes rotX 0.3", ref)
reset_all()
rig.pose.bones["browInner.L"].location = (0, 0, 0.01)
rig.pose.bones["browInner.R"].location = (0, 0, 0.01)
report("bone browInner locZ 0.01", ref)
reset_all()
rig.pose.bones["eyelidUpper.L"].rotation_euler = (0.5, 0, 0)
report("bone eyelidUpper.L rotX 0.5", ref)
print("PROBE2_DONE (no save)")
