#!/usr/bin/env python3
"""Loop check for full pose CSVs (Lane 4).

Loop = BOTH: (a) first detected pose ~= last detected pose, and
(b) end velocity ~= start velocity, where velocity is the per-sample
pose delta (sample step = every 2nd source frame, ~15 fps).
Metrics are mean absolute differences over all joint x/y columns,
in normalised image coordinates (0-1). Thresholds are stated, not
hidden: pose_diff < 0.05 AND vel_diff < 0.05 counts as looping.
Anything else is reported as NOT looping — play once, do not loop.
Usage: python3 loop_check.py <csv> [<csv> ...]  -> JSON lines
"""
import csv, sys, json

JOINTS = ["nose", "l_shoulder", "r_shoulder", "l_elbow", "r_elbow",
          "l_wrist", "r_wrist", "l_hip", "r_hip", "l_knee", "r_knee",
          "l_ankle", "r_ankle"]

def pose_vec(r):
    v = []
    for j in JOINTS:
        try:
            v += [float(r[j + "_x"]), float(r[j + "_y"])]
        except Exception:
            v += [0.0, 0.0]
    return v

def check(path):
    rows = [r for r in csv.DictReader(open(path)) if r.get("detected") == "1"]
    if len(rows) < 3:
        return {"csv": path, "error": "fewer than 3 detected rows"}
    first, second, penult, last = (pose_vec(r) for r in
                                   (rows[0], rows[1], rows[-2], rows[-1]))
    n = len(first)
    pose_diff = sum(abs(a - b) for a, b in zip(first, last)) / n
    start_vel = [b - a for a, b in zip(first, second)]
    end_vel = [b - a for a, b in zip(penult, last)]
    vel_diff = sum(abs(a - b) for a, b in zip(start_vel, end_vel)) / n
    loops = pose_diff < 0.05 and vel_diff < 0.05
    return {"csv": path, "detected_rows": len(rows),
            "pose_diff_first_vs_last": round(pose_diff, 4),
            "vel_diff_end_vs_start": round(vel_diff, 4),
            "loops": loops,
            "verdict": "LOOPS" if loops else "DOES NOT LOOP - play once, do not loop"}

if __name__ == "__main__":
    for p in sys.argv[1:]:
        print(json.dumps(check(p)))
