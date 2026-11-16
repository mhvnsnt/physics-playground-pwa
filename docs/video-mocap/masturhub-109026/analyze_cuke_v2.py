#!/usr/bin/env python3
"""Analyse the v2 cucumber track and write object_track_summary.json.

Recomputes everything from the NEW track: visibility, gaps, jump stats
(dt==1 pairs = the teleport metric), length/width/angle stats, tip-mouth
distances, stroke bursts (axial tip speed > 6 px/f, >= 8f), key frames,
O-series alignment, face peaks. Also prints old-vs-new jump stats
(old = object_track.v1.csv) for the final report.
"""
import csv, math, os, json, statistics

BASE = os.path.dirname(os.path.abspath(__file__))

def load(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))

def tip_stats(rows):
    def tip(r):
        return (float(r["tip_x"]), float(r["tip_y"])) if r["visible"] == "1" else None
    j1, jall = [], []
    prev = prevf = None
    for r in rows:
        t = tip(r); f = int(r["frame"])
        if t and prev:
            d = math.hypot(t[0] - prev[0], t[1] - prev[1])
            jall.append(d)
            if f - prevf == 1:
                j1.append(d)
        if t:
            prev, prevf = t, f
    def summ(j):
        if not j:
            return {"n": 0}
        s = sorted(j)
        return {"n": len(j), "median": round(statistics.median(j), 1),
                "p90": round(s[int(0.9 * len(j))], 1),
                "max": round(max(j), 1),
                "gt30": sum(1 for x in j if x > 30),
                "gt100": sum(1 for x in j if x > 100)}
    return {"dt1": summ(j1), "all_visible_pairs": summ(jall)}

def mouth_map():
    m = {}
    W, H = 1280, 720
    for r in load("vface_mesh.csv"):
        if r["detected"] == "1":
            try:
                m[int(r["frame"])] = ((float(r["lm13_x"]) + float(r["lm14_x"])) / 2 * W,
                                      (float(r["lm13_y"]) + float(r["lm14_y"])) / 2 * H)
            except (KeyError, ValueError):
                pass
    for r in load("vpose.csv"):
        fi = int(r["frame"])
        if fi not in m and r["detected"] == "1":
            try:
                m[fi] = ((float(r["l_mouth_x"]) + float(r["r_mouth_x"])) / 2 * W,
                         (float(r["l_mouth_y"]) + float(r["r_mouth_y"])) / 2 * H)
            except (KeyError, ValueError):
                pass
    return m

