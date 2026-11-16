import bpy, csv, math, sys
import numpy as np
from mathutils import Vector, Euler
sys.path.insert(0, "/home/hatch/workspace/pond-boots-work/w1-smoothing/repivot")
from actionlib import fcurve_map

BLEND = "/home/hatch/workspace/models-do-top15/out/v471-pond-v10-repivot.blend"
CSV   = "/home/hatch/workspace/pond-boots-work/w1-smoothing/v471_pose_smooth.csv"
bpy.ops.wm.open_mainfile(filepath=BLEND)
arm = bpy.data.objects.get("tsuyu rig")
scene = bpy.context.scene
arm.data.pose_position = "POSE"
bpy.context.view_layer.update()
try:
    arm.data["wiggle_enable"] = False
except Exception:
    pass
act = arm.animation_data.action
FCM = fcurve_map(act)
def fc_eval(bone, prop, idx, f):
    fc = FCM.get((f'pose.bones["{bone}"].{prop}', idx))
    return fc.evaluate(f) if fc is not None else 0.0
# rest data
rest_world = {}
for bn in ("spine", "thigh.L", "Knee.L", "shin.L", "foot.L"):
    rest_world[bn] = arm.data.bones[bn].matrix_local.to_3x3()
rest_local_inv = {}
for bn in ("thigh.L", "shin.L", "foot.L"):
    par = arm.data.bones[bn].parent.name
    rest_local_inv[bn] = (rest_world[par].inverted() @ rest_world[bn]).inverted()
L1, L2 = arm.data.bones["thigh.L"].length, arm.data.bones["shin.L"].length
# CSV: ankle target for f1870 L (lock X -0.647, planted Z 0.1863)
rows = {}
with open(CSV) as fh:
    for r in csv.DictReader(fh):
        rows[int(float(r["frame"])) + 1] = r
f = 1870
scene.frame_set(f)
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
ae = arm.evaluated_get(dg)
pb = ae.pose.bones
H = Vector(pb["thigh.L"].head)
R_spine = pb["spine"].matrix.to_3x3()
R_th_cur = pb["thigh.L"].matrix.to_3x3()
R_sh_cur = pb["shin.L"].matrix.to_3x3()
th_dir_cur = (Vector(pb["thigh.L"].tail) - H).normalized()
sh_dir_cur = (Vector(pb["shin.L"].tail) - Vector(pb["shin.L"].head)).normalized()
R_knee_local = R_th_cur.inverted() @ pb["Knee.L"].matrix.to_3x3()
A = Vector((-0.647, Vector(pb["foot.L"].head).y, 0.1863))
r = rows[f]
kx = (float(r["l_knee_x"]) + 0)  # use raw (not median-3) for the debug
# use the source knee mapped
K_src = Vector((-4.261 + 5.10 * float(r["l_knee_x"]), Vector(pb["shin.L"].tail).y,
                3.258 - 5.10 * float(r["l_knee_y"])))
d = (A - H).length
u = (A - H).normalized()
cos_a = min(1.0, max(-1.0, (L1**2 + d**2 - L2**2) / (2 * L1 * d)))
alpha = math.acos(cos_a)
perp = (K_src - H) - (K_src - H).dot(u) * u
perp = perp.normalized()
Knee = H + L1 * (u * math.cos(alpha) + perp * math.sin(alpha))
th_dir = (Knee - H).normalized()
sh_dir = (A - Knee).normalized()
R_th_des = th_dir_cur.rotation_difference(th_dir).to_matrix() @ R_th_cur
q_th = (rest_local_inv["thigh.L"] @ R_spine.inverted() @ R_th_des).to_quaternion()
R_sh_parent = R_th_des @ R_knee_local
R_sh_des = sh_dir_cur.rotation_difference(sh_dir).to_matrix() @ R_sh_cur
q_sh = (rest_local_inv["shin.L"] @ R_sh_parent.inverted() @ R_sh_des).to_quaternion()
# what the fcurves hold at f1870
q_th_file = tuple(fc_eval("thigh.L", "rotation_quaternion", i, f) for i in range(4))
q_sh_file = tuple(fc_eval("shin.L", "rotation_quaternion", i, f) for i in range(4))
print("desired q_th:", tuple(round(v, 4) for v in q_th))
print("file    q_th:", tuple(round(v, 4) for v in q_th_file), "| dot %.4f" % abs(float(sum(a*b for a, b in zip(q_th, q_th_file)))))
print("desired q_sh:", tuple(round(v, 4) for v in q_sh))
print("file    q_sh:", tuple(round(v, 4) for v in q_sh_file), "| dot %.4f" % abs(float(sum(a*b for a, b in zip(q_sh, q_sh_file)))))
print("target ankle A:", tuple(round(v, 3) for v in A), "| evaluated ankle:", tuple(round(v, 3) for v in pb["foot.L"].head))
print("desired thigh dir:", tuple(round(v, 3) for v in th_dir), "| evaluated thigh dir:", tuple(round(v, 3) for v in th_dir_cur))
print("desired shin dir:", tuple(round(v, 3) for v in sh_dir), "| evaluated shin dir:", tuple(round(v, 3) for v in sh_dir_cur))
print("DEBUG_IK DONE")
