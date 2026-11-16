#!/usr/bin/env python3
"""Mocap completion — leg fill via two-bone IK + foot planting (animation layering).

Method (industry standard: foot IK / foot planting, the layer games use):
  The tracked hips drive a procedural leg layer. For each shot (segment) the
  feet are PLANTED on the floor (fixed ankle point, one per leg per segment);
  the knee is solved by two-bone IK from the tracked hip to the planted
  ankle. The result is layered under the tracked torso/face: the base motion
  is measured, the legs are a procedural additive layer, never presented as
  tracked. Completed joints are marked *_completed=1 in the output CSV so
  any reader can tell inferred from tracked. The original CSV is untouched.

Why IK + foot planting (not a learned model) for THIS case:
  The legs are 100% occluded in every frame (behind a countertop) and the
  subject is standing still, posing. There is no leg motion to recover — the
  only honest completion is a plausible standing pose (feet planted, legs
  straight, following the tracked hips). A diffusion inpainting model would
  produce the same generic standing pose with far more compute and no
  measured advantage. Diffusion inpainting is the right tool for PARTIALLY
  occluded MOVING joints (a different case); see MOCAP-COMPLETION-887.md.

Geometry (front view, standing):
  leg_length = LEG_RATIO * median_torso_dy, LEG_RATIO = 1.77
    (hip->ankle ~0.53 x stature, shoulder->hip ~0.30 x stature).
  thigh = shin = 0.5 * leg_length.
  Ankle (per leg, per segment) = (median hip_x in segment,
                                  median hip_y in segment + leg_length).
  Knee = point on the hip->ankle line at distance `thigh` from the hip
    (two-bone IK; in a front view the knee bend is out of the image plane,
    so the 2D knee lies on the hip-ankle line).
  Hips not ok in a frame are linearly interpolated within the segment.
  Frames with no person (shot 0, the package close-up) are left untouched.

Usage:
  python3 complete_legs.py --pose v887_pose.csv --out v887_pose_completed.csv \
      --cuts 29,91,247,335,429 --json v887_completion.json
  --cuts are the first frame of each new shot (segment starts). Segment 0
  (frames before the first cut) is skipped (no person / package shot).
"""
import argparse, csv, json, math, statistics

LEG_RATIO = 1.77          # hip->ankle / shoulder->hip (standard proportions)
COMPLETED_V = 0.9         # visibility written for completed joints (>=0.5 so the retarget keys them)

def med(xs):
    return statistics.median(xs) if xs else None

