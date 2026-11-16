"""Measure the 333 forearm snap mechanism from the CSVs.

For source frames 10..32 (Blender frames 11..33), for L and R forearms,
print per frame:
  - child 2D angle (elbow->wrist), parent 2D angle (shoulder->elbow)
  - child 2D length (elbow->wrist distance, normalised units)
  - bend = wrap(child - parent)   [what v5 keys, x SIGN]
  - unwrapped child / parent / bend series
  - 3D vectors: child (dx,dy,dz), parent (dx,dy,dz), 3D angle between
    them (true anatomical bend), and 3D child length
Run on BOTH the smoothed CSV and the raw CSV for comparison.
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

def measure(path, label, lo=10, hi=32):
    rows = load(path)
    print(f"===== {label} : {path} =====")
    for side, (sh, el, wr) in (("L", ("l_shoulder", "l_elbow", "l_wrist")),
                               ("R", ("r_shoulder", "r_elbow", "r_wrist"))):
        print(f"--- forearm.{side} (source frame -> Blender frame = +1) ---")
        print(" srcF  child2D  par2D  childLen  bendWrap  child3Dlen  bend3D   wrist(x,y,z) elbow(x,y,z)")
        child, par, bend = [], [], []
        for sf in range(lo, hi + 1):
            r = rows.get(sf)
            if r is None:
                print(f"  {sf:3d}  MISSING")
                continue
            def pt(k):
                return (float(r[k + "_x"]), float(r[k + "_y"]), float(r[k + "_z"]))
            s, e, w = pt(sh), pt(el), pt(wr)
            c2 = seg_angle(e[:2], w[:2])
            p2 = seg_angle(s[:2], e[:2])
            clen2 = math.hypot(w[0] - e[0], w[1] - e[1])
            b = wrap_pi(c2 - p2)
            cv = (w[0] - e[0], w[1] - e[1], w[2] - e[2])
            pv = (e[0] - s[0], e[1] - s[1], e[2] - s[2])
            clen3 = math.sqrt(sum(x * x for x in cv))
            plen3 = math.sqrt(sum(x * x for x in pv))
            dot = sum(a * c for a, c in zip(cv, pv)) / (clen3 * plen3) if clen3 * plen3 > 0 else 0
            b3 = math.degrees(math.acos(max(-1.0, min(1.0, dot))))
            child.append(c2); par.append(p2); bend.append(b)
            print(f"  {sf:3d}  {math.degrees(c2):7.1f} {math.degrees(p2):7.1f}  {clen2:7.4f}  {math.degrees(b):8.1f}   {clen3:7.4f}  {b3:6.1f}   "
                  f"({w[0]:.3f},{w[1]:.3f},{w[2]:.3f}) ({e[0]:.3f},{e[1]:.3f},{e[2]:.3f})")
        cu, pu = unwrap(child), unwrap(par)
        bu = [c - p for c, p in zip(cu, pu)]
        print(f"  unwrapped child sweep: {math.degrees(cu[-1] - cu[0]):.1f} deg over window; "
              f"unwrapped bend f{lo}..f{hi}: " +
              " ".join(f"{math.degrees(v):.0f}" for v in bu))
        print(f"  bendWrap deltas/frame: " +
              " ".join(f"{math.degrees(wrap_pi(bend[i] - bend[i-1])):.0f}" for i in range(1, len(bend))))
        print(f"  unwrapped-bend deltas/frame: " +
              " ".join(f"{math.degrees(bu[i] - bu[i-1]):.0f}" for i in range(1, len(bu))))

measure("/home/hatch/workspace/pond-boots-work/w1-smoothing/v333_pose_smooth.csv", "SMOOTHED")
measure("/home/hatch/workspace/video-mocap/video333/v333_pose.csv", "RAW")
