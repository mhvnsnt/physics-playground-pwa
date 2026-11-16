import bpy, csv, math
import numpy as np
from mathutils import Vector

BLEND = "/home/hatch/workspace/models-do-top15/out/v471-pond-v10-repivot.blend"
CSV = "/home/hatch/workspace/pond-boots-work/w1-smoothing/v471_pose_smooth.csv"
ACT = "RETARGETED_TOP15_v471_pond_v10_sharefix_smooth_repivot"
bpy.ops.wm.open_mainfile(filepath=BLEND)
arm = bpy.data.objects.get("tsuyu rig")
scene = bpy.context.scene
arm.data.pose_position = "POSE"
arm.animation_data.action = bpy.data.actions.get(ACT)
bpy.context.view_layer.update()
try:
    arm.data["wiggle_enable"] = False
except Exception:
    pass
# source 2D interior per frame
rows = {}
with open(CSV) as fh:
    for r in csv.DictReader(fh):
        rows[int(float(r["frame"])) + 1] = r
def src_interior(side, f):
    r = rows[f]
    pre = "l" if side == "L" else "r"
    S = np.array([float(r["%s_shoulder_x" % pre]), float(r["%s_shoulder_y" % pre])])
    E = np.array([float(r["%s_elbow_x" % pre]), float(r["%s_elbow_y" % pre])])
    W = np.array([float(r["%s_wrist_x" % pre]), float(r["%s_wrist_y" % pre])])
    u = S - E
    v = W - E
    return math.degrees(math.acos(np.clip(float(u.dot(v) / (np.linalg.norm(u) * np.linalg.norm(v))), -1, 1)))

for side in ("L", "R"):
    sides, inters, srcs = [], [], []
    for f in range(1868, 2104):
        scene.frame_set(f + 1)
        bpy.context.view_layer.update()
        scene.frame_set(f)
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        ae = arm.evaluated_get(dg)
        cf = ae.pose.bones["spine.003"].matrix.to_3x3() @ Vector((0.0, 0.0, 1.0))
        ua = ae.pose.bones["upper_arm.%s" % side]
        fa = ae.pose.bones["forearm.%s" % side]
        S, E, Wp = Vector(ua.head), Vector(fa.head), Vector(fa.tail)
        sw = Wp - S
        se = E - S
        t = max(0.0, min(1.0, se.dot(sw) / sw.length_squared)) if sw.length_squared > 0 else 0.0
        p = E - (S + t * sw)
        side_deg = math.degrees(p.normalized().angle(cf)) if p.length > 1e-9 else 0.0
        interior = math.degrees((S - E).angle(Wp - E))
        sides.append(side_deg)
        inters.append(interior)
        srcs.append(src_interior(side, f))
    sides, inters, srcs = np.array(sides), np.array(inters), np.array(srcs)
    diff = np.abs(inters - srcs)
    print("REPIVOT-BLEND (no elbow re-run) ELBOW %s: side min %.1f med %.1f max %.1f | <90: %d | outside 130-170: %d" % (
        side, sides.min(), np.median(sides), sides.max(), int((sides < 90).sum()), int(((sides < 130) | (sides > 170)).sum())))
    print("REPIVOT-BLEND ELBOW %s: interior med %.1f (src med %.1f) med|diff| %.1f | frames |diff|>30: %d" % (
        side, np.median(inters), np.median(srcs), np.median(diff), int((diff > 30).sum())))
print("PROBE_ELBOW_REPIVOT DONE")
