#!/usr/bin/env python3
"""Splice the in-car left-side re-track chunks (fix A-D) into the main 470 CSVs.
Backs up originals to *.pre-swapfix. Verifies frame coverage + pose-face agreement after."""
import csv, os, shutil, math

BASE = "/home/hatch/workspace/video-mocap/video470"
PAIRS = [
    ("v470_pose.csv", "v470_pose_fix{tag}.csv"),
    ("v470_face_mesh.csv", "v470_face_mesh_fix{tag}.csv"),
    ("v470_face_blendshapes.csv", "v470_face_blendshapes_fix{tag}.csv"),
    ("v470_eyes_lips.csv", "v470_eyes_lips_fix{tag}.csv"),
    ("v470_hands.csv", "v470_hands_fix{tag}.csv"),
    ("v470_body_params.csv", "v470_body_params_fix{tag}.csv"),
]
import os
TAGS = os.environ.get("SPLICE_TAGS", "A,B,C,D").split(",")

def read_rows(path):
    with open(path, newline="") as f:
        r = csv.DictReader(f)
        rows = list(r)
        return r.fieldnames, rows

def main():
    for main_name, fix_tpl in PAIRS:
        main_path = os.path.join(BASE, main_name)
        fields, rows = read_rows(main_path)
        by_frame = {int(r["frame"]): r for r in rows}
        n_replaced = 0
        for tag in TAGS:
            fix_path = os.path.join(BASE, fix_tpl.format(tag=tag))
            ffields, frows = read_rows(fix_path)
            assert set(ffields) <= set(fields), f"{fix_path}: fix has fields not in main: {set(ffields)-set(fields)}"
            for fr in frows:
                fnum = int(fr["frame"])
                assert fnum in by_frame, f"frame {fnum} not in {main_name}"
                by_frame[fnum] = fr
                n_replaced += 1
        # backup once
        bak = main_path + ".pre-swapfix"
        if not os.path.exists(bak):
            shutil.copy2(main_path, bak)
        out = [by_frame[int(r["frame"])] for r in rows]  # preserve original order
        assert len(out) == len(rows) == 16721, (main_name, len(out))
        with open(main_path, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=fields)
            w.writeheader()
            w.writerows(out)
        print(f"{main_name}: replaced {n_replaced} rows, total {len(out)}")

    # verification: pose-face nose agreement on the spliced in-car stretch
    _, pose = read_rows(os.path.join(BASE, "v470_pose.csv"))
    _, face = read_rows(os.path.join(BASE, "v470_face_mesh.csv"))
    pmap = {int(r["frame"]): r for r in pose}
    fmap = {int(r["frame"]): r for r in face}
    def flt(row, k):
        try:
            v = float(row[k]); return v if v == v else None
        except Exception:
            return None
    for a, b, label in [(4507, 16578, "in-car"), (0, 4507, "outdoor")]:
        tot = bad = pdet = fdet = 0
        for fr in range(a, b):
            pr, frw = pmap[fr], fmap[fr]
            if pr["detected"] == "1": pdet += 1
            if frw["detected"] == "1": fdet += 1
            if pr["detected"] != "1" or frw["detected"] != "1": continue
            px, py = flt(pr, "nose_x"), flt(pr, "nose_y")
            fx, fy = flt(frw, "lm1_x"), flt(frw, "lm1_y")
            if None in (px, py, fx, fy): continue
            tot += 1
            if math.hypot(px - fx, py - fy) > 0.15: bad += 1
        print(f"{label}: pose_det={pdet} face_det={fdet} both={tot} nose-dist>0.15={bad} ({100*bad/max(tot,1):.1f}%)")

if __name__ == "__main__":
    main()