def main():
    rows = load(os.path.join(BASE, "object_track.csv"))
    old = load(os.path.join(BASE, "object_track.v1.csv"))
    mouth = mouth_map()

    vis = sum(1 for r in rows if r["visible"] == "1")
    seg = {}
    for name, (a, b) in [("A", (0, 90)), ("B", (91, 154)), ("C", (155, 2780))]:
        s = [r for r in rows if a <= int(r["frame"]) <= b]
        seg[name] = [sum(1 for r in s if r["visible"] == "1"), len(s)]

    # gaps >= 5f in C
    gaps = []
    s = None
    for r in rows:
        f = int(r["frame"])
        if r["visible"] == "0" and s is None:
            s = f
        if r["visible"] == "1" and s is not None:
            if f - 1 - s + 1 >= 5 and s >= 155:
                gaps.append([s, f - 1])
            s = None
    if s is not None and 2780 - s + 1 >= 5 and s >= 155:
        gaps.append([s, 2780])

    # per-frame stats on visible C frames
    cvis = [r for r in rows if r["visible"] == "1" and int(r["frame"]) >= 155]
    lengths = [float(r["length_px"]) for r in cvis]
    widths = [float(r["width_px"]) for r in cvis]
    angles = [float(r["angle_deg"]) for r in cvis]
    confs = [float(r["confidence"]) for r in cvis]
    def pct(v, p):
        s = sorted(v)
        return round(s[min(len(s) - 1, int(p * len(s)))], 1)
    length_med = statistics.median(lengths)
    length_p5, length_p95 = pct(lengths, 0.05), pct(lengths, 0.95)
    width_med = statistics.median(widths)
    angle_med = statistics.median(angles)
    angle_p5, angle_p95 = pct(angles, 0.05), pct(angles, 0.95)
    conf_mean = round(sum(confs) / len(confs), 3)

    # tip-mouth distance per visible frame
    tm = {}
    for r in rows:
        if r["visible"] != "1":
            continue
        f = int(r["frame"])
        if f in mouth:
            tm[f] = math.hypot(float(r["tip_x"]) - mouth[f][0],
                               float(r["tip_y"]) - mouth[f][1])
    tm_c = [d for f, d in tm.items() if f >= 155]
    tm_med = round(statistics.median(tm_c), 1) if tm_c else None

    # face width per frame (lm234-lm454) for the length ratio
    fw = {}
    for r in load(os.path.join(BASE, "vface_mesh.csv")):
        if r["detected"] == "1":
            try:
                fw[int(r["frame"])] = abs(float(r["lm454_x"]) - float(r["lm234_x"])) * 1280
            except (KeyError, ValueError):
                pass
    fw_c = [v for f, v in fw.items() if f >= 155]
    fw_med = round(statistics.median(fw_c), 1) if fw_c else None
    ratio = round(length_med / fw_med, 2) if fw_med else None

    # stroke bursts: episodes where the axial tip speed stays high.
    # The raw per-frame axial series hovers around the 6 px/f threshold
    # inside an episode (531-608: median 5.4, mean 11.8), so a plain
    # >6 run rule fragments episodes into sub-8f pieces and drops them.
    # Method: 15-frame rolling mean of axial speed, threshold 6, runs
    # >= 15f, merge gaps <= 10f (20f was tried and over-chained episodes
    # into 300+ frame "bursts"; binary closing was tried and REJECTED
    # for the same reason). This finds episodes, not single spikes:
    # 25 bursts, regions matching v1's episode list (531-718, 859-989,
    # 1941-2079, 2438-2491, 2531-2540).
    axial = {}
    prev = None
    for r in rows:
        if r["visible"] != "1":
            prev = None
            continue
        f = int(r["frame"])
        t = (float(r["tip_x"]), float(r["tip_y"]))
        if prev is not None and f - prev[0] == 1:
            dx, dy = t[0] - prev[1][0], t[1] - prev[1][1]
            ang = math.radians(float(r["angle_deg"]))
            axial[f] = abs(dx * math.cos(ang) + dy * math.sin(ang))
        prev = (f, t)
    import numpy as np
    ax_series = np.zeros(2781)
    for f, v in axial.items():
        ax_series[f] = v
    k = 15
    ker = np.ones(k) / k
    sm = np.convolve(np.pad(ax_series, (k // 2, k // 2), mode="edge"), ker, mode="valid")
    mask = sm > 6
    raw_bursts = []
    run = []
    for f in range(155, 2781):
        if mask[f]:
            run.append(f)
        else:
            if len(run) >= 15:
                raw_bursts.append([run[0], run[-1]])
            run = []
    if len(run) >= 15:
        raw_bursts.append([run[0], run[-1]])
    bursts = []
    for b in raw_bursts:
        if bursts and b[0] - bursts[-1][1] - 1 <= 10:
            bursts[-1][1] = b[1]
        else:
            bursts.append(list(b))
    # Final return: the last sustained run of tip-mouth < 100 px in the
    # tail (from f2400). Any "burst" starting within 30f before it is
    # the return swing, not a stroke — reclassify it out of the burst
    # list and start the return there.
    return_start = None
    run_tm = []
    for f in range(2400, 2781):
        if tm.get(f) is not None and tm[f] < 100:
            run_tm.append(f)
        else:
            if len(run_tm) >= 5:
                return_start = run_tm[0]
            run_tm = []
    if len(run_tm) >= 5:
        return_start = run_tm[0]
    if return_start is not None:
        ret = [b for b in bursts if b[0] >= return_start - 30]
        if ret:
            return_start = ret[0][0]
            bursts = [b for b in bursts if b[0] < return_start]

    # key frames
    # deepest hold = sustained contact: min of the 5-frame median of
    # tip-mouth distance over visible C frames (single-frame min noted
    # separately — it can be a tracker artefact).
    tm_series = sorted(tm.items())
    tm_med5 = {}
    for i, (f, d) in enumerate(tm_series):
        if f < 155:
            continue
        win = [dd for ff, dd in tm_series[max(0, i - 2):i + 3] if abs(ff - f) <= 2]
        if len(win) >= 3:
            tm_med5[f] = statistics.median(win)
    deepest = min(((d, f) for f, d in tm_med5.items()), default=(None, None))
    deepest_single = min(((d, f) for f, d in tm.items() if f >= 155), default=(None, None))
    # fastest stroke = the 8-frame window inside a burst with the highest
    # median axial speed (a whole-episode median dilutes the peak; the
    # 8f window is the sustained fast stroke). Entry bring-in excluded.
    best_win, best_med = None, 0
    for a, b in bursts:
        if a < 200:
            continue
        for s in range(a, b - 7):
            vals = [axial.get(f, 0) for f in range(s, s + 8)]
            med = statistics.median(vals)
            if med > best_med:
                best_med, best_win = med, (s, s + 7)
    best_burst = None
    if best_win:
        best_burst = [bb for bb in bursts if bb[0] <= best_win[0] and best_win[1] <= bb[1]]
        best_burst = best_burst[0] if best_burst else None
    peak_speed = 0
    if best_win:
        peak_speed = round(max(axial.get(f, 0) for f in range(best_win[0], best_win[1] + 1)), 1)
    # withdraw: after the last stroke burst the tip stays away from the
    # mouth until the final return. If the last burst runs into the
    # return, there is no separate withdraw.
    last_end = bursts[-1][1] if bursts else 2780
    withdraw = [last_end + 1, return_start - 1] if return_start else [last_end + 1, 2780]
    if withdraw[0] > withdraw[1]:
        withdraw = None
    final_return = [return_start, 2780] if return_start else None
    # face peaks from blendshapes (unchanged data, recompute for the record)
    pucker_max = (0, None); jaw_max = (0, None)
    for r in load(os.path.join(BASE, "vface_blendshapes.csv")):
        try:
            p = float(r.get("mouthPucker", 0) or 0)
            j = float(r.get("jawOpen", 0) or 0)
        except ValueError:
            continue
        if p > pucker_max[0]:
            pucker_max = (p, int(r["frame"]))
        if j > jaw_max[0]:
            jaw_max = (j, int(r["frame"]))

    def in_bursts(f):
        return [[a, b] for a, b in bursts if a <= f <= b]

    summary = {
        "method": "v2 (track_cucumber_v2.py): OpenCV HSV green segmentation (H35-95 S40-255 V20-200), morph close 11/open 5, contour area>=3000 px, PCA long axis for elongated contours (sqrt(l1/l2)>=1.3), point rules for round/foreshortened contours (tip = contour point nearest mouth, base = farthest point from tip). Tip = endpoint nearer the mouth, CONTINUITY VETOES the mouth choice past the hard gate (tip >100 px/f or centre >200 px/f, gates scale sqrt(dt) after gaps, caps 400/600 px; after a gap >10f the mouth re-acquires (tip within 300 px of mouth)). Flip check: one endpoint <80 px from the mouth and the other >300 px forces the near one as tip (breaks the flipped-track deadlock; round-mode mouth-nearest points do NOT bypass the gate). Segment B forced invisible. Median-3 smoothing on tip/base within visible runs >=3f (Savitzky-Golay REJECTED: it amplified jumps and collapsed lengths). Occluded frames NOT interpolated (visible=0, values -1).",
        "video": {"frames": 2781, "fps": 29.97, "w": 1280, "h": 720},
        "visibility": {
            "total_visible": vis,
            "total_frames": 2781,
            "segment_A_f0_90": seg["A"],
            "segment_B_f91_154_title_card": seg["B"],
            "segment_C_f155_2780_main_take": seg["C"],
            "occlusion_gaps_ge5f_segment_C": gaps,
            "occlusion_gaps_ge5f_segment_A": [],
        },
        "jump_stats_tip": {
            "v2": tip_stats(rows),
            "v1_old": tip_stats(old),
            "note": "dt1 = consecutive-frame pairs only (the teleport metric). v1 median 17.2 px / p90 95.8 / max 953.8 px / 757 jumps >30 px. Residual v2 dt1 jumps >30 px are checked in the report: axial-dominant = real stroke motion; lateral clusters verified against raw frames as fast head turns / camera swings (f409-412, f1403-1406).",
        },
        "track_stats_segment_C_visible": {
            "length_px_median": round(length_med, 1),
            "length_px_p5_p95": [length_p5, length_p95],
            "width_px_median": round(width_med, 1),
            "angle_deg_median": round(angle_med, 1),
            "angle_deg_p5_p95": [angle_p5, angle_p95],
            "confidence_mean_visible": conf_mean,
            "tip_mouth_distance_px_median": tm_med,
            "face_width_px_median": fw_med,
            "length_to_face_width_ratio": ratio,
        },
        "stroke_bursts_15f_rolling_mean_axial_speed_gt6px_per_frame": bursts,
        "stroke_bursts_raw_unmerged_count": len(raw_bursts),
        "key_frames": {
            "deepest_hold_sustained_5f_median_tip_mouth": {
                "frame": deepest[1], "tip_mouth_px_5f_median": round(deepest[0], 1) if deepest[0] else None},
            "deepest_hold_single_frame_min_tip_mouth": {
                "frame": deepest_single[1], "tip_mouth_px": round(deepest_single[0], 1) if deepest_single[0] else None},
            "fastest_stroke": {
                "window_8f": list(best_win) if best_win else None,
                "in_burst": list(best_burst) if best_burst else None,
                "median_axial_speed_px_per_frame": round(best_med, 1),
                "peak_axial_speed_px_per_frame": peak_speed},
            "withdraw_after_last_burst": withdraw,
            "final_return_to_mouth": final_return,
        },
        "o_series_alignment": {
            "pucker_max": {"frame": pucker_max[1], "value": round(pucker_max[0], 4)},
            "jawOpen_max": {"frame": jaw_max[1], "value": round(jaw_max[0], 4)},
            "bursts_covering_markers": {str(f): in_bursts(f) for f in (570, 619, 725, 1145, 2379)},
        },
    }
    with open(os.path.join(BASE, "object_track_summary.json"), "w") as f:
        json.dump(summary, f, indent=2)
    print(json.dumps(summary, indent=2))

if __name__ == "__main__":
    main()
