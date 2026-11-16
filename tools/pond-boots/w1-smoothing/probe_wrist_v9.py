"""Wrist-position probe for the v9 bake: per frame, dump the world
positions of the wrist (forearm tail), elbow, shoulder and hip so the
wrist's height relative to shoulder->hip (0=shoulder, 1=hip) can be
compared against the source CSV's relative wrist height — the number
that proves the hands land at the right height (v8's lag put them
~0.25 torso-lengths too high at f19).
Usage: blender -b <blend> --python probe_wrist_v9.py -- <blend> <out.json>
"""
import bpy, json, math, sys
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
BLEND, OUT = argv[0], argv[1]

bpy.ops.wm.open_mainfile(filepath=BLEND)
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
print("ARMATURE:", arm.name, "ACTION:", arm.animation_data.action.name)
scene = bpy.context.scene
dg = bpy.context.evaluated_depsgraph_get()

def wpos(bone_name, which):
    # PoseBone.head/tail are ALREADY in armature space (posed).
    # World = armature matrix_world @ head/tail. Do NOT multiply by
    # the bone's own matrix (that double-transforms — the v1 probe bug).
    pb = arm.pose.bones[bone_name]
    v = pb.tail if which == "tail" else pb.head
    return tuple(round(float(c), 4) for c in (arm.matrix_world @ v))

out = {}
for f in range(1, 103):
    scene.frame_set(f)
    dg.update()
    ws = {
        "wrist_L": wpos("forearm.L", "tail"),
        "elbow_L": wpos("forearm.L", "head"),
        "shoulder_L": wpos("upper_arm.L", "head"),
        "hip_L": wpos("thigh.L", "head"),
        "wrist_R": wpos("forearm.R", "tail"),
        "elbow_R": wpos("forearm.R", "head"),
        "shoulder_R": wpos("upper_arm.R", "head"),
        "hip_R": wpos("thigh.R", "head"),
    }
    # relative height along world Z (up): 0 = shoulder height, 1 = hip height
    for s in ("L", "R"):
        sh = ws[f"shoulder_{s}"][2]
        hp = ws[f"hip_{s}"][2]
        wr = ws[f"wrist_{s}"][2]
        ws[f"rel_{s}"] = round((sh - wr) / (sh - hp), 3) if abs(sh - hp) > 1e-9 else None
    out[f] = ws

json.dump(out, open(OUT, "w"), indent=1)
print("WROTE", OUT)
for f in (1, 10, 19, 20, 25, 30, 45, 60):
    print(f"f{f}: rel_L={out[f]['rel_L']} rel_R={out[f]['rel_R']}")
