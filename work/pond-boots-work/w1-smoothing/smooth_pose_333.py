"""Gap-fill + OneEuro-smooth the 333 pose CSV before retargeting.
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
     tips min_cutoff 1.0 / beta 0.03 (NOT the pipeline's 0.4/0.02 — measured:
     0.4/0.02 lags ~0.04 in y on 333's steady wrist drift and parks the
     smoothed wrist on the elbow, creating a NEW 117 deg angle flip at
     f27 that the raw track does not have; 1.0/0.03 keeps the lag ~0.02).
     OneEuro is adaptive: fast real motion passes through, high-frequency
     jitter is damped. Filter resets at every cut (no smearing across
     shots).
  4. Recompute the derived columns (hip_cx/cy, sh_cx/cy, torso_lean_deg,
     hip_width, shoulder_width, sh_hip_dy) from the smoothed positions
     using the tracker's own formulas, so Root / pelvis / spine stay
     consistent with the smoothed limbs.
  5. FORESHORTENING REPAIR (333-specific, measured — see below): when a
     forearm points at the camera the elbow->wrist 2D distance collapses
     (L: 0.0067 at f20) and the atan2 angle swings up to 131 deg/frame from
     millimetre wrist noise — the wrist POSITIONS are smooth, the ANGLE is
     a singularity, and the retarget keys the angle (v5 bake: forearm.L
     130 deg at f20, a visible arm snap in the delivered render). OneEuro
     does NOT fix it (smoothed L forearm max still 121 deg with the
     pipeline 0.4/0.02 wrist params; and 0.4/0.02 LAGS ~0.04 in y on
     333's steady wrist drift, parking the smoothed wrist ON the elbow
     and creating a NEW 117 deg flip at f27 — so wrists use 2.0/0.03
     here, lag ~0.012). Repair: flag frames where the RAW unwrapped
     forearm angle jumps > 20 deg in one frame (physically impossible
     here — the clip's real max outside the window is 18.1 deg L /
     19.9 deg R, the window is 43-131 deg); linearly interpolate the RAW
     UNWRAPPED angle between bracketing reliable RAW anchor angles and
     rebuild the wrist at the RAW elbow->wrist distance along the
     interpolated angle (smoothed anchors are lag artifacts; the
     smoothed distance collapses under lag). The interpolated sweep is
     ~62 deg/frame (L) / ~26 deg/frame (R) over the 4-frame crossing —
     the honest 2D projection of her hands dropping through the camera
     axis, NOT a 1-frame snap. Flagged windows: L f18-20, R f20-22
     (0-based CSV frames).
  6. LAG REPAIR: after the angle repair, any frame where the SMOOTHED
     forearm angle disagrees with the RAW angle by > 15 deg while the
     raw track is well-conditioned (raw dist >= 0.015) gets its wrist
     rebuilt as smoothed_elbow + raw_dist along the RAW angle, so the
     CSV angle is exactly the reliable raw angle (the OneEuro lag on
     wrist AND elbow — up to 0.013 in y — rotates the angle up to 24
     deg at these short distances). The elbow stays smoothed, so the
     upper arm is not perturbed.
  LIMIT (measured 2026-11-07, retarget-level, NOT fixed by this script):
  the v5 retarget keys the forearm as the BEND = wrap(child - parent),
  never unwrapped (deliberate v2 fix), and seg_angle is atan2(dx, dy).
  The forearm's 2D angle sweeps ~250 deg through the crossing, so the
  wrapped bend flips ~175 deg at bake f20 (forearm.L) even though the
  CSV angles are smooth (max 62 deg/frame in the window). A CSV-level
  fix cannot cure it — any faithful wrist track crosses the wrap in
  SOME atan2 convention. The fix needs a retarget change (unwrap the
  child/parent angles separately before differencing, or a
  foreshortening-aware bend using the z column); that is a new retarget
  version, not part of this polish pass. See 333-FIX-REPORT.md.
  Original CSV is untouched. Output: v333_pose_smooth.csv (+ stats JSON).
"""
import csv
import json
import math
import sys

