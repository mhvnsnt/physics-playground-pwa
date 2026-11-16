"""Measure 333 source CSV: per-joint visibility + limb-angle jitter (deg/frame).

Same method as the 295 study: absolute limb angle from joint x,y positions
(atan2, image coords), per-frame delta (wrapped to [-180, 180]), max/p95/median.
"""
import csv
import math

import numpy as np

SRC = "/home/hatch/workspace/video-mocap/video333/v333_pose.csv"

LIMBS = {
    "upper_arm.L": ("l_shoulder", "l_elbow"),
    "forearm.L": ("l_elbow", "l_wrist"),
    "upper_arm.R": ("r_shoulder", "r_elbow"),
    "forearm.R": ("r_elbow", "r_wrist"),
    "thigh.L": ("l_hip", "l_knee"),
    "shin.L": ("l_knee", "l_ankle"),
    "thigh.R": ("r_hip", "r_knee"),
    "shin.R": ("r_knee", "r_ankle"),
}

JOINTS = ["l_shoulder", "r_shoulder", "l_elbow", "r_elbow", "l_wrist",
          "r_wrist", "l_hip", "r_hip", "l_knee", "r_knee", "l_ankle",
          "r_ankle", "l_heel", "r_heel", "l_foot", "r_foot", "nose"]


def main():
    with open(SRC, newline="") as f:
        rows = list(csv.DictReader(f))
    n = len(rows)
    print(f"frames: {n}")

    def arr(j, suf):
        return np.array([float(r[f"{j}_{suf}"]) for r in rows])

    print("\n-- visibility (median, frac >= 0.5, frames >= 0.5) --")
    for j in JOINTS:
        v = arr(j, "v")
        print(f"{j:12s} med={np.median(v):.3f} frac>=0.5={np.mean(v >= 0.5):.3f} "
              f"n={int(np.sum(v >= 0.5))}")

    print("\n-- limb-angle jitter (deg/frame): max / p95 / median, top frames --")
    for name, (a, b) in LIMBS.items():
        xa, ya = arr(a, "x"), arr(a, "y")
        xb, yb = arr(b, "x"), arr(b, "y")
        ang = np.degrees(np.arctan2(yb - ya, xb - xa))
        d = np.diff(ang)
        d = (d + 180) % 360 - 180  # wrap
        d = np.abs(d)
        srt = np.sort(d)
        top = sorted(range(len(d)), key=lambda i: -d[i])[:6]
        print(f"{name:12s} max={d.max():6.1f} p95={srt[int(len(srt)*0.95)]:5.1f} "
              f"med={np.median(d):5.2f} top={[(i+2, round(float(d[i]), 1)) for i in top]}")


if __name__ == "__main__":
    main()
