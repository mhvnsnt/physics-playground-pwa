import bpy, json, math
import numpy as np
from mathutils import Vector

BLEND = "/home/hatch/workspace/models-do-top15/out/v471-pond-v10-life-elbow.blend"
bpy.ops.wm.open_mainfile(filepath=BLEND)
arm = bpy.data.objects.get("tsuyu rig")
scene = bpy.context.scene
arm.data.pose_position = "POSE"
try: scene.wiggle_enable = False
except Exception: pass
try: arm.wiggle_enable = False
except Exception: pass

step = bpy.data.objects.get("Step_W1")
floor = bpy.data.objects.get("Floor_W1")
for o in (step, floor):
    if o is not None:
        print(o.name, "loc", tuple(round(v,4) for v in o.location), "dim", tuple(round(v,4) for v in o.dimensions))

def get_world(f, names):
    scene.frame_set(f)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    ae = arm.evaluated_get(dg)
    out = {}
    for n in names:
        pb = ae.pose.bones.get(n)
        out[n] = ([round(v,4) for v in pb.head], [round(v,4) for v in pb.tail]) if pb else None
    return out

names = ["Root", "spine.005", "shoulder.L", "shoulder.R", "pelvis.L", "pelvis.R",
         "foot.L", "foot.R", "thigh.L", "thigh.R", "shin.L", "shin.R",
         "upper_arm.L", "upper_arm.R", "forearm.L", "forearm.R", "head"]
recs = {}
for f in range(1868, 2104):
    recs[f] = get_world(f, names)
json.dump(recs, open("/home/hatch/workspace/pond-boots-work/w1-smoothing/repivot/world_current.json", "w"), indent=0)
def mid(a, b): return tuple((x+y)/2 for x, y in zip(a, b))
sm = {f: mid(recs[f]["shoulder.L"][0], recs[f]["shoulder.R"][0]) for f in recs}
pm = {f: mid(recs[f]["pelvis.L"][0], recs[f]["pelvis.R"][0]) for f in recs}
for label, d in (("shoulder-mid", sm), ("pelvis-mid", pm)):
    for ax in range(3):
        vals = [d[f][ax] for f in d]
        print("%s axis%d: min %.3f max %.3f range %.3f median %.3f" % (label, ax, min(vals), max(vals), max(vals)-min(vals), float(np.median(vals))))
print("PROBE_WORLD DONE")
