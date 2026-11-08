#!/usr/bin/env python3
"""Render the v2 cucumber object overlay video + key stills.

Draws the green rotated box (tip-to-base length, measured width), the red
tip dot, a 30-frame tip trail (consecutive visible frames only), and a
frame/visibility label. Same visual language as the v1 overlay so the two
can be compared frame for frame. The v1 mp4 is kept as
m109026_object_overlay.v1.mp4 before this overwrites the main name.
"""
import cv2
import csv
import math
import os
import shutil
import numpy as np

BASE = os.path.dirname(os.path.abspath(__file__))
VIDEO = os.path.join(BASE, "video.mp4")
TRACK = os.path.join(BASE, "object_track.csv")
OUT_DIR = os.path.join(BASE, "overlays")
OUT_MP4 = os.path.join(OUT_DIR, "m109026_object_overlay.mp4")
V1_MP4 = os.path.join(OUT_DIR, "m109026_object_overlay.v1.mp4")

# frames to save as stills: old v1 worst frames + v2 key frames
STILLS = [5, 164, 624, 1367, 1531,  # old worst (v1 teleports)
          167,                      # segment-C entry bring-in
          769, 1946,                # flip-check proof frames
          1471,                     # fastest stroke window 1468-1475
          977,                      # deepest hold (sustained)
          2679,                     # withdraw
          2760]                     # final return to mouth


def draw_box(frame, r):
    cx, cy = float(r["x"]), float(r["y"])
    L, Wd = float(r["length_px"]), float(r["width_px"])
    th = math.radians(float(r["angle_deg"]))
    ux, uy = math.cos(th), math.sin(th)
    nx, ny = -uy, ux
    hl, hw = L / 2, Wd / 2
    pts = []
    for su, sn in ((1, 1), (1, -1), (-1, -1), (-1, 1)):
        pts.append((int(cx + su * ux * hl + sn * nx * hw),
                    int(cy + su * uy * hl + sn * ny * hw)))
    cv2.polylines(frame, [np.array(pts, dtype=np.int32)], True, (0, 255, 0), 3)
    return pts


def main():
    if os.path.exists(OUT_MP4) and not os.path.exists(V1_MP4):
        shutil.copy2(OUT_MP4, V1_MP4)
        print(f"backed up v1 overlay -> {V1_MP4}")
    rows = {int(r["frame"]): r for r in csv.DictReader(open(TRACK))}
    cap = cv2.VideoCapture(VIDEO)
    fps = cap.get(cv2.CAP_PROP_FPS)
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    vw = cv2.VideoWriter(OUT_MP4, fourcc, fps, (w, h))
    trail = []  # (frame, x, y)
    fi = 0
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        r = rows.get(fi)
        if r is not None and r["visible"] == "1":
            draw_box(frame, r)
            tx, ty = float(r["tip_x"]), float(r["tip_y"])
            bx, by = float(r["base_x"]), float(r["base_y"])
            # trail: consecutive visible frames only
            if trail and fi - trail[-1][0] > 1:
                trail = []
            trail.append((fi, tx, ty))
            trail = trail[-30:]
            for j in range(1, len(trail)):
                a = max(1, int(255 * j / len(trail)))
                cv2.line(frame,
                         (int(trail[j - 1][1]), int(trail[j - 1][2])),
                         (int(trail[j][1]), int(trail[j][2])),
                         (0, 165, 255), 2, cv2.LINE_AA)
            cv2.circle(frame, (int(tx), int(ty)), 9, (0, 0, 255), -1)
            cv2.circle(frame, (int(tx), int(ty)), 12, (0, 0, 255), 2)
            cv2.putText(frame, "TIP", (int(tx) + 14, int(ty) - 12),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)
            cv2.circle(frame, (int(bx), int(by)), 6, (0, 255, 0), -1)
            label = f"f{fi}  object: VISIBLE conf {float(r['confidence']):.2f}"
        else:
            trail = []
            label = f"f{fi}  object: NOT VISIBLE"
        cv2.putText(frame, label, (16, 36),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 2)
        cv2.putText(frame, "CUCUMBER OBJECT TRACK v2 (green box, red tip)",
                    (16, h - 16),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
        vw.write(frame)
        if fi in STILLS:
            p = os.path.join(OUT_DIR, f"obj_still_v2_f{fi}.jpg")
            cv2.imwrite(p, frame, [cv2.IMWRITE_JPEG_QUALITY, 92])
            print(f"still {p}")
        fi += 1
        if fi % 500 == 0:
            print(f"frame {fi}/{n}", flush=True)
    cap.release()
    vw.release()
    print(f"wrote {OUT_MP4} frames={fi}")

if __name__ == "__main__":
    main()