import numpy as np

sys.path.insert(0, "/home/hatch/workspace/video-mocap")
from tracklib_v2 import OneEuro, POSE_NAMES

SRC = "/home/hatch/workspace/video-mocap/video333/v333_pose.csv"
DST = "/home/hatch/workspace/pond-boots-work/w1-smoothing/v333_pose_smooth.csv"
STATS = "/home/hatch/workspace/pond-boots-work/w1-smoothing/smooth_stats_333.json"

# scene cuts (source frames, from segments.json.labelled); a new segment
# starts at each cut. W1 = [1867, 2103) is exactly one segment.
CUTS = []  # 295 is ONE segment, frames 0-101, no cuts
FPS = 30.0
VIS_GATE = 0.5
WRIST_FINGERS = {"l_wrist", "r_wrist", "l_pinky", "r_pinky",
                 "l_index", "r_index", "l_thumb", "r_thumb"}
# OneEuro params for wrists/fingers: the pipeline default (0.4/0.02) LAGS
# too much for 333 — her wrist drifts steadily in y while the forearm is
# foreshortened, and the lag parks the smoothed wrist ON the elbow
# (smoothed dist 0.0009 at f27, angle flips 117 deg — a NEW singularity
# the raw track does not have; raw dist there is 0.044). Measured: with
# 0.4/0.02 the smoothed wrist lags the raw by ~0.04 in y at f24-27; with
# 1.0/0.03 the lag is ~0.024 and the smoothed angle still swings 51 deg
# at f22->23 (lag artifact, raw delta there is 18 deg). 2.0/0.03 cuts the
# lag to ~0.012, keeping the smoothed wrist ~0.03 from the elbow through
# the crossing so the angle tracks the raw swing (~10-15 deg/frame).
# Body joints keep the pipeline 0.7/0.03.
WRIST_CUTOFF = 2.0
WRIST_BETA = 0.03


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
            fx = OneEuro(freq=FPS, min_cutoff=WRIST_CUTOFF if j in WRIST_FINGERS else 0.7,
                         beta=WRIST_BETA if j in WRIST_FINGERS else 0.03)
            fy = OneEuro(freq=FPS, min_cutoff=WRIST_CUTOFF if j in WRIST_FINGERS else 0.7,
                         beta=WRIST_BETA if j in WRIST_FINGERS else 0.03)
            for i in range(s, e):
                t = frames[i] / FPS
                X[j][i] = fx(float(X[j][i]), t)
                Y[j][i] = fy(float(Y[j][i]), t)

    # mark gap-filled frames as estimated (v = 0.5) so the retarget keys them
    for j in POSE_NAMES:
        V[j][filled[j]] = VIS_GATE

    # 5. FORESHORTENING REPAIR (see docstring): the wrist positions are
    #    smooth but the elbow->wrist 2D angle is a singularity when the
    #    forearm points at the camera. ONE pass, detected on the RAW
    #    unwrapped angle (>20 deg/frame): interpolate the SMOOTHED
    #    unwrapped angle between bracketing reliable frames (numpy.interp,
    #    the same gap-fill tool) and rebuild the wrist along the
    #    interpolated angle at the RAW elbow->wrist distance (the smoothed
    #    distance collapses under the OneEuro lag — 0.0009 at f27 — and
    #    would leave the angle ill-conditioned; the raw distance is the
    #    tracked one). The retarget keys the ANGLE only, so a smooth angle
    #    series is a smooth forearm in the render. NOTE: no iterative
    #    passes — the interpolated sweep itself is ~62 deg/frame (L) over
    #    the 4-frame crossing, which is the honest 2D projection of her
    #    hands dropping (the forearm rotates through the camera axis; the
    #    2D angle is hypersensitive there), NOT a 1-frame snap. Iterating
    #    would chase the interpolation itself and smear reliable data.
    FOREARM = [("l_elbow", "l_wrist"), ("r_elbow", "r_wrist")]
    ANGLE_JUMP = 20.0  # deg/frame; real max outside the windows is 19.9
    LAG_DISAGREE = 15.0  # deg; smoothed-vs-raw angle gap that means lag
    MIN_DIST = 0.015  # below this the raw 2D angle is ill-conditioned
    repair_windows = {}
    lag_repaired = {}

    def _ang_series(ex, ey, wx, wy):
        return np.degrees(np.arctan2(wy - ey, wx - ex))

    for (ej, wj) in FOREARM:
        raw_ex = np.array([fnum(r[ej + "_x"]) for r in rows])
        raw_ey = np.array([fnum(r[ej + "_y"]) for r in rows])
        raw_wx = np.array([fnum(r[wj + "_x"]) for r in rows])
        raw_wy = np.array([fnum(r[wj + "_y"]) for r in rows])
        raw_ang = _ang_series(raw_ex, raw_ey, raw_wx, raw_wy)
        raw_un = np.unwrap(np.radians(raw_ang))
        raw_dist = np.hypot(raw_wx - raw_ex, raw_wy - raw_ey)
        repaired_frames = set()
        d = np.abs(np.degrees(np.diff(raw_un)))
        bad = np.where(d > ANGLE_JUMP)[0]
        if len(bad) > 0:
            runs = []
            start = bad[0]
            prev = bad[0]
            for k in bad[1:]:
                if k == prev + 1:
                    prev = k
                else:
                    runs.append((start, prev))
                    start = k
                    prev = k
            runs.append((start, prev))
            done = []
            for (k0, k1) in runs:
                lo_i, hi_i = k0, k1 + 2
                if lo_i < 0 or hi_i >= n:
                    continue  # no bracketing frames; leave as-is
                # interpolate the RAW unwrapped angle between RAW anchors
                # (the smoothed anchors are lag artifacts)
                idx = np.arange(lo_i, hi_i + 1)
                interp = np.interp(idx, [lo_i, hi_i],
                                   [raw_un[lo_i], raw_un[hi_i]])
                for i in range(lo_i + 1, hi_i):
                    X[wj][i] = X[ej][i] + raw_dist[i] * math.cos(interp[i - lo_i])
                    Y[wj][i] = Y[ej][i] + raw_dist[i] * math.sin(interp[i - lo_i])
                    repaired_frames.add(i)
                done.append([int(lo_i + 1), int(hi_i - 1)])
            if done:
                repair_windows[f"{ej}->{wj}"] = done

        # lag repair: the OneEuro lag makes the SMOOTHED forearm angle
        # disagree with the RAW angle by >20 deg on frames where the raw
        # track is well-conditioned (raw dist >= 0.02, raw angle smooth)
        # — the smoothed wrist/elbow lag parks the angle on the wrong side
        # of the elbow (e.g. f21: smoothed +26.9 deg vs raw +50.5 deg,
        # a 24 deg error from 0.013 of elbow lag at dist 0.021). For those
        # frames rebuild the wrist as smoothed_elbow + raw_dist along the
        # RAW angle, so the CSV angle is exactly the reliable raw angle
        # (the elbow stays smoothed — no upper-arm perturbation).
        sm_ang = _ang_series(X[ej], Y[ej], X[wj], Y[wj])
        lag = [i for i in range(n)
               if i not in repaired_frames
               and abs((sm_ang[i] - raw_ang[i] + 180) % 360 - 180) > LAG_DISAGREE
               and raw_dist[i] >= MIN_DIST]
        for i in lag:
            th = math.radians(raw_ang[i])
            X[wj][i] = X[ej][i] + raw_dist[i] * math.cos(th)
            Y[wj][i] = Y[ej][i] + raw_dist[i] * math.sin(th)
        if lag:
            lag_repaired[f"{ej}->{wj}"] = [int(i) for i in lag]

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
    lo, hi = 0, n
    stats = {"fill_counts": {j: int(fill_counts[j]) for j in POSE_NAMES
                             if fill_counts[j] > 0},
             "foreshortening_repair_windows_0based": repair_windows,
             "lag_repaired_frames_0based": lag_repaired,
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
