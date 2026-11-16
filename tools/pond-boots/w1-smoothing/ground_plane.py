#!/usr/bin/env python3
"""ground_plane.py v2 — L0 (ground plane) + L1 (contact detection).

Reads a pose CSV (MediaPipe tracking, image-normalised coords, y=0 top)
and writes ground.json: per-segment floor + raised-surface levels and
per-foot contact states. Pure Python, no Blender — runs NOW; output feeds
retarget_top15_v10.py (lock + IK inside Blender when the lock frees).

Method (sourced — see FOOT-GROUND-SYSTEM.md §2.10):
  Floor level  = 95th percentile of heel y over the segment (the lowest
                 the heel ever gets = the floor). Sports2D/Pose2Sim do
                 the same from low-velocity foot frames; for static
                 squat/standing clips the lowest heel is the robust
                 estimator.
  Raised surface = median level of the joints that rest on it
                 (e.g. shoulders on the step top in W1).
  Contact thresholds are CALIBRATED to the tracker's noise floor, per
                 clip, because the raw 7 px/s Sports2D threshold fails on
                 noisy MediaPipe 2D tracks (measured: raw heel jitter
                 ~100-300 px/s even when the foot is planted, far above
                 7 px/s). Calibration, all measured per segment:
                   - per-foot floor = p95 of THAT foot's heel y
                     (pooled feet sit at different image heights —
                     perspective — so a pooled floor reads as float).
                   - H_thresh = max(0.02, 3 x MAD(heel y)) in normalised
                     units (0.02 = 2% of frame height).
                   - speed is computed on median-3-smoothed heel
                     positions; noise floor = median smoothed speed;
                     V_ENTER = max(7 px/s, 3 x noise floor).
                   - contact = height < H_thresh AND speed < V_ENTER;
                     exit when height > 2 x H_thresh or speed > 2 x V_ENTER.
                   - runs shorter than 3 frames (0.1 s) are dropped.
                 The 7 px/s figure stays the floor of V_ENTER (Sports2D
                 published default); the multipliers are TUNING, labelled.
  Ankle fallback: if a heel is ok in <50% of frames (e.g. 333 — feet
                 below frame, heel v ~0.25), the floor is estimated from
                 the ankle p95 plus the ankle->heel offset measured in a
                 clip where both are visible (471), and flagged as such.

Usage:
  python3 ground_plane.py --pose v471_pose.csv --out ground-471.json \
      --segments 1868-2103,2344-2589 --fps 30 --size 1080x1920 \
      --surfaces "0:shoulder:step_top"
  python3 ground_plane.py --pose v333_pose.csv --out ground-333.json --fps 30
"""
import argparse, csv, json, math, statistics

V_FLOOR_PXS = 7.0     # Sports2D published default (floor of V_ENTER)
H_MIN = 0.02          # tuned: 2% of frame height, floor of H_thresh
MIN_DUR = 3           # tuned: discard contact runs shorter than 3 frames (0.1 s)


def med(xs):
    return statistics.median(xs) if xs else None


def pct(xs, q):
    if not xs:
        return None
    s = sorted(xs)
    return s[min(len(s) - 1, max(0, int(q * len(s))))]


def mad(xs, m=None):
    if not xs:
        return None
    m = m if m is not None else med(xs)
    return med([abs(x - m) for x in xs])


