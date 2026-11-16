#!/usr/bin/env python3
"""Draw RTMO raw detections (with fragment ids) on sample frames.

Used to visually identify orphan fragments in the hold window — which
fragment is which woman — so the hold can be clustered by a human-verified
curated override instead of a colour metric that cannot tell bare-skin
pile-up bodies apart. Reads v483_pose_rtmo_raw.json; draws COCO-17
skeletons (adjacent pairs only) + frag id label per detection.
"""
import json
import os
import sys

import cv2

BASE = os.path.dirname(os.path.abspath(__file__))
W, H = 1708, 932
COCO_PAIRS = [(0, 1), (0, 2), (1, 3), (2, 4), (5, 6), (5, 7), (6, 8), (7, 9),
              (8, 10), (5, 11), (6, 12), (11, 12), (11, 13), (12, 14),
              (13, 15), (14, 16)]
COLS = [(0, 0, 255), (0, 255, 0), (255, 0, 0), (255, 255, 0), (255, 0, 255),
        (0, 215, 255), (255, 128, 0), (128, 0, 255), (0, 128, 255),
        (128, 255, 0), (255, 0, 128), (0, 255, 255)]


def main():
    frames = [int(x) for x in sys.argv[1:]] or [700, 750, 800, 850]
    with open(os.path.join(BASE, "v483_pose_rtmo_raw.json")) as f:
        raw = json.load(f)
    data = {d["frame"]: d for d in raw["data"]}
    cap = cv2.VideoCapture(os.path.join(BASE, "v483_h264.mp4"))
    for fr in frames:
        cap.set(cv2.CAP_PROP_POS_FRAMES, fr)
        ok, img = cap.read()
        assert ok, fr
        for di, det in enumerate(data[fr]["dets"]):
            col = COLS[det["track_id"] % len(COLS)]
            k = det["kpts"]
            pts = {}
            for j in range(17):
                if k[j][2] >= 0.5:
                    pts[j] = (int(k[j][0] * W), int(k[j][1] * H))
            for a, b in COCO_PAIRS:
                if a in pts and b in pts:
                    cv2.line(img, pts[a], pts[b], col, 3)
            for j, p in pts.items():
                cv2.circle(img, p, 6, col, -1)
            if pts:
                xs = [p[0] for p in pts.values()]
                ys = [p[1] for p in pts.values()]
                cv2.putText(img, f"frag{det['track_id']}:{len(pts)}",
                            (min(xs), max(min(ys) - 8, 15)),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.9, col, 2)
        out = os.path.join(BASE, "rtmo_frag_f%d.png" % fr)
        cv2.imwrite(out, img)
        print(f"wrote {out} ({len(data[fr]['dets'])} dets)", flush=True)
    cap.release()


if __name__ == "__main__":
    main()
