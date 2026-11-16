import bpy, csv, math, json
import numpy as np
from mathutils import Vector, Euler

BLEND = "/home/hatch/workspace/models-do-top15/out/v471-pond-v10-life-elbow.blend"
CSV   = "/home/hatch/workspace/pond-boots-work/w1-smoothing/v471_pose_smooth.csv"
bpy.ops.wm.open_mainfile(filepath=BLEND)
arm = bpy.data.objects.get("tsuyu rig")
scene = bpy.context.scene
arm.data.pose_position = "POSE"
bpy.context.view_layer.update()
# wiggle off for determinism
try:
    arm.data["wiggle_enable"] = False
except Exception:
    pass
import sys; sys.path.insert(0, "/home/hatch/workspace/pond-boots-work/w1-smoothing/repivot")
from actionlib import fcurve_map, count_fcurves
act = arm.animation_data.action
print("action:", act.name, "fcurves:", count_fcurves(act))
FCM = fcurve_map(act)
rows = {}
with open(CSV) as fh:
    for r in csv.DictReader(fh):
        rows[int(float(r["frame"])) + 1] = r   # CSV frame + 1 = Blender frame
def fcurve(bone, prop, idx):
    return FCM.get((f'pose.bones["{bone}"].{prop}', idx))
def ev(fc, f):
    return fc.evaluate(f) if fc else 0.0
# median-3 filter on source shoulder/hip
def med3(vals, i):
    w = vals[max(0,i-1):min(len(vals),i+2)]
    return float(np.median(w))
src = {}
frames = sorted(rows.keys())
for i, f in enumerate(frames):
    r = rows[f]
    src[f] = dict(
        sh_x=(float(r["l_shoulder_x"]) + float(r["r_shoulder_x"])) / 2,
        sh_y=(float(r["l_shoulder_y"]) + float(r["r_shoulder_y"])) / 2,
        hip_cx=(float(r["l_hip_x"]) + float(r["r_hip_x"])) / 2,
        hip_cy=(float(r["l_hip_y"]) + float(r["r_hip_y"])) / 2,
        heel_l=float(r["l_heel_y"]), heel_r=float(r["r_heel_y"]),
    )
def sm(f, key):
    idx = frames.index(f)
    return med3([src[ff][key] for ff in frames], idx)
K = 5.10; X0 = -4.261; Z0 = 3.258
def src_world(f):
    shx, shy = sm(f, "sh_x"), sm(f, "sh_y")
    hcx, hcy = sm(f, "hip_cx"), sm(f, "hip_cy")
    Sx = X0 + K*shx; Sz = Z0 - K*shy
    dx = shx - hcx; dz = -(shy - hcy)
    L = math.hypot(dx, dz)
    return (Sx, Sz), (dx/L, dz/L), math.degrees(math.atan2(dz, dx))
print("frame | tip | S_cur(X,Z) | P_cur(X,Z) | a_cur | a_star | Delta | tip_new | S_new | P_new")
out = []
for f in [1868, 1880, 1900, 1923, 1950, 1974, 2000, 2025, 2050, 2075, 2103]:
    scene.frame_set(f)
    bpy.context.view_layer.update()
    pb = arm.pose.bones
    def mid(bn):
        b = pb[bn]
        h = arm.matrix_world @ b.head
        return Vector((h.x, 0.0, h.z))
    S_cur = (mid("shoulder.L") + mid("shoulder.R")) / 2
    P_cur = (mid("pelvis.L") + mid("pelvis.R")) / 2
    tip = math.degrees(ev(fcurve("Root", "rotation_euler", 1), f))
    loc = (ev(fcurve("Root", "location", 0), f), ev(fcurve("Root", "location", 2), f))
    Rcur = Euler((0.0, math.radians(tip), math.pi/2), "ZYX").to_matrix()
    Tcur = Vector((loc[0], 0.0, loc[1]))
    S_loc = Rcur.transposed() @ (S_cur - Tcur)
    P_loc = Rcur.transposed() @ (P_cur - Tcur)
    c_loc = S_loc - P_loc
    a_cur = math.degrees(math.atan2(S_cur.z - P_cur.z, S_cur.x - P_cur.x))
    (Sx, Sz), u, a_star = src_world(f)
    # solve tip_new: R(tip_new) @ c_loc parallel to u
    def g(t):
        R = Euler((0.0, math.radians(t), math.pi/2), "ZYX").to_matrix()
        w = R @ c_loc
        return math.degrees(math.atan2(w.z, w.x))
    target = math.degrees(math.atan2(u[1], u[0]))
    t = tip
    for _ in range(6):
        d = (g(t) - target + 180) % 360 - 180
        t = t - d  # slope ~ -1
        if abs(d) < 0.01:
            break
    tip_new = t
    Rn = Euler((0.0, math.radians(tip_new), math.pi/2), "ZYX").to_matrix()
    Tn = Vector((Sx, 0.0, Sz)) - Rn @ S_loc
    S_new = Rn @ S_loc + Tn
    P_new = Rn @ P_loc + Tn
    print("%d | %7.2f | (%.3f,%.3f) | (%.3f,%.3f) | %7.2f | %7.2f | %7.2f | %7.2f | (%.3f,%.3f) | (%.3f,%.3f)" % (
        f, tip, S_cur.x, S_cur.z, P_cur.x, P_cur.z, a_cur, a_star,
        (target - a_cur + 180) % 360 - 180, tip_new, S_new.x, S_new.z, P_new.x, P_new.z))
    out.append(dict(frame=f, tip=tip, tip_new=tip_new, delta_tip=tip_new-tip,
                    S_cur=[S_cur.x, S_cur.z], P_cur=[P_cur.x, P_cur.z],
                    a_cur=a_cur, a_star=a_star, S_star=[Sx, Sz], P_new=[P_new.x, P_new.z]))
json.dump(out, open("/home/hatch/workspace/pond-boots-work/w1-smoothing/repivot/diag_chord.json","w"), indent=1)
print("DIAG_CHORD DONE")
