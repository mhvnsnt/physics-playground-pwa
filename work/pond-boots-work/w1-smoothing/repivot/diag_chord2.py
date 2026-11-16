import bpy, csv, math, json, sys
import numpy as np
from mathutils import Vector, Euler
sys.path.insert(0, "/home/hatch/workspace/pond-boots-work/w1-smoothing/repivot")
from actionlib import fcurve_map, count_fcurves

BLEND = "/home/hatch/workspace/models-do-top15/out/v471-pond-v10-life-elbow.blend"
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
print("action:", act.name, "fcurves:", count_fcurves(act))
rows = {}
with open(CSV) as fh:
    for r in csv.DictReader(fh):
        rows[int(float(r["frame"])) + 1] = r
frames = list(range(1868, 2104))
src = {}
for f in frames:
    r = rows[f]
    src[f] = dict(
        sh_x=(float(r["l_shoulder_x"]) + float(r["r_shoulder_x"])) / 2,
        sh_y=(float(r["l_shoulder_y"]) + float(r["r_shoulder_y"])) / 2,
        hip_cx=(float(r["l_hip_x"]) + float(r["r_hip_x"])) / 2,
        hip_cy=(float(r["l_hip_y"]) + float(r["r_hip_y"])) / 2)
def med3(key, f):
    i = frames.index(f)
    w = [src[ff][key] for ff in frames[max(0, i-1):min(len(frames), i+2)]]
    return float(np.median(w))
K = 5.10; X0 = -4.261; Z0 = 3.258
def ev(bone, prop, idx, f):
    fc = FCM.get((f'pose.bones["{bone}"].{prop}', idx))
    return fc.evaluate(f) if fc else 0.0
def chord_angle(c):
    return math.degrees(math.atan2(c.z, c.x))
out = []
print("f | tip | a_cur | a_star | Delta | slope d g/dtip | tip_needed(grid) | P_keepTip(X,Z) | P_star(X,Z)")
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
    tip = math.degrees(ev("Root", "rotation_euler", 1, f))
    loc = (ev("Root", "location", 0, f), ev("Root", "location", 2, f))
    Rcur = Euler((0.0, math.radians(tip), math.pi/2), "ZYX").to_matrix()
    Tcur = Vector((loc[0], 0.0, loc[1]))
    S_loc = Rcur.transposed() @ (S_cur - Tcur)
    P_loc = Rcur.transposed() @ (P_cur - Tcur)
    c_loc = S_loc - P_loc
    a_cur = chord_angle(S_cur - P_cur)
    shx, shy = med3("sh_x", f), med3("sh_y", f)
    hcx, hcy = med3("hip_cx", f), med3("hip_cy", f)
    Sx, Sz = X0 + K*shx, Z0 - K*shy
    dx, dz = shx - hcx, -(shy - hcy)
    L = math.hypot(dx, dz)
    u = (dx/L, dz/L)
    a_star = math.degrees(math.atan2(u[1], u[0]))
    Delta = (a_star - a_cur + 180) % 360 - 180
    def g(t):
        R = Euler((0.0, math.radians(t), math.pi/2), "ZYX").to_matrix()
        return chord_angle(R @ c_loc)
    slope = (g(tip + 5) - g(tip - 5)) / 10.0
    # grid search for tip achieving a_star, closest to current tip
    best, bestd = None, 1e9
    for t in np.arange(tip - 120, tip + 120, 0.5):
        d = abs((g(t) - a_star + 180) % 360 - 180)
        if d < bestd:
            bestd, best = d, t
    # keep tip, pin shoulders to S*: T_new = S* - Rcur @ S_loc ; P lands at:
    Tn = Vector((Sx, 0.0, Sz)) - Rcur @ S_loc
    P_keep = Rcur @ P_loc + Tn
    P_star = Vector((Sx, 0.0, Sz)) - Vector((u[0], 0.0, u[1])) * c_loc.length
    print("%d | %6.1f | %6.1f | %6.1f | %6.1f | %6.2f | %7.1f (err %.2f) | (%.2f,%.2f) | (%.2f,%.2f)" % (
        f, tip, a_cur, a_star, Delta, slope, best, bestd, P_keep.x, P_keep.z, P_star.x, P_star.z))
    out.append(dict(frame=f, tip=tip, a_cur=a_cur, a_star=a_star, Delta=Delta, slope=slope,
                    tip_needed=best, tip_needed_err=bestd,
                    c_loc=[c_loc.x, c_loc.y, c_loc.z], c_len=c_loc.length,
                    P_keep=[P_keep.x, P_keep.z], P_star=[P_star.x, P_star.z],
                    S_star=[Sx, Sz]))
json.dump(out, open("/home/hatch/workspace/pond-boots-work/w1-smoothing/repivot/diag_chord2.json","w"), indent=1)
print("DIAG_CHORD2 DONE")
