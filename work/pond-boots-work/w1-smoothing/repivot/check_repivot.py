import bpy, csv, math, json, sys
import numpy as np
from mathutils import Vector
sys.path.insert(0, "/home/hatch/workspace/pond-boots-work/w1-smoothing/repivot")
from actionlib import count_fcurves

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
print("active action:", act.name, "fcurves:", count_fcurves(act))
print("actions in file:", [a.name for a in bpy.data.actions])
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
        hip_cy=(float(r["l_hip_y"]) + float(r["r_hip_y"])) / 2,
        l_ankle=(float(r["l_ankle_x"]), float(r["l_ankle_y"])),
        r_ankle=(float(r["r_ankle_x"]), float(r["r_ankle_y"])))
def med3(key, f):
    i = frames.index(f)
    return float(np.median([src[ff][key] for ff in frames[max(0,i-1):min(len(frames),i+2)]]))
def med3pt(key, f):
    i = frames.index(f)
    w = [src[ff][key] for ff in frames[max(0,i-1):min(len(frames),i+2)]]
    return (float(np.median([p[0] for p in w])), float(np.median([p[1] for p in w])))
K = 5.10; X0 = -4.261; Z0 = 3.258
S_err, P_err = [], []
A_err = {"L": [], "R": []}
S_traj, P_traj = [], []
planted_err = {"L": [], "R": []}
for f in frames:
    scene.frame_set(f)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    ae = arm.evaluated_get(dg)
    pb = ae.pose.bones
    def mid(bn):
        h = Vector(pb[bn].head)
        return Vector((h.x, 0.0, h.z))
    S = (mid("shoulder.L") + mid("shoulder.R")) / 2
    P = (mid("pelvis.L") + mid("pelvis.R")) / 2
    Sx, Sz = X0 + K*med3("sh_x", f), Z0 - K*med3("sh_y", f)
    hcx, hcy = med3("hip_cx", f), med3("hip_cy", f)
    dx, dz = med3("sh_x", f)-hcx, -(med3("sh_y", f)-hcy)
    L = math.hypot(dx, dz); u = (dx/L, dz/L)
    # chord length from the model (use the evaluated chord)
    chord = (S - P).length
    Px, Pz = Sx - chord*u[0], Sz - chord*u[1]
    S_err.append((S - Vector((Sx, 0, Sz))).length)
    P_err.append((P - Vector((Px, 0, Pz))).length)
    S_traj.append((S.x, S.z)); P_traj.append((P.x, P.z))
    for side, bn in (("L", "foot.L"), ("R", "foot.R")):
        ax, ay = med3pt(("l_ankle" if side=="L" else "r_ankle"), f)
        Tx, Tz = X0 + K*ax, Z0 - K*ay
        A = Vector(pb[bn].head)
        A_err[side].append((A - Vector((Tx, A.y, Tz))).length)
        # planted check: heel segments
        segs = {"L": [(1868,1882),(1926,1985),(2028,2089)],
                "R": [(1868,1935),(1981,2034),(2081,2103)]}[side]
        if any(s0 <= f <= s1 for s0, s1 in segs):
            # sole Z = ankle Z - ankle_height (0.199); floor -0.2009
            planted_err[side].append(A.z - 0.199 - (-0.2009))
S_traj = np.array(S_traj); P_traj = np.array(P_traj)
print("SHOULDER err vs S*: max %.4f median %.4f (units)" % (max(S_err), float(np.median(S_err))))
print("PELVIS err vs P*: max %.4f median %.4f" % (max(P_err), float(np.median(P_err))))
print("SHOULDER travel: X range %.3f Z range %.3f | total path %.3f" % (
    S_traj[:,0].max()-S_traj[:,0].min(), S_traj[:,1].max()-S_traj[:,1].min(),
    float(np.sum(np.linalg.norm(np.diff(S_traj, axis=0), axis=1)))))
print("SHOULDER Z: min %.3f max %.3f median %.3f" % (S_traj[:,1].min(), S_traj[:,1].max(), float(np.median(S_traj[:,1]))))
print("PELVIS travel: X range %.3f Z range %.3f | Z min %.3f max %.3f median %.3f" % (
    P_traj[:,0].max()-P_traj[:,0].min(), P_traj[:,1].max()-P_traj[:,1].min(),
    P_traj[:,1].min(), P_traj[:,1].max(), float(np.median(P_traj[:,1]))))
for side in ("L", "R"):
    e = np.array(A_err[side])
    pe = np.array(planted_err[side]) if planted_err[side] else np.array([0.0])
    print("ANKLE %s err vs mapped target: max %.3f median %.3f | planted sole-vs-floor: min %.3f max %.3f (n=%d)" % (
        side, e.max(), float(np.median(e)), pe.min(), pe.max(), len(pe)))
print("CHECK_REPIVOT DONE")
