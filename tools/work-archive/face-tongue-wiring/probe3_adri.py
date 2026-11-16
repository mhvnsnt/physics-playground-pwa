"""Adri probe 3 (read-only, never saves): settle two questions probe 2 left.
1. lowerJaw by EULER (probe 2 used quaternion on a bone whose rotation
   mode may be euler, which reads as zero). Test rotX +/- and rotY.
2. Eyelash blink driver target: which object's key value drives the
   lash blink keys? If it is Adri Mesh's key, lashes follow the proof
   morph drive automatically; if it is the lashes' own (fin) prop, they
   will NOT follow and need their own keyframes in the proof copy.
Also: eye-look bone direction check — mean world position of the verts
that move under eye rotZ, before vs after, to confirm gaze direction.
"""
import bpy
from mathutils import Vector

SRC = "/home/hatch/workspace/real-model-demo-v2/_adri/Adrii_v5.2.blend"
bpy.ops.wm.open_mainfile(filepath=SRC)
ob = bpy.data.objects["Adri Mesh"]
rig = bpy.data.objects["Adri Rig"]
sk = ob.data.shape_keys
keys = {k.name: k for k in sk.key_blocks}

lash = bpy.data.objects["Eyelashes"]
for dr in lash.data.shape_keys.animation_data.drivers:
    if "EyeBlink" in dr.data_path:
        for v in dr.driver.variables:
            t = v.targets[0]
            print(f"LASH_VAR {dr.data_path} var={v.name} id_type={t.id_type} "
                  f"id={t.id.name if t.id else None} datapath={t.data_path!r}")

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
    strong = [cur[i] for i, d in enumerate(deltas) if d.length > 0.01]
    mp = None
    if strong:
        mp = (round(sum(v.x for v in strong) / len(strong), 3),
              round(sum(v.y for v in strong) / len(strong), 3),
              round(sum(v.z for v in strong) / len(strong), 3))
    print(f"RESULT {label} max={mags[0]:.5f} mean_top100={sum(mags[:100])/100:.5f} "
          f"n_gt5mm={len(moved)} mean_delta={[round(c,5) for c in mean_d]} strong_mean_pos={mp}")
    return cur

print("lowerJaw rotation_mode:", rig.pose.bones["lowerJaw"].rotation_mode)
print("eye.L rotation_mode:", rig.pose.bones["eye.L"].rotation_mode)
reset_all()
ref = eval_verts()
for ang in (0.2, 0.35, 0.5):
    reset_all()
    rig.pose.bones["lowerJaw"].rotation_euler = (ang, 0, 0)
    report(f"bone lowerJaw eulerX +{ang}", ref)
    reset_all()
    rig.pose.bones["lowerJaw"].rotation_euler = (-ang, 0, 0)
    report(f"bone lowerJaw eulerX -{ang}", ref)
reset_all()
rig.pose.bones["lowerJaw"].rotation_euler = (0, 0.2, 0)
report("bone lowerJaw eulerY 0.2", ref)
# Eye gaze direction: which world region moves under rotZ?
reset_all()
base = eval_verts()
reset_all()
for bn in ("eye.L", "eye.R"):
    rig.pose.bones[bn].rotation_euler = (0, 0, 0.3)
cur = eval_verts()
moved_idx = [i for i in range(len(base)) if (cur[i] - base[i]).length > 0.004]
print("EYE rotZ+0.3 moved mean BEFORE:",
      tuple(round(sum(base[i][c] for i in moved_idx) / len(moved_idx), 4) for c in range(3)),
      "AFTER:",
      tuple(round(sum(cur[i][c] for i in moved_idx) / len(moved_idx), 4) for c in range(3)),
      "n=", len(moved_idx))
print("PROBE3_DONE (no save)")
