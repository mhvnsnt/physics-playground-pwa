#!/usr/bin/env python3
"""Adri hook-hands before/after proof video — side-by-side hand skeletons.

BEFORE (left, red): fingers FROZEN at the frame-0 curls — the shipped
mocap-clip state (0 finger joints in every shipped clip: no finger
animation at all). AFTER (right, green): the same take's curls through
the gated hands pipeline (pop repair -> gap repair -> One Euro "finger"
-> hand plant -> MANO solve). Both sides are the SAME FK reconstruction
from the same Adri hand geometry, so any difference is the pipeline's
doing — the fingers curling, extending to hook, and returning.

View: palm-frame side view (Y along the fingers -> horizontal, Z toward
the palm face -> vertical), wrist at left. Bottom strip: index-finger
total flexion (MCP+PIP+DIP, deg) over the whole take — before flat,
after live — with a white playhead. Phase labels: REST / HOOK (plant
f161-350) / RETURN.
"""
import json
import os
import subprocess
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hands_pipeline as hp

CLEANED = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "out", "hook_hands_cleaned.json")
OUTDIR = "/tmp/w6_hands_proof_frames"
OUT = "/home/hatch/workspace/your_files/adri-hook-hands-before-after-20261116.mp4"

W, H = 1280, 720
STRIP_H = 140
FINGER_COLORS = [(255, 200, 60), (60, 160, 255), (80, 220, 120),
                 (220, 120, 220), (220, 220, 80)]  # thumb..pinky (BGR)
FINGER_NAMES = ["thumb", "index", "middle", "ring", "pinky"]
# skeleton layout: [0] wrist, then per finger 4 joints
FINGER_IDX = [(1 + fi * 4, 1 + fi * 4 + 4) for fi in range(5)]


def draw_hand(img, cx, cy, skel, scale, color, frozen):
    """skel (21,3) mm in palm frame. Side view: x=Y, y=Z (up)."""
    def px(p):
        return (int(cx + p[1] * scale), int(cy - p[2] * scale))
    # palm outline (wrist + finger bases), faint
    base_pts = [skel[0]] + [skel[1 + fi * 4] for fi in range(5)]
    for i in range(len(base_pts) - 1):
        cv2.line(img, px(base_pts[i]), px(base_pts[i + 1]),
                 (70, 70, 70), 1, cv2.LINE_AA)
    for fi, (s, e) in enumerate(FINGER_IDX):
        pts = skel[s:e]
        col = FINGER_COLORS[fi] if not frozen else color
        for j in range(3):
            cv2.line(img, px(pts[j]), px(pts[j + 1]), col, 4, cv2.LINE_AA)
        for j in range(4):
            cv2.circle(img, px(pts[j]), 6 if j < 3 else 7, col, -1,
                       cv2.LINE_AA)
    # wrist marker
    cv2.circle(img, px(skel[0]), 9, color, 2, cv2.LINE_AA)


def main():
    doc = json.load(open(CLEANED))
    after = np.array(doc["fk_skeleton_mm"])  # (T,21,3)
    curls = np.array(doc["curls_rad"])
    curls_raw = np.array(doc["curls_rad_raw"])
    T = len(after)
    # BEFORE: frame-0 curls held for the whole take (frozen fingers).
    before_curls = np.repeat(curls_raw[0:1], T, axis=0)
    before = hp.fk_hand_skeleton(before_curls)
    idx_flex_after = np.degrees(curls[:, 1, :]).sum(axis=1)
    idx_flex_before = np.degrees(before_curls[:, 1, :]).sum(axis=1)
    os.makedirs(OUTDIR, exist_ok=True)
    # side view scale: hand spans Y 0..~190 mm, Z -60..+60 mm
    scale = 2.6  # px per mm
    for t in range(T):
        img = np.full((H, W, 3), 18, dtype=np.uint8)
        panel_w = W // 2
        # titles
        cv2.putText(img, "BEFORE - fingers frozen (shipped mocap: 0 finger joints)",
                    (20, 36), cv2.FONT_HERSHEY_SIMPLEX, 0.62, (90, 90, 255), 2,
                    cv2.LINE_AA)
        cv2.putText(img, "AFTER - hook-take curls, gated pipeline",
                    (panel_w + 20, 36), cv2.FONT_HERSHEY_SIMPLEX, 0.62,
                    (90, 220, 120), 2, cv2.LINE_AA)
        phase = "REST" if t < 161 else ("HOOK (plant f161-350)" if t <= 350
                                        else "RETURN")
        cv2.putText(img, f"frame {t} / {T - 1}   {t / 30.0:.2f}s   {phase}",
                    (20, H - STRIP_H - 14), cv2.FONT_HERSHEY_SIMPLEX, 0.6,
                    (220, 220, 220), 2, cv2.LINE_AA)
        cy = (H - STRIP_H) // 2 + 40
        draw_hand(img, 90, cy, before[t], scale, (90, 90, 255), frozen=True)
        draw_hand(img, panel_w + 90, cy, after[t], scale, (90, 220, 120),
                  frozen=False)
        # finger labels on the after side (first frame only positions)
        cv2.putText(img, "R hand, side view (fingers ->, palm face up)",
                    (panel_w + 20, H - STRIP_H - 14),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.55, (180, 180, 180), 1,
                    cv2.LINE_AA)
        # bottom strip: index total flexion
        y0 = H - STRIP_H + 10
        y1 = H - 20
        x0, x1 = 40, W - 40
        cv2.rectangle(img, (x0, y0), (x1, y1), (40, 40, 40), -1)
        cv2.putText(img, "index flexion MCP+PIP+DIP (deg)",
                    (x0 + 6, y0 + 18), cv2.FONT_HERSHEY_SIMPLEX, 0.5,
                    (200, 200, 200), 1, cv2.LINE_AA)
        lo, hi = 60.0, 200.0  # zoomed: before sits at 98 deg, after 73-191

        def trace(vals, col):
            pts = []
            for k, v in enumerate(vals):
                x = int(x0 + (x1 - x0) * k / (T - 1))
                y = int(y1 - (y1 - y0 - 24) * (v - lo) / (hi - lo))
                pts.append((x, y))
            cv2.polylines(img, [np.array(pts)], False, col, 2, cv2.LINE_AA)
        trace(idx_flex_before, (90, 90, 255))
        trace(idx_flex_after, (90, 220, 120))
        px_play = int(x0 + (x1 - x0) * t / (T - 1))
        cv2.line(img, (px_play, y0), (px_play, y1), (255, 255, 255), 1)
        cv2.imwrite(os.path.join(OUTDIR, f"f{t:04d}.png"), img)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", "30",
                    "-i", os.path.join(OUTDIR, "f%04d.png"),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20",
                    OUT], check=True)
    print("wrote", OUT, os.path.getsize(OUT), "bytes,", T, "frames")


if __name__ == "__main__":
    main()
