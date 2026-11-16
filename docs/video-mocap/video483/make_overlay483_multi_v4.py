#!/usr/bin/env python3
"""Video 483 multi-person overlay renderer, v4 (RTMO re-track).

Same as v3 except: input is the RTMO re-track (v483_pose_multi_v2.csv),
and cleaning uses PER-PHASE bone medians — segments are the five phases
(opening 0-89, Devil's Kiss 90-400, recovery 401-689, hold 690-900,
closing 901-944) instead of one 0-944 segment. The single-segment median
was measured too strict for a tangle (limbs foreshorten constantly);
per-phase segments measured +36% drawn joints on the YOLO track
(1962 -> 2677) with the same gate bars (jump 48.5px, bone_dev 0.30,
min-run 10). No gate bar is loosened.

Reads v483_pose_multi_v2.csv (RTMO + stable assignment, raw — untouched).
Cleaning (per spec, BEFORE drawing):
  1. Pre-filter: any joint with _c < 0.30 is blanked (missing that frame).
  2. clean_pose_rows from the pipeline (tracklib_v2) ONCE PER PERSON,
     W=1708, H=932, segments=PHASES (five phases). Keeps {name}_ok flags
     + smoothed x/y.
     Writes v483_pose_multi_clean.csv (raw file untouched).
Draw (unchanged from overlay #5, except ok flags replace the conf gate):
  - SIX colours, one per woman (W1..W6), stable across the clip.
  - Draw ONLY joints with ok=1, bones only when BOTH ends are ok.
  - Bones ADJACENT joints only; NO face points (indices 0-4 skipped);
    NO text, NO title bar. Referee NOT drawn.
  - No extra display smoothing: the cleaner's OneEuro output is drawn as-is.
Stills at f0/210/450/690/900 + ffmpeg libx264 encode to
overlays/v483_overlay_multi_v4.mp4 (v3 overlay is NOT overwritten).
"""
import csv
import json
import math
import os
import subprocess
import sys

sys.path.insert(0, "/home/hatch/workspace/video-mocap")
from tracklib_v2 import clean_pose_rows  # noqa: E402

import cv2  # noqa: E402

BASE = os.path.dirname(os.path.abspath(__file__))
W, H = 1708, 932
KPT_NAMES = ["nose", "l_eye", "r_eye", "l_ear", "r_ear", "l_shoulder", "r_shoulder",
             "l_elbow", "r_elbow", "l_wrist", "r_wrist", "l_hip", "r_hip",
             "l_knee", "r_knee", "l_ankle", "r_ankle"]
BODY_IDX = list(range(5, 17))  # shoulders..ankles; NO face points
BONES = [(5, 6), (5, 7), (7, 9), (6, 8), (8, 10), (5, 11), (6, 12), (11, 12),
         (11, 13), (13, 15), (12, 14), (14, 16)]
# BGR, six distinct colours: red, green, blue, cyan, magenta, yellow
COLOURS = {"W1": (0, 0, 255), "W2": (0, 255, 0), "W3": (255, 0, 0),
           "W4": (255, 255, 0), "W5": (255, 0, 255), "W6": (0, 215, 255)}
PERSONS = ["W1", "W2", "W3", "W4", "W5", "W6"]
# Five phases (inclusive): opening, Devil's Kiss, recovery, hold, closing.
PHASES = [(0, 89), (90, 400), (401, 689), (690, 900), (901, 944)]
STILLS = [0, 210, 450, 690, 900]
CONF_FLOOR = 0.30
JUMP_VERIFY_PX = 100.0


def load_raw():
    rows = {}
    with open(os.path.join(BASE, "v483_pose_multi_v2.csv")) as f:
        for r in csv.DictReader(f):
            rows.setdefault(r["person_id"], []).append(r)
    for lab in rows:
        rows[lab].sort(key=lambda r: int(r["frame"]))
    return rows