def interp(series):
    """Linear-interpolate None gaps; hold nearest at the edges. series: list of float|None."""
    n = len(series)
    out = list(series)
    # forward fill for leading Nones, backward for trailing, linear inside
    known = [i for i, v in enumerate(out) if v is not None]
    if not known:
        return out
    for i in range(known[0]):
        out[i] = out[known[0]]
    for i in range(known[-1] + 1, n):
        out[i] = out[known[-1]]
    for a, b in zip(known, known[1:]):
        if b - a > 1:
            va, vb = out[a], out[b]
            for i in range(a + 1, b):
                out[i] = va + (vb - va) * (i - a) / (b - a)
    return out

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--pose", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--json", required=True)
    p.add_argument("--cuts", required=True,
                   help="comma-separated first frame of each new shot, e.g. 29,91,247,335,429")
    p.add_argument("--ratio", type=float, default=LEG_RATIO)
    args = p.parse_args()

    cuts = [int(c) for c in args.cuts.split(",") if c.strip() != ""]
    rows = list(csv.DictReader(open(args.pose)))
    fieldnames = list(rows[0].keys())
    n = len(rows)
    frames = [int(r["frame"]) for r in rows]
    fmin, fmax = min(frames), max(frames)

    # --- median torso vertical (shoulder_y -> hip_y) over ok frames ---
    dys = []
    for r in rows:
        if r["l_shoulder_ok"] == "1" and r["l_hip_ok"] == "1":
            dys.append(float(r["l_hip_y"]) - float(r["l_shoulder_y"]))
        if r["r_shoulder_ok"] == "1" and r["r_hip_ok"] == "1":
            dys.append(float(r["r_hip_y"]) - float(r["r_shoulder_y"]))
    torso_dy = med(dys)
    leg_length = args.ratio * torso_dy
    thigh = 0.5 * leg_length
    shin = 0.5 * leg_length

    # --- segments: [cuts[0], cuts[1]-1], [cuts[1], cuts[2]-1], ..., [cuts[-1], fmax] ---
    segs = []
    for i, c in enumerate(cuts):
        start = c
        end = (cuts[i + 1] - 1) if i + 1 < len(cuts) else fmax
        segs.append((start, end))
    # frames before the first cut are the no-person shot: no completion.
    seg_of = {}
    for (s, e) in segs:
        for f in range(s, e + 1):
            seg_of[f] = (s, e)

    # --- per-frame hip series (interpolated within segment) ---
    # Build hip x/y per leg, using ok frames only, then interpolate within each segment.
    def hip_series(prefix):
        xs, ys = {}, {}
        for r in rows:
            f = int(r["frame"])
            if r[prefix + "_ok"] == "1":
                xs[f] = float(r[prefix + "_x"])
                ys[f] = float(r[prefix + "_y"])
        return xs, ys

    completed = {}   # frame -> dict of completed joint values
    seg_info = []
    for (s, e) in segs:
        # median hip per leg within this segment (ok frames only)
        plants = {}
        for prefix in ("l_hip", "r_hip"):
            xs = [float(r[prefix + "_x"]) for r in rows
                  if s <= int(r["frame"]) <= e and r[prefix + "_ok"] == "1"]
            ys = [float(r[prefix + "_y"]) for r in rows
                  if s <= int(r["frame"]) <= e and r[prefix + "_ok"] == "1"]
            if not xs:
                plants[prefix] = None
                continue
            mx, my = med(xs), med(ys)
            plants[prefix] = (mx, my + leg_length)   # ankle: fixed foot plant
        seg_info.append({"segment": [s, e],
                         "ankle_l": plants.get("l_hip"),
                         "ankle_r": plants.get("r_hip")})
        # interpolate hips within this segment
        for prefix, ankle in (("l_hip", plants.get("l_hip")),
                              ("r_hip", plants.get("r_hip"))):
            if ankle is None:
                continue
            ax, ay = ankle
            # series over the segment, None where not ok
            fx = [None] * (e - s + 1)
            fy = [None] * (e - s + 1)
            for r in rows:
                f = int(r["frame"])
                if s <= f <= e and r[prefix + "_ok"] == "1":
                    fx[f - s] = float(r[prefix + "_x"])
                    fy[f - s] = float(r[prefix + "_y"])
            fx = interp(fx)
            fy = interp(fy)
            side = "l" if prefix.startswith("l_") else "r"
            for i, f in enumerate(range(s, e + 1)):
                hx, hy = fx[i], fy[i]
                if hx is None or hy is None:
                    continue
                # two-bone IK: knee on hip->ankle line at distance `thigh` from hip
                dx, dy = ax - hx, ay - hy
                dist = math.hypot(dx, dy)
                if dist < 1e-6:
                    continue
                t = thigh / dist
                if t > 1.0:
                    t = 1.0
                kx, ky = hx + t * dx, hy + t * dy
                c = completed.setdefault(f, {})
                c[side + "_knee_x"] = kx
                c[side + "_knee_y"] = ky
                c[side + "_ankle_x"] = ax
                c[side + "_ankle_y"] = ay
                c[side + "_knee_completed"] = 1
                c[side + "_ankle_completed"] = 1

    # --- write completed CSV (original columns + *_completed flags) ---
    extra = ["l_knee_completed", "r_knee_completed",
             "l_ankle_completed", "r_ankle_completed"]
    for col in extra:
        if col not in fieldnames:
            fieldnames.append(col)
    n_completed_frames = 0
    n_knee = n_ankle = 0
    with open(args.out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for r in rows:
            fnum = int(r["frame"])
            out_r = dict(r)
            for col in extra:
                out_r[col] = "0"
            c = completed.get(fnum)
            if c:
                n_completed_frames += 1
                for side in ("l", "r"):
                    kx = c.get(side + "_knee_x")
                    ax_ = c.get(side + "_ankle_x")
                    if kx is not None:
                        n_knee += 1
                        out_r[side + "_knee_x"] = "%.4f" % kx
                        out_r[side + "_knee_y"] = "%.4f" % c[side + "_knee_y"]
                        out_r[side + "_knee_z"] = "0.0"
                        out_r[side + "_knee_v"] = "%.3f" % COMPLETED_V
                        out_r[side + "_knee_ok"] = "1"
                        out_r[side + "_knee_mask"] = "1"
                        out_r[side + "_knee_raw_x"] = "%.4f" % kx
                        out_r[side + "_knee_raw_y"] = "%.4f" % c[side + "_knee_y"]
                        out_r[side + "_knee_completed"] = "1"
                    if ax_ is not None:
                        n_ankle += 1
                        out_r[side + "_ankle_x"] = "%.4f" % ax_
                        out_r[side + "_ankle_y"] = "%.4f" % c[side + "_ankle_y"]
                        out_r[side + "_ankle_z"] = "0.0"
                        out_r[side + "_ankle_v"] = "%.3f" % COMPLETED_V
                        out_r[side + "_ankle_ok"] = "1"
                        out_r[side + "_ankle_mask"] = "1"
                        out_r[side + "_ankle_raw_x"] = "%.4f" % ax_
                        out_r[side + "_ankle_raw_y"] = "%.4f" % c[side + "_ankle_y"]
                        out_r[side + "_ankle_completed"] = "1"
            w.writerow(out_r)

    # --- verification: thigh/shin angles from the completed positions ---
    # Angle convention: image coords, y=0 top; angle of a segment in degrees
    # from straight down (0 = pointing down, + = tilted). Report ranges.
    def seg_angle(x1, y1, x2, y2):
        # direction of (x1,y1)->(x2,y2); 0 deg = straight down (+y)
        dx, dy = x2 - x1, y2 - y1
        return math.degrees(math.atan2(dx, dy))

    thigh_angles, shin_angles, knee_bends = [], [], []
    for r in rows:
        fnum = int(r["frame"])
        c = completed.get(fnum)
        if not c:
            continue
        for side in ("l", "r"):
            if side + "_knee_x" not in c:
                continue
            hx = float(r[side + "_hip_x"]) if r[side + "_hip_ok"] == "1" else None
            # use the (possibly interpolated) hip from the completed record:
            # recompute from the stored knee/ankle + thigh length is complex;
            # instead use the CSV hip when ok, else skip the angle check.
            if hx is None:
                continue
            hy = float(r[side + "_hip_y"])
            kx, ky = c[side + "_knee_x"], c[side + "_knee_y"]
            ax_, ay_ = c[side + "_ankle_x"], c[side + "_ankle_y"]
            thigh_angles.append(seg_angle(hx, hy, kx, ky))
            shin_angles.append(seg_angle(kx, ky, ax_, ay_))
            # knee bend = angle between thigh and shin directions
            import math as _m
            t = _m.atan2(kx - hx, ky - hy)
            s = _m.atan2(ax_ - kx, ay_ - ky)
            knee_bends.append(abs(_m.degrees(t - s)))

    def stats(xs):
        if not xs:
            return None
        return {"n": len(xs), "median": round(med(xs), 2),
                "min": round(min(xs), 2), "max": round(max(xs), 2)}

    report = {
        "method": "animation layering: two-bone IK + foot planting (procedural additive layer under tracked torso/face)",
        "tool": "complete_legs.py (thin glue around the tracked CSVs; IK math is the standard two-bone solve, no learned model)",
        "licence": "own glue (no third-party model); the IK/foot-planting technique is the industry-standard game method (Unreal Control Rig / Final IK pattern), not copied code",
        "cost": "free",
        "input": args.pose,
        "output": args.out,
        "frames": n,
        "cuts": cuts,
        "segments": seg_info,
        "torso_dy_median": round(torso_dy, 4),
        "leg_length": round(leg_length, 4),
        "thigh": round(thigh, 4),
        "shin": round(shin, 4),
        "leg_ratio": args.ratio,
        "completed_frames": n_completed_frames,
        "knees_completed": n_knee,
        "ankles_completed": n_ankle,
        "thigh_angle_deg_from_down": stats(thigh_angles),
        "shin_angle_deg_from_down": stats(shin_angles),
        "knee_bend_deg": stats(knee_bends),
        "note": ("Completed knees/ankles are INFERRED (foot planted, IK from tracked hips), "
                 "not tracked. Marked *_completed=1. Ankles sit below the frame "
                 "(y>1) because the feet are behind the countertop and below the "
                 "frame edge; the overlay draws the completed thighs (in-frame) only. "
                 "Heels/feet are NOT completed (the retarget does not key the foot "
                 "bone; it stays in rest pose, flat on the floor)."),
    }
    with open(args.json, "w") as f:
        json.dump(report, f, indent=1)
    print(json.dumps(report, indent=1))

if __name__ == "__main__":
    main()
