"""Gap-fill + OneEuro-smooth the 295 pose CSV before retargeting.
Adapted from smooth_pose_471.py (same method, 295 paths, one segment 0-91).

WHY (measured diagnosis, see 471-W1-SMOOTHING.md):
  The delivered W1 v3 render glitches because the bake keys raw, unsmoothed
  MediaPipe tracking through a visibility gate that HOLDS a stale pose for
  50-90 frames, then SNAPS 76-160 deg in one frame when tracking briefly
  recovers (forearm.L: -84.38 deg held f1868-1930 -> -8.57 at f1941;
  -166.16 held f1985-2040 -> -5.98 at f2041). The source left-arm angles
  themselves jump up to 124.5 deg/frame (tracking noise at vis ~0.07), and
  the legs jitter 12-22 deg/frame. The retarget's median-3 spike filter
  only fixed ~2% of frames -- far too weak.

WHAT THIS DOES (standard tools only, no hand-built smoother):
  1. Gap-fill: limb joint x,y across low-visibility frames (v < 0.5) by
     LINEAR interpolation (numpy.interp) between bracketing good frames,
     WITHIN each scene segment only (cuts reset; never fill across a cut).
     W1 (source f1867-2102) is exactly one segment, so no cut inside it.
  2. Mark gap-filled frames v = 0.5 (estimated, not tracked) so the
     retarget's visibility gate + precompute include them and key the
     interpolated trajectory instead of holding a stale pose then snapping.
     Fill counts per joint are recorded in the stats JSON.
  3. OneEuro-smooth x,y per joint per segment, using the project's own
     tracklib_v2.OneEuro (the v3 mocap pipeline's smoother) with the
     pipeline's params: body min_cutoff 0.7 / beta 0.03; wrists + finger
     tips min_cutoff 0.4 / beta 0.02 (harder). OneEuro is adaptive: fast
     real thrust motion passes through, high-frequency jitter is damped.
     Filter resets at every cut (no smearing across shots).
  4. Recompute the derived columns (hip_cx/cy, sh_cx/cy, torso_lean_deg,
     hip_width, shoulder_width, sh_hip_dy) from the smoothed positions
     using the tracker's own formulas, so Root / pelvis / spine stay
     consistent with the smoothed limbs.
  Original CSV is untouched. Output: v295_pose_smooth.csv (+ stats JSON).
"""
import csv
import json
import math
import sys

import numpy as np

sys.path.insert(0, "/home/hatch/workspace/video-mocap")
from tracklib_v2 import OneEuro, POSE_NAMES

SRC = "/home/hatch/workspace/video-mocap/video295/v295_pose.csv"
DST = "/home/hatch/workspace/pond-boots-work/w1-smoothing/v295_pose_smooth.csv"
STATS = "/home/hatch/workspace/pond-boots-work/w1-smoothing/smooth_stats_295.json"

# scene cuts (source frames, from segments.json.labelled); a new segment
# starts at each cut. W1 = [1867, 2103) is exactly one segment.
CUTS = []  # 295 is ONE segment, frames 0-91, no cuts
FPS = 30.0
VIS_GATE = 0.5
WRIST_FINGERS = {"l_wrist", "r_wrist", "l_pinky", "r_pinky",
                 "l_index", "r_index", "l_thumb", "r_thumb"}


def segments(nframes):
    bounds = [0] + [c for c in CUTS if 0 < c < nframes] + [nframes]
    return [(bounds[i], bounds[i + 1]) for i in range(len(bounds) - 1)]