def main():
    raw = load_raw()
    # --- step 1+2: pre-filter _c < 0.30, then clean per person ---
    blanked = 0
    blanked_per_person = {}
    cleaned = {}   # lab -> list of cleaned row dicts
    stats = {}
    for lab in PERSONS:
        rows = raw[lab]
        assert len(rows) == 945, f"{lab}: {len(rows)} rows, expected 945"
        n_blank = 0
        for r in rows:
            if str(r.get("detected", "0")) != "1":
                continue
            for n in KPT_NAMES:
                c = r.get(n + "_c", "")
                try:
                    cv = float(c) if c not in ("", None) else None
                except Exception:
                    cv = None
                if cv is not None and cv < CONF_FLOOR:
                    r[n + "_x"] = ""
                    r[n + "_y"] = ""
                    n_blank += 1
        blanked += n_blank
        blanked_per_person[lab] = n_blank
        cleaned_rows, st = clean_pose_rows(rows, W, H, segments=PHASES)
        cleaned[lab] = cleaned_rows
        stats[lab] = st
        print(f"{lab}: blanked {n_blank} joints _c<0.30; "
              f"jump_rejected={st['jump_rejected']} bone_rejected={st['bone_rejected']} "
              f"bone_rejected_smoothed={st['bone_rejected_smoothed']} "
              f"out_of_frame={st['out_of_frame_rejected']} min_run_dropped={st['min_run_dropped']} "
              f"joints_ok={st['joints_ok']}/{st['joints_total']}", flush=True)

    # --- step 3: write the cleaned multi CSV (raw untouched) ---
    all_rows = []
    for lab in PERSONS:
        all_rows.extend(cleaned[lab])
    all_rows.sort(key=lambda r: (int(r["frame"]), r["person_id"]))
    fieldnames = list(all_rows[0].keys())
    clean_path = os.path.join(BASE, "v483_pose_multi_v2_clean.csv")
    with open(clean_path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(all_rows)
    print(f"wrote {clean_path} ({len(all_rows)} rows)", flush=True)

    # --- step 4: draw only ok=1 joints, bones only when both ends ok ---
    # index cleaned rows by (frame, person)
    by_frame = {}
    for lab in PERSONS:
        for r in cleaned[lab]:
            by_frame.setdefault(int(r["frame"]), {})[lab] = r

    def pt(r, i):
        n = KPT_NAMES[i]
        if int(r.get(n + "_ok", 0)) != 1:
            return None
        try:
            x = float(r[n + "_x"])
            y = float(r[n + "_y"])
        except Exception:
            return None
        return (int(round(x * W)), int(round(y * H)))

    tmpdir = os.path.join(BASE, "multi_tmp_v4")
    os.makedirs(tmpdir, exist_ok=True)
    os.makedirs(os.path.join(BASE, "overlays"), exist_ok=True)
    cap = cv2.VideoCapture(os.path.join(BASE, "v483_h264.mp4"))
    n = 0
    drawn_total = {lab: 0 for lab in PERSONS}
    while True:
        ok, fr = cap.read()
        if not ok:
            break
        fi = n
        n += 1
        frame_rows = by_frame.get(fi, {})
        for lab in PERSONS:
            r = frame_rows.get(lab)
            if not r or str(r.get("detected", "0")) != "1":
                continue
            col = COLOURS[lab]
            pts = {}
            for i in BODY_IDX:
                p = pt(r, i)
                if p is not None:
                    pts[i] = p
                    drawn_total[lab] += 1
            for a, b in BONES:
                if a in pts and b in pts:
                    cv2.line(fr, pts[a], pts[b], col, 3)
            for i, p in pts.items():
                cv2.circle(fr, p, 6, col, -1)
        cv2.imwrite(os.path.join(tmpdir, f"f{n-1:04d}.png"), fr)
        if fi in STILLS:
            cv2.imwrite(os.path.join(BASE, "overlays", f"v483_multi_v4_f{fi}.png"), fr)
        if n % 200 == 0:
            print(f"rendered {n}", flush=True)
    cap.release()
    print(f"rendered {n} frames", flush=True)
    out = os.path.join(BASE, "overlays", "v483_overlay_multi_v4.mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", "30", "-i",
                    os.path.join(tmpdir, "f%04d.png"), "-c:v", "libx264",
                    "-pix_fmt", "yuv420p", "-crf", "20", out], check=True)
    print(f"wrote {out}", flush=True)

    # --- verification: jumps >100px among DRAWN joints, per person ---
    jumps = {lab: [] for lab in PERSONS}
    prev = {}
    for fi in range(945):
        for lab in PERSONS:
            r = by_frame.get(fi, {}).get(lab)
            cur = {}
            if r and str(r.get("detected", "0")) == "1":
                for i in BODY_IDX:
                    p = pt(r, i)
                    if p is not None:
                        cur[i] = p
            if lab in prev:
                for i, p in cur.items():
                    if i in prev[lab]:
                        d = math.hypot(p[0] - prev[lab][i][0], p[1] - prev[lab][i][1])
                        if d > JUMP_VERIFY_PX:
                            jumps[lab].append((fi, KPT_NAMES[i], round(d, 1)))
            prev[lab] = cur
    total_jumps = sum(len(v) for v in jumps.values())
    print(f"VERIFICATION: drawn-joint jumps >{JUMP_VERIFY_PX:.0f}px: {total_jumps} total "
          f"(per person: { {k: len(v) for k, v in jumps.items()} })", flush=True)
    if total_jumps:
        for lab, lst in jumps.items():
            for j in lst[:10]:
                print(f"  {lab} f{j[0]} {j[1]} {j[2]}px", flush=True)

    # drawn counts vs the old renderer's rule (detected + _c>=0.5, pre bone-gate)
    raw_drawable = {lab: 0 for lab in PERSONS}
    for lab in PERSONS:
        for r in raw[lab]:
            if str(r.get("detected", "0")) != "1":
                continue
            for nn in KPT_NAMES[5:]:
                c = r.get(nn + "_c", "")
                try:
                    cv = float(c) if c not in ("", None) else 0.0
                except Exception:
                    cv = 0.0
                if cv >= 0.5:
                    raw_drawable[lab] += 1
    print(f"VERIFICATION: drawn joints v4 (ok=1): {drawn_total} total={sum(drawn_total.values())}",
          flush=True)
    print(f"VERIFICATION: old-rule drawable (detected + _c>=0.5, pre bone-gate): "
          f"{raw_drawable} total={sum(raw_drawable.values())}", flush=True)
    print(f"VERIFICATION: pre-filter blanked _c<0.30: {blanked} total {blanked_per_person}",
          flush=True)
    summary = {
        "blanked_c_lt_0.30": blanked,
        "blanked_per_person": blanked_per_person,
        "clean_stats": stats,
        "drawn_joints_v3": drawn_total,
        "old_rule_drawable": raw_drawable,
        "drawn_jumps_over_100px": {k: len(v) for k, v in jumps.items()},
        "drawn_jumps_detail": {k: v for k, v in jumps.items()},
    }
    with open(os.path.join(BASE, "v483_multi_v4_summary.json"), "w") as f:
        json.dump(summary, f, indent=2)
    print("wrote v483_multi_v4_summary.json", flush=True)


if __name__ == "__main__":
    main()
