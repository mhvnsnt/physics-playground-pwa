#!/usr/bin/env python3
"""Mocap completion for Pond 295 — leg fill via two-bone IK + foot planting.

Adapted from complete_legs.py (the 887 pilot) for the 295 CSV format:
  - 295 has NO _ok/_mask/_raw_* columns: ok-test is _v >= 0.5; completed
    joints get _v = 0.9 + *_completed = 1 flags (no _ok/_mask columns added).
  - ONE segment, frames 0-91, no cuts.
  - Leg length is MEASURED from her own tracked left knee (thigh =
    median hip->knee distance; leg = 2x thigh), cross-checked against the
    887 pilot's 1.77 * torso_dy ratio. Both agree within 3% here.
  - Only the missing joints are completed: r_knee (0 good frames),
    l_ankle + r_ankle (0 good frames, below the frame edge). l_knee stays
    tracked (91% good, gap-filled + smoothed by smooth_pose_295.py).
    Heels/feet are NOT completed (the v5 retarget never keys foot bones;
    feet sit below the frame and stay at rest, flat).
  - RIGHT leg: ankle plant = (median hip_x, median hip_y + leg_length),
    knee = point on the hip->ankle line at distance `thigh` from the hip.
    Straight down, neutral (the leg is fully occluded; same as the 887 pilot).
  - LEFT leg: the tracked thigh angles OUT (~-40 deg from down — she stands
    with the left leg stepped out, seen on source frame f45), so a fixed
    plant below the hip would bend the standing knee ~68 deg. Instead the
    left ankle EXTENDS the tracked thigh direction per frame
    (ankle = knee + unit(knee - hip) * shin), keeping the leg straight.
  - Hips are interpolated within the segment; as her hips sway the right
    leg follows them.

Usage:
  python3 complete_legs_295.py --pose v295_pose_smooth.csv \
      --out v295_pose_smooth_completed.csv --json v295_completion.json
"""
import argparse, csv, json, math, statistics

COMPLETED_V = 0.9         # visibility written for completed joints (>=0.5 so the retarget keys them)

def med(xs):
    return statistics.median(xs) if xs else None

