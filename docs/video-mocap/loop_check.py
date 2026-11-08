#!/usr/bin/env python3
"""Loopability check for retarget clips, from filtered pose CSV rows (not from GLBs).
For each tracked video: compare first vs last filtered row (hip centre distance,
sh_hip_dy diff, hip_width diff) and velocity agreement (sign of first step vs last
step for hip_cx and hip_cy; |delta| < 0.005 counts as still).
Loopable = pose match (hip dist <= 0.05 AND |dy diff| <= 0.05 AND |width diff| <= 0.05)
AND velocity match. Otherwise loopable=no, with the numbers reported.
Also splits multi-movement clips: reports the largest single-frame hip_cy jump as a
crude movement-change hint (a big jump suggests a cut/change; full split points are
left to the retarget stage, which keys the whole filtered sequence as one clip).
Usage: python3 loop_check.py <results_json...>  (writes loop_log.json next to first input)
"""
import json, csv, math, os, sys

def check(csv_path):
    rows = []
    with open(csv_path) as f:
        for r in csv.DictReader(f):
            if r.get("detected") != "1":
                continue
            try:
                hx, hy = float(r["hip_cx"]), float(r["hip_cy"])
            except Exception:
                continue
            if 0 <= hx <= 1 and 0 <= hy <= 1:
                rows.append(r)
    if len(rows) < 4:
        return {"error": "too few filtered rows", "n_filtered": len(rows)}
    def fl(r, k):
        try: return float(r[k])
        except Exception: return 0.0
    first, last = rows[0], rows[-1]
    dx = fl(last, "hip_cx") - fl(first, "hip_cx")
    dy = fl(last, "hip_cy") - fl(first, "hip_cy")
    dist = round(math.hypot(dx, dy), 4)
    dy_diff = round(abs(fl(last, "sh_hip_dy") - fl(first, "sh_hip_dy")), 4)
    w_diff = round(abs(fl(last, "hip_width") - fl(first, "hip_width")), 4)
    def vel_agree(k):
        d0 = fl(rows[1], k) - fl(rows[0], k)
        d1 = fl(rows[-1], k) - fl(rows[-2], k)
        if abs(d0) < 0.005 or abs(d1) < 0.005:
            return True
        return (d0 > 0) == (d1 > 0)
    vx, vy = vel_agree("hip_cx"), vel_agree("hip_cy")
    pose_match = dist <= 0.05 and dy_diff <= 0.05 and w_diff <= 0.05
    vel_match = vx and vy
    max_jump, max_jump_at = 0.0, 0
    for i in range(1, len(rows)):
        j = abs(fl(rows[i], "hip_cy") - fl(rows[i-1], "hip_cy"))
        if j > max_jump:
            max_jump, max_jump_at = j, i
    return {"n_filtered": len(rows), "first_last_hip_dist": dist,
            "first_last_sh_hip_dy_diff": dy_diff, "first_last_hip_width_diff": w_diff,
            "velocity_match_x": vx, "velocity_match_y": vy,
            "pose_match": pose_match, "velocity_match": vel_match,
            "loopable": bool(pose_match and vel_match),
            "max_single_step_hip_cy_jump": round(max_jump, 4),
            "max_jump_at_filtered_row": max_jump_at}

out = {}
for path in sys.argv[1:]:
    data = json.load(open(path))
    items = data if isinstance(data, list) else []
    for rec in items:
        if rec.get("status") != "downloaded_tracked" or not rec.get("pose_csv"):
            continue
        csvp = os.path.join(os.path.dirname(os.path.abspath(path)), rec["pose_csv"])
        if os.path.exists(csvp):
            out[rec["video"]] = check(csvp)
dest = os.path.join(os.path.dirname(os.path.abspath(sys.argv[1])), "loop_log.json")
json.dump(out, open(dest, "w"), indent=1)
for v in sorted(out):
    print(v, out[v])
print("wrote", dest, len(out), "entries")
