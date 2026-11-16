"""Verify the v10 baked blend: fcurve/bone coverage + evaluated pose at W1 tops/bottoms."""
import bpy, math
from collections import Counter

bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/models-do-top15/out/v471-pond-v10-sharefix-smooth.blend")
rig = bpy.data.objects["tsuyu rig"]
act = bpy.data.actions["RETARGETED_TOP15_v471_pond_v10_sharefix_smooth"]
shape_act = bpy.data.actions.get("RETARGETED_TOP15_v471_pond_v10_sharefix_smooth_SHAPE")

def fcurves_of(action):
    slot = list(action.slots)[0]
    return list(action.layers[0].strips[0].channelbag(slot).fcurves)

fc = fcurves_of(act)
print("V10SF_VERIFY action fcurves:", len(fc))
bones = Counter()
for f in fc:
    dp = f.data_path
    if dp.startswith('pose.bones["'):
        bones[dp.split('"')[1]] += 1
print("V10SF_VERIFY bones keyed:", len(bones))
finger = [f for f in fc if any(s in f.data_path for s in ("f_index", "f_middle", "f_ring", "f_pinky", "thumb"))]
print("V10SF_VERIFY finger fcurves:", len(finger))
foot = [f for f in fc if 'foot.L' in f.data_path or 'foot.R' in f.data_path]
print("V10SF_VERIFY foot.L/R fcurves:", len(foot))
print("V10SF_VERIFY shape action fcurves:", len(fcurves_of(shape_act)) if shape_act else None)
print("V10SF_VERIFY shape bones/keys:", Counter(f.data_path.split('"')[1] if '"' in f.data_path else f.data_path for f in fcurves_of(shape_act)) if shape_act else None)

# evaluate
if rig.animation_data is None:
    rig.animation_data_create()
rig.animation_data.action = act
scene = bpy.context.scene
tops = [1896, 1946, 1999, 2047]
bots = [1871, 1926, 1977, 2028, 2079]
def eval_frame(f):
    scene.frame_set(f)
    bpy.context.view_layer.update()
    pb = rig.pose.bones
    root = pb["Root"]
    e = root.rotation_euler
    out = {"frame": f, "root_mode": root.rotation_mode,
           "root_euler_deg": [round(math.degrees(a), 2) for a in e],
           "root_loc": [round(v, 4) for v in root.location]}
    for bn in ("spine", "spine.001", "spine.003", "hips"):
        if bn in pb:
            b = pb[bn]
            out[bn + "_head_world_z"] = round((rig.matrix_world @ b.head).z, 4)
            out[bn + "_eulerX_deg"] = round(math.degrees(b.rotation_euler.x), 2) if b.rotation_mode == "XYZ" else None
    return out
for f in tops + bots:
    print("V10SF_VERIFY eval:", eval_frame(f))
print("V10SF_VERIFY done")
