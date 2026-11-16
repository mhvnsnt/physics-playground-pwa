"""Decide the v8 bend fix: compare 2D bend vs 3D bend across whole clips.

For each bend job (forearm L/R, shin L/R) and each frame, compute:
  - childLen2D (elbow->wrist / knee->ankle 2D distance)
  - bend2D: wrapped (child-parent) and unwrapped series
  - bend3D: unsigned angle between the 3D segment vectors
Where the segment is well-conditioned (childLen2D long), |bend2D| should
approx equal bend3D if the 3D angle is a valid substitute. Report the
agreement (median abs diff, allowing +-360 on the unwrapped value) in
length bins, per job, for 333 (smoothed CSV) and W2 (control clip).
"""
import csv, math

def wrap_pi(v):
    while v > math.pi:
        v -= 2.0 * math.pi
    while v < -math.pi:
        v += 2.0 * math.pi
    return v

def unwrap(vals):
    out, prev, off = [], None, 0.0
    for v in vals:
        if prev is None:
            out.append(v)
        else:
            d = v - prev
            if d > math.pi:
                off -= 2.0 * math.pi
            elif d < -math.pi:
                off += 2.0 * math.pi
            out.append(v + off)
        prev = v
    return out

def seg_angle(p1, p2):
    return math.atan2(p2[0] - p1[0], p2[1] - p1[1])

def load(path):
    rows = {}
    with open(path) as f:
        for r in csv.DictReader(f):
            if r.get("detected") != "1":
                continue
            rows[int(float(r["frame"]))] = r
    return rows

JOBS = {
    "forearm.L": ("l_shoulder", "l_elbow", "l_wrist"),
    "forearm.R": ("r_shoulder", "r_elbow", "r_wrist"),
    "shin.L": ("l_hip", "l_knee", "l_ankle"),
    "shin.R": ("r_hip", "r_knee", "r_ankle"),
}

def analyze(path, label):
    rows = load(path)
    frames = sorted(rows)
    print(f"===== {label}: {path} ({len(frames)} frames) =====")
    for job, (a, b, c) in JOBS.items():
        b2w, b3, lens = [], [], []
        for sf in frames:
            r = rows[sf]
            def pt(k):
                return (float(r[k + "_x"]), float(r[k + "_y"]), float(r[k + "_z"]))
            pa, pb, pc = pt(a), pt(b), pt(c)
            ch2 = seg_angle(pb[:2], pc[:2])
            pa2 = seg_angle(pa[:2], pb[:2])
            b2w.append(wrap_pi(ch2 - pa2))
            lens.append(math.hypot(pc[0] - pb[0], pc[1] - pb[1]))
            cv = (pc[0] - pb[0], pc[1] - pb[1], pc[2] - pb[2])
            pv = (pb[0] - pa[0], pb[1] - pa[1], pb[2] - pa[2])
            cl = math.sqrt(sum(x * x for x in cv))
            pl = math.sqrt(sum(x * x for x in pv))
            dot = sum(x * y for x, y in zip(cv, pv)) / (cl * pl) if cl * pl > 0 else 0
            b3.append(math.degrees(math.acos(max(-1.0, min(1.0, dot)))))
        b2u = unwrap(b2w)
        # agreement where well-conditioned: |bend2D| vs bend3D.
        # bend2D unwrapped may be offset by +-360; try all three.
        bins = {"long>=0.07": [], "mid 0.04-0.07": [], "short<0.04": []}
        for i, L in enumerate(lens):
            d = min(abs(abs(math.degrees(b2u[i])) - b3[i]),
                    abs(abs(math.degrees(b2u[i]) - 360) - b3[i]),
                    abs(abs(math.degrees(b2u[i]) + 360) - b3[i]))
            key = "long>=0.07" if L >= 0.07 else ("mid 0.04-0.07" if L >= 0.04 else "short<0.04")
            bins[key].append(d)
        med = lambda v: sorted(v)[len(v) // 2] if v else float("nan")
        print(f"  {job}: len median {med(lens):.4f} min {min(lens):.4f} max {max(lens):.4f}")
        for k, v in bins.items():
            if v:
                print(f"    {k}: n={len(v)} median||b2D|-b3D| = {med(v):.1f} deg, p90 = {sorted(v)[int(len(v)*0.9)]:.1f}")
        # bend3D smoothness: max frame-to-frame delta
        d3 = [abs(b3[i] - b3[i - 1]) for i in range(1, len(b3))]
        d2 = [abs(math.degrees(wrap_pi(b2w[i] - b2w[i - 1]))) for i in range(1, len(b2w))]
        print(f"    bend3D max d/frame {max(d3):.1f} median {med(d3):.1f} | bend2Dwrap max d/frame {max(d2):.1f} median {med(d2):.1f}")

analyze("/home/hatch/workspace/pond-boots-work/w1-smoothing/v333_pose_smooth.csv", "333 SMOOTHED")
analyze("/home/hatch/workspace/video-mocap/video333/v333_pose.csv", "333 RAW")
# W2 control: find its pose CSV
import glob
for p in sorted(glob.glob("/home/hatch/workspace/video-mocap/video471/*pose*.csv")):
    print("W2 candidate:", p)