def main():
    with open(SRC, newline="") as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames
        rows = list(reader)
    n = len(rows)
    frames = np.array([int(float(r["frame"])) for r in rows])
    assert (frames == np.arange(n)).all(), "frames are not 0..N-1"

    def fnum(s):
        try:
            return float(s)
        except (TypeError, ValueError):
            return float("nan")

    # per-joint x/y/v arrays
    X, Y, V = {}, {}, {}
    for j in POSE_NAMES:
        X[j] = np.array([fnum(r[j + "_x"]) for r in rows])
        Y[j] = np.array([fnum(r[j + "_y"]) for r in rows])
        V[j] = np.array([fnum(r[j + "_v"]) for r in rows])
    detected = np.array([1 if r.get("detected") == "1" else 0 for r in rows])

    segs = segments(n)
    fill_counts = {j: 0 for j in POSE_NAMES}
    filled = {j: np.zeros(n, dtype=bool) for j in POSE_NAMES}

    for j in POSE_NAMES:
        for (s, e) in segs:
            good = ((V[j][s:e] >= VIS_GATE) & (detected[s:e] == 1)
                    & ~np.isnan(X[j][s:e]) & ~np.isnan(Y[j][s:e]))
            idx = np.arange(s, e)
            if good.sum() >= 2:
                # linear interpolation across bad frames (clamps at edges)
                X[j][s:e] = np.interp(idx, idx[good], X[j][s:e][good])
                Y[j][s:e] = np.interp(idx, idx[good], Y[j][s:e][good])
                bad = ~good
                filled[j][s:e] |= bad
                fill_counts[j] += int(bad.sum())
            elif good.sum() == 1:
                # single good frame: hold it across the segment
                X[j][s:e] = X[j][s:e][good][0]
                Y[j][s:e] = Y[j][s:e][good][0]
                bad = ~good
                filled[j][s:e] |= bad
                fill_counts[j] += int(bad.sum())
            # 0 good frames: leave raw (nothing to interpolate from)

        # OneEuro smooth the (gap-filled) series, resetting per segment
        for (s, e) in segs:
            fx = OneEuro(freq=FPS, min_cutoff=0.4 if j in WRIST_FINGERS else 0.7,
                         beta=0.02 if j in WRIST_FINGERS else 0.03)
            fy = OneEuro(freq=FPS, min_cutoff=0.4 if j in WRIST_FINGERS else 0.7,
                         beta=0.02 if j in WRIST_FINGERS else 0.03)
            for i in range(s, e):
                t = frames[i] / FPS
                X[j][i] = fx(float(X[j][i]), t)
                Y[j][i] = fy(float(Y[j][i]), t)

    # mark gap-filled frames as estimated (v = 0.5) so the retarget keys them
    for j in POSE_NAMES:
        V[j][filled[j]] = VIS_GATE

    # write back + recompute derived columns from smoothed positions
    def w(a, b):
        return round(abs(a - b), 4)

    out_rows = []
    for i, r in enumerate(rows):
        nr = dict(r)
        for j in POSE_NAMES:
            nr[j + "_x"] = f"{X[j][i]:.4f}"
            nr[j + "_y"] = f"{Y[j][i]:.4f}"
            nr[j + "_v"] = f"{V[j][i]:.4f}"
        hx = (X["l_hip"][i] + X["r_hip"][i]) / 2.0
        hy = (Y["l_hip"][i] + Y["r_hip"][i]) / 2.0
        sx = (X["l_shoulder"][i] + X["r_shoulder"][i]) / 2.0
        sy = (Y["l_shoulder"][i] + Y["r_shoulder"][i]) / 2.0
        nr["hip_cx"] = f"{hx:.4f}"
        nr["hip_cy"] = f"{hy:.4f}"
        nr["sh_cx"] = f"{sx:.4f}"
        nr["sh_cy"] = f"{sy:.4f}"
        nr["torso_lean_deg"] = f"{math.degrees(math.atan2(sx - hx, sy - hy)):.1f}"
        nr["hip_width"] = f"{w(X['l_hip'][i], X['r_hip'][i]):.4f}"
        nr["shoulder_width"] = f"{w(X['l_shoulder'][i], X['r_shoulder'][i]):.4f}"
        nr["sh_hip_dy"] = f"{sy - hy:.4f}"
        out_rows.append(nr)

    with open(DST, "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=fieldnames)
        wr.writeheader()
        wr.writerows(out_rows)

    # stats: fill counts + W1-window limb-angle jitter before/after
    def seg_angle(x1, y1, x2, y2):
        return math.degrees(math.atan2(x2 - x1, y2 - y1))

    def angle_series(Xd, Yd, a, b, lo, hi):
        return np.array([seg_angle(Xd[a][i], Yd[a][i], Xd[b][i], Yd[b][i])
                         for i in range(lo, hi)])

    # reload raw for comparison
    RX, RY = {}, {}
    for j in POSE_NAMES:
        RX[j] = np.array([fnum(r[j + "_x"]) for r in rows])
        RY[j] = np.array([fnum(r[j + "_y"]) for r in rows])
    lo, hi = 0, 92
    stats = {"fill_counts": {j: int(fill_counts[j]) for j in POSE_NAMES
                             if fill_counts[j] > 0},
             "window": {"src_frames": [lo, hi - 1]},
             "angle_jitter_deg_per_frame": {}}
    pairs = [("L upperArm", "l_shoulder", "l_elbow"),
             ("L forearm", "l_elbow", "l_wrist"),
             ("R upperArm", "r_shoulder", "r_elbow"),
             ("R forearm", "r_elbow", "r_wrist"),
             ("L thigh", "l_hip", "l_knee"),
             ("R thigh", "r_hip", "r_knee"),
             ("L shin", "l_knee", "l_ankle"),
             ("R shin", "r_knee", "r_ankle")]
    for name, a, b in pairs:
        raw = angle_series(RX, RY, a, b, lo, hi)
        sm = angle_series(X, Y, a, b, lo, hi)
        for tag, s in (("raw", raw), ("smooth", sm)):
            d = np.abs((np.diff(s) + 180) % 360 - 180)
            stats["angle_jitter_deg_per_frame"][f"{name} {tag}"] = {
                "median": round(float(np.median(d)), 2),
                "p95": round(float(np.percentile(d, 95)), 2),
                "max": round(float(np.max(d)), 2)}
    json.dump(stats, open(STATS, "w"), indent=1)
    print("wrote", DST)
    print("fill counts (frames gap-filled per joint):",
          {k: v for k, v in stats["fill_counts"].items()})
    for k, v in stats["angle_jitter_deg_per_frame"].items():
        print(f"  {k}: median={v['median']} p95={v['p95']} max={v['max']}")


if __name__ == "__main__":
    main()