def interp(series):
    """Linear-interpolate None gaps; hold nearest at the edges."""
    n = len(series)
    out = list(series)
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
    args = p.parse_args()

    rows = list(csv.DictReader(open(args.pose)))
    fieldnames = list(rows[0].keys())
    n = len(rows)
    frames = [int(r["frame"]) for r in rows]
    fmin, fmax = min(frames), max(frames)
    assert (fmin, fmax) == (0, 91), f"expected frames 0-91, got {fmin}-{fmax}"

    def ok(r, j):
        return float(r[j + "_v"]) >= 0.5

    # --- median torso vertical (shoulder_y -> hip_y) over ok frames ---
    dys = []
    for r in rows:
        for s in ("l", "r"):
            if ok(r, s + "_shoulder") and ok(r, s + "_hip"):
                dys.append(float(r[s + "_hip_y"]) - float(r[s + "_shoulder_y"]))
    torso_dy = med(dys)
    leg_ratio = 1.77 * torso_dy

    # --- MEASURED thigh: median hip->knee distance on the tracked left leg ---
    hk = []
    for r in rows:
        if ok(r, "l_knee") and ok(r, "l_hip"):
            dx = float(r["l_knee_x"]) - float(r["l_hip_x"])
            dy = float(r["l_knee_y"]) - float(r["l_hip_y"])
            hk.append(math.hypot(dx, dy))
    thigh = med(hk)
    leg_length = 2.0 * thigh
    shin = thigh

    # --- one segment [0, 91]; ankle plants ---
    # RIGHT leg (never tracked): fixed plant below the median right hip
    # (straight down, neutral standing pose) + IK knee on the hip->plant
    # line. The right leg is fully occluded in the source; straight down is
    # the honest neutral, same as the 887 pilot.
    # LEFT leg (knee tracked, 91% good): the tracked thigh angles OUT
    # (~-40 deg from down — she stands with the left leg stepped out, seen
    # on source frame f45). A fixed plant below the hip would force the
    # shin to angle back +28 deg and bend the knee ~68 deg on a standing
    # leg — WRONG, and visible in the render (the render shows the full
    # legs, feet included). So the left ankle EXTENDS the tracked thigh
    # direction per frame: ankle = knee + unit(knee - hip) * shin. The leg
    # stays straight (bend ~0 deg), ankle below the frame, out to the side.
    plants = {}
    for prefix in ("l_hip", "r_hip"):
        xs = [float(r[prefix + "_x"]) for r in rows if ok(r, prefix)]
        ys = [float(r[prefix + "_y"]) for r in rows if ok(r, prefix)]
        plants[prefix] = (med(xs), med(ys) + leg_length)

    completed = {}
    # right leg: fixed plant + IK knee
    ax, ay = plants["r_hip"]
    fx = [None] * n
    fy = [None] * n
    for i, r in enumerate(rows):
        if ok(r, "r_hip"):
            fx[i] = float(r["r_hip_x"])
            fy[i] = float(r["r_hip_y"])
    fx = interp(fx)
    fy = interp(fy)
    for i, f in enumerate(frames):
        hx, hy = fx[i], fy[i]
        if hx is None or hy is None:
            continue
        dx, dy = ax - hx, ay - hy
        dist = math.hypot(dx, dy)
        if dist < 1e-6:
            continue
        t = thigh / dist
        if t > 1.0:
            t = 1.0
        kx, ky = hx + t * dx, hy + t * dy
        c = completed.setdefault(f, {})
        c["r_knee_x"] = kx
        c["r_knee_y"] = ky
        c["r_knee_completed"] = 1
        c["r_ankle_x"] = ax
        c["r_ankle_y"] = ay
        c["r_ankle_completed"] = 1
    # left leg: ankle extends the tracked thigh direction per frame
    for i, r in enumerate(rows):
        f = frames[i]
        if not (ok(r, "l_hip") and ok(r, "l_knee")):
            continue
        hx, hy = float(r["l_hip_x"]), float(r["l_hip_y"])
        kx, ky = float(r["l_knee_x"]), float(r["l_knee_y"])
        dx, dy = kx - hx, ky - hy
        dist = math.hypot(dx, dy)
        if dist < 1e-6:
            continue
        ux, uy = dx / dist, dy / dist
        ax_, ay_ = kx + ux * shin, ky + uy * shin
        c = completed.setdefault(f, {})
        c["l_ankle_x"] = ax_
        c["l_ankle_y"] = ay_
        c["l_ankle_completed"] = 1

    # --- write completed CSV (original columns + *_completed flags) ---
    extra = ["r_knee_completed", "l_ankle_completed", "r_ankle_completed"]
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
                if "r_knee_x" in c:
                    n_knee += 1
                    out_r["r_knee_x"] = "%.4f" % c["r_knee_x"]
                    out_r["r_knee_y"] = "%.4f" % c["r_knee_y"]
                    out_r["r_knee_z"] = "0.0"
                    out_r["r_knee_v"] = "%.3f" % COMPLETED_V
                    out_r["r_knee_completed"] = "1"
                for side in ("l", "r"):
                    if side + "_ankle_x" in c:
                        n_ankle += 1
                        out_r[side + "_ankle_x"] = "%.4f" % c[side + "_ankle_x"]
                        out_r[side + "_ankle_y"] = "%.4f" % c[side + "_ankle_y"]
                        out_r[side + "_ankle_z"] = "0.0"
                        out_r[side + "_ankle_v"] = "%.3f" % COMPLETED_V
                        out_r[side + "_ankle_completed"] = "1"
            w.writerow(out_r)

    # --- verification: thigh/shin angles from the completed positions ---
    def seg_angle(x1, y1, x2, y2):
        dx, dy = x2 - x1, y2 - y1
        return math.degrees(math.atan2(dx, dy))

    thigh_angles, shin_angles, knee_bends = [], [], []
    l_ankles = []
    for r in rows:
        fnum = int(r["frame"])
        c = completed.get(fnum)
        if not c:
            continue
        # right leg: completed knee + ankle vs tracked hip
        hx, hy = float(r["r_hip_x"]), float(r["r_hip_y"])
        kx, ky = c["r_knee_x"], c["r_knee_y"]
        ax_, ay_ = c["r_ankle_x"], c["r_ankle_y"]
        thigh_angles.append(seg_angle(hx, hy, kx, ky))
        shin_angles.append(seg_angle(kx, ky, ax_, ay_))
        t = math.atan2(kx - hx, ky - hy)
        s = math.atan2(ax_ - kx, ay_ - ky)
        knee_bends.append(abs(math.degrees(t - s)))
        # left leg: tracked hip + tracked knee vs extended ankle
        if ok(r, "l_hip") and ok(r, "l_knee"):
            hx, hy = float(r["l_hip_x"]), float(r["l_hip_y"])
            kx, ky = float(r["l_knee_x"]), float(r["l_knee_y"])
            ax_, ay_ = c["l_ankle_x"], c["l_ankle_y"]
            l_ankles.append((ax_, ay_))
            thigh_angles.append(seg_angle(hx, hy, kx, ky))
            shin_angles.append(seg_angle(kx, ky, ax_, ay_))
            t = math.atan2(kx - hx, ky - hy)
            s = math.atan2(ax_ - kx, ay_ - ky)
            knee_bends.append(abs(math.degrees(t - s)))

    def stats(xs):
        if not xs:
            return None
        return {"n": len(xs), "median": round(med(xs), 2),
                "min": round(min(xs), 2), "max": round(max(xs), 2)}

    report = {
        "method": "animation layering: two-bone IK + foot planting (procedural additive layer under tracked torso/face)",
        "tool": "complete_legs_295.py (adapted from complete_legs.py, the 887 pilot; _v>=0.5 ok-test, no _ok/_mask columns)",
        "input": args.pose,
        "output": args.out,
        "frames": n,
        "segments": [[0, 91]],
        "torso_dy_median": round(torso_dy, 4),
        "thigh_measured_median": round(thigh, 4),
        "leg_length_measured": round(leg_length, 4),
        "leg_length_ratio_1_77": round(leg_ratio, 4),
        "ankle_l_median": [round(med([a[0] for a in l_ankles]), 4),
                          round(med([a[1] for a in l_ankles]), 4)] if l_ankles else None,
        "ankle_r": [round(v, 4) for v in plants["r_hip"]],
        "completed_frames": n_completed_frames,
        "knees_completed": n_knee,
        "ankles_completed": n_ankle,
        "thigh_angle_deg_from_down": stats(thigh_angles),
        "shin_angle_deg_from_down": stats(shin_angles),
        "knee_bend_deg": stats(knee_bends),
        "note": ("Completed r_knee + both ankles are INFERRED (foot planted / "
                 "thigh-extended, IK from tracked hips), not tracked. Marked "
                 "*_completed=1, _v=0.9. Left knee stays tracked (smoothed). "
                 "Heels/feet NOT completed (v5 retarget never keys foot bones; "
                 "feet sit below the frame and stay at rest, flat). Right leg "
                 "completed straight down (neutral standing pose). Left ankle "
                 "extends the TRACKED thigh direction per frame (the thigh "
                 "angles out ~40 deg, seen on source f45); a fixed plant below "
                 "the hip would have bent the standing knee ~68 deg. Ankles "
                 "sit below the frame (y>1.2)."),
    }
    with open(args.json, "w") as f:
        json.dump(report, f, indent=1)
    print(json.dumps(report, indent=1))

if __name__ == "__main__":
    main()