def median3(xs):
    out = []
    for i in range(len(xs)):
        lo = xs[i - 1] if i > 0 else xs[i]
        hi = xs[i + 1] if i < len(xs) - 1 else xs[i]
        out.append(med([lo, xs[i], hi]))
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--pose", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--segments", default="",
                   help="e.g. 1868-2103,2344-2589; default = whole clip")
    p.add_argument("--fps", type=float, default=30.0)
    p.add_argument("--size", default="1080x1920",
                   help="WxH of the source video (for px/s)")
    p.add_argument("--surfaces", default="",
                   help="e.g. 0:shoulder:step_top — segment index, joint, name")
    p.add_argument("--ankle-heel-offset", type=float, default=None,
                   help="normalised ankle->heel y offset for ankle fallback")
    a = p.parse_args()
    W, H = (float(v) for v in a.size.split("x"))
    rows = list(csv.DictReader(open(a.pose)))
    by_frame = {int(r["frame"]): r for r in rows}
    fmin, fmax = min(by_frame), max(by_frame)
    segs = []
    if a.segments:
        for part in a.segments.split(","):
            s, e = part.split("-")
            segs.append((int(s), int(e)))
    else:
        segs = [(fmin, fmax)]
    surf_spec = {}   # seg index -> list of (joint, name)
    for part in a.surfaces.split(","):
        if not part.strip():
            continue
        idx, joint, name = part.split(":")
        surf_spec.setdefault(int(idx), []).append((joint, name))

    def fnum(r, col):
        try:
            return float(r[col])
        except (KeyError, ValueError, TypeError):
            return None

    def ok(r, joint):
        v = fnum(r, f"{joint}_v")
        return v is None or v >= 0.5

    def series(seg, side, joint):
        """(frames, xs, ys, vis) for a joint over a segment, ok frames only."""
        s, e = seg
        fr, xs, ys, vs = [], [], [], []
        for fn in range(s, e + 1):
            r = by_frame.get(fn)
            if r is None:
                continue
            x, y = fnum(r, f"{side}_{joint}_x"), fnum(r, f"{side}_{joint}_y")
            v = fnum(r, f"{side}_{joint}_v")
            if x is None or y is None:
                continue
            fr.append(fn)
            xs.append(x)
            ys.append(y)
            vs.append(v)
        return fr, xs, ys, vs

    out = {"source": a.pose, "fps": a.fps, "size": [W, H],
           "v_floor_px_s": V_FLOOR_PXS, "h_min_norm": H_MIN,
           "min_contact_frames": MIN_DUR,
           "note": ("V_ENTER = max(7 px/s Sports2D default, 3 x measured "
                    "smoothed-speed noise floor). H_thresh = max(0.02, "
                    "3 x MAD(heel y)). Multipliers and MIN_DUR are TUNING, "
                    "not published numbers (see FOOT-GROUND-SYSTEM.md)."),
           "segments": []}
    for si, seg in enumerate(segs):
        s, e = seg
        segd = {"frames": [s, e], "surfaces": {}, "feet": {}}
        # raised surfaces for this segment only
        for joint, name in surf_spec.get(si, []):
            ys = []
            for side in ("l", "r"):
                _, _, jys, _ = series(seg, side, joint)
                ys += jys
            if ys:
                segd["surfaces"][name] = {"joint": joint,
                                          "level_y_median": round(med(ys), 4)}
        for side in ("l", "r"):
            fr, hx, hy, hv = series(seg, side, "heel")
            n_ok = sum(1 for v in hv if v is not None and v >= 0.5)
            n_tot = e - s + 1
            fd = {"frames_in_segment": n_tot,
                  "heel_ok_frames": n_ok,
                  "heel_ok_fraction": round(n_ok / n_tot, 3) if n_tot else None}
            if n_ok < 0.5 * n_tot:
                # ankle fallback — heels mostly out of frame / low visibility
                _, _, ay, av = series(seg, side, "ankle")
                aok = sum(1 for v in av if v is not None and v >= 0.5)
                fd["floor_method"] = "ankle_fallback"
                fd["ankle_ok_fraction"] = round(aok / n_tot, 3) if n_tot else None
                off = a.ankle_heel_offset if a.ankle_heel_offset is not None else 0.0
                fd["ankle_heel_offset_norm"] = round(off, 4)
                fd["floor_y_est"] = (round(pct(ay, 0.95) + off, 4)
                                     if ay and off is not None else None)
                fd["note"] = ("heels below frame / low visibility; floor "
                              "estimated from ankle p95 + offset. No contact "
                              "states measured — feet held at rest in the "
                              "render (correct for a waist-up clip).")
                segd["feet"][side] = fd
                continue
            floor_y = pct(hy, 0.95)
            h_noise = mad(hy) or 0.0
            h_thresh = max(H_MIN, 3 * h_noise)
            # median-3 smoothed speed
            sx, sy = median3(hx), median3(hy)
            speeds = []
            for i in range(1, len(fr)):
                if fr[i] - fr[i - 1] > 1:
                    speeds.append(None)
                    continue
                dx = (sx[i] - sx[i - 1]) * W
                dy = (sy[i] - sy[i - 1]) * H
                speeds.append(math.hypot(dx, dy) * a.fps)
            sm = [v for v in speeds if v is not None]
            noise_floor = med(sm) if sm else 0.0
            v_enter = max(V_FLOOR_PXS, 3 * noise_floor)
            # contact states (height + smoothed speed, hysteresis)
            states, heights = [], []
            contact = False
            for i, fn in enumerate(fr):
                h = floor_y - hy[i]
                sp = speeds[i - 1] if i > 0 and speeds[i - 1] is not None else 0.0
                heights.append(h)
                if not contact and h < h_thresh and sp < v_enter:
                    contact = True
                elif contact and (h > 2 * h_thresh or sp > 2 * v_enter):
                    contact = False
                states.append(1 if contact else 0)
            # drop runs shorter than MIN_DUR
            i = 0
            while i < len(states):
                if states[i] == 1:
                    j = i
                    while j < len(states) and states[j] == 1:
                        j += 1
                    if j - i < MIN_DUR:
                        for k in range(i, j):
                            states[k] = 0
                    i = j
                else:
                    i += 1
            n_contact = sum(states)
            fd.update({
                "floor_method": "heel_p95_per_foot",
                "floor_y_p95": round(floor_y, 4),
                "height_thresh_norm": round(h_thresh, 4),
                "heel_y_mad_norm": round(h_noise, 4),
                "v_enter_px_s": round(v_enter, 1),
                "smoothed_speed_noise_floor_px_s": round(noise_floor, 1),
                "contact_fraction": round(n_contact / len(fr), 3) if fr else None,
                "contact_frames": n_contact,
                "height_above_floor_norm": {
                    "median": round(med(heights), 4) if heights else None,
                    "max": round(max(heights), 4) if heights else None},
                "states": states,
                "state_frames": fr})
            segd["feet"][side] = fd
        out["segments"].append(segd)
    with open(a.out, "w") as f:
        json.dump(out, f, indent=1)
    short = json.loads(json.dumps(out))
    for seg in short["segments"]:
        for side in ("l", "r"):
            seg["feet"][side].pop("states", None)
            seg["feet"][side].pop("state_frames", None)
    print(json.dumps(short, indent=1))
    print("wrote", a.out)


if __name__ == "__main__":
    main()
