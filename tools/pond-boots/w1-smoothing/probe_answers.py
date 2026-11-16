# Probe-answer computations (pure Python, no Blender):
#  1. Elbow angle + elbow offset per arm per frame, from the probe JSON head/tail data
#     (bypasses the probe's f1945==f2056 offset bug — recomputed from raw head/tail).
#  2. Thigh Y-spread + spine-head Z + Root loc_z tops vs bottoms, from the probe JSON.
#  3. Source shoulder/hip/elbow signals at tops vs bottoms, from v471_pose.csv
#     (MediaPipe normalised coords; y down, x right; frame is the video frame).
import json, csv, math

TOPS = [1895, 1945, 1998, 2046]
BOTTOMS = [1870, 1925, 1976, 2027, 2078]

def v(a, b):
    return [b[i] - a[i] for i in range(3)]
def dot(a, b):
    return sum(a[i] * b[i] for i in range(3))
def nrm(a):
    return math.sqrt(dot(a, a))
def angle_deg(a, b):
    c = max(-1.0, min(1.0, dot(a, b) / (nrm(a) * nrm(b))))
    return round(math.degrees(math.acos(c)), 1)
def sub(a, b):
    return [a[i] - b[i] for i in range(3)]

probe = json.load(open("/tmp/probe_fullbody_v10.json"))
curves = probe["pose_curves_tops_bottoms"]

print("== 1. BAKE elbow angle (upper-arm vs forearm vectors) + elbow offset ==")
print("   (source reference: R elbow mean 96.1 deg, min 45.2 at f2056; L unknown)")
for label, frames in (("TOP", TOPS), ("BOT", BOTTOMS)):
    for f in frames:
        row = curves["tops" if label == "TOP" else "bottoms"][str(f)]
        for side in ("L", "R"):
            ua = row["upper_arm.%s" % side]
            fa = row["forearm.%s" % side]
            uv = v(ua["head"], ua["tail"])   # shoulder -> elbow
            fv = v(fa["head"], fa["tail"])   # elbow -> wrist
            ang = angle_deg(uv, fv)
            # perpendicular distance from elbow (forearm head) to shoulder->wrist line
            S = ua["head"]; W = fa["tail"]; E = fa["head"]
            SW = v(S, W); SE = v(S, E)
            t = dot(SE, SW) / dot(SW, SW)
            closest = [S[i] + t * SW[i] for i in range(3)]
            off = round(nrm(sub(E, closest)), 4)
            print("   f%d %s elbow_angle=%s deg  offset=%.4f m  (t=%.2f)" % (f, side, ang, off, t))

print("== 2. BAKE pelvis / thigh ==")
for label, frames in (("TOP", TOPS), ("BOT", BOTTOMS)):
    sp = [curves["tops" if label == "TOP" else "bottoms"][str(f)]["spine"]["head"][2] for f in frames]
    rt = [curves["tops" if label == "TOP" else "bottoms"][str(f)]["Root"]["loc"][2] for f in frames]
    print("   %s spine-head-Z mean=%.4f m (values %s)" % (label, sum(sp)/len(sp), [round(x,3) for x in sp]))
    print("   %s Root-loc-Z  mean=%.4f m (values %s)" % (label, sum(rt)/len(rt), [round(x,3) for x in rt]))
    # thigh direction: head->tail, angle from vertical (+Z) and Y-spread
    for side in ("L", "R"):
        th = [curves["tops" if label == "TOP" else "bottoms"][str(f)]["thigh.%s" % side] for f in frames]
        angs = [angle_deg(v(t["head"], t["tail"]), [0,0,1]) for t in th]
        yspread = [round(t["tail"][1] - t["head"][1], 4) for t in th]
        print("   %s thigh.%s angle-from-vertical=%s deg  tailY-headY=%s" % (label, side, angs, yspread))

print("== 3. SOURCE (v471_pose.csv) shoulder / hip / elbow at tops vs bottoms ==")
rows = {}
with open("/home/hatch/workspace/video-mocap/video471/v471_pose.csv") as fh:
    rd = csv.DictReader(fh)
    for r in rd:
        try:
            f = int(r["frame"])
        except Exception:
            continue
        if f in TOPS or f in BOTTOMS:
            rows[f] = r
print("   frames found in pose csv: %s" % sorted(rows))
def pt(r, name):
    try:
        return (float(r[name + "_x"]), float(r[name + "_y"]))
    except Exception:
        return None
for label, frames in (("TOP", TOPS), ("BOT", BOTTOMS)):
    sh_y, hip_y = [], []
    elb = {"L": [], "R": []}
    for f in frames:
        r = rows.get(f)
        if not r:
            continue
        ls, rs = pt(r, "l_shoulder"), pt(r, "r_shoulder")
        lh, rh = pt(r, "l_hip"), pt(r, "r_hip")
        if ls and rs:
            sh_y.append((ls[1] + rs[1]) / 2)
        if lh and rh:
            hip_y.append((lh[1] + rh[1]) / 2)
        for side, s, e, w in (("L", "l_shoulder", "l_elbow", "l_wrist"),
                              ("R", "r_shoulder", "r_elbow", "r_wrist")):
            S, E, W = pt(r, s), pt(r, e), pt(r, w)
            if S and E and W:
                a = angle_deg([S[0]-E[0], S[1]-E[1], 0], [W[0]-E[0], W[1]-E[1], 0])
                elb[side].append(a)
    print("   %s shoulder_mid_y mean=%.4f (n=%d)  hip_mid_y mean=%.4f (n=%d)" % (
        label, sum(sh_y)/len(sh_y) if sh_y else float("nan"), len(sh_y),
        sum(hip_y)/len(hip_y) if hip_y else float("nan"), len(hip_y)))
    for side in ("L", "R"):
        if elb[side]:
            print("   %s elbow %s angle mean=%.1f deg values=%s" % (label, side, sum(elb[side])/len(elb[side]), elb[side]))
