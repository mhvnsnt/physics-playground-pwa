#!/usr/bin/env python3
"""Draw the v2 multi CSV (W labels) on sample frames — the outfit map.

Shows each clustered woman's skeleton in her W colour so outfits can be
matched to the hold pair. Also prints, for each hold orphan SID, the
first-pass fragment ids it contains (bt_ids) and their spans.
"""
import csv
import json
import os
import sys

import cv2

BASE = os.path.dirname(os.path.abspath(__file__))
W, H = 1708, 932
KPT_NAMES = ["nose", "l_eye", "r_eye", "l_ear", "r_ear", "l_shoulder", "r_shoulder",
             "l_elbow", "r_elbow", "l_wrist", "r_wrist", "l_hip", "r_hip",
             "l_knee", "r_knee", "l_ankle", "r_ankle"]
BODY_IDX = list(range(5, 17))
BONES = [(5, 6), (5, 7), (7, 9), (6, 8), (8, 10), (5, 11), (6, 12), (11, 12),
         (11, 13), (13, 15), (12, 14), (14, 16)]
COLOURS = {"W1": (0, 0, 255), "W2": (0, 255, 0), "W3": (255, 0, 0),
           "W4": (255, 255, 0), "W5": (255, 0, 255), "W6": (0, 215, 255),
           "REF": (255, 255, 255)}


def main():
    frames = [int(x) for x in sys.argv[1:]] or [40]
    rows = {}
    with open(os.path.join(BASE, "v483_pose_multi_v2.csv")) as f:
        for r in csv.DictReader(f):
            rows.setdefault(int(r["frame"]), {})[r["person_id"]] = r
    with open(os.path.join(BASE, "v483_pose_multi_v2_REF.csv")) as f:
        for r in csv.DictReader(f):
            rows.setdefault(int(r["frame"]), {})["REF"] = r
    cap = cv2.VideoCapture(os.path.join(BASE, "v483_h264.mp4"))
    for fr in frames:
        cap.set(cv2.CAP_PROP_POS_FRAMES, fr)
        ok, img = cap.read()
        assert ok, fr
        for lab, r in rows.get(fr, {}).items():
            if r.get("detected") != "1":
                continue
            col = COLOURS[lab]
            pts = {}
            for i in BODY_IDX:
                n = KPT_NAMES[i]
                try:
                    c = float(r[n + "_c"])
                    x = float(r[n + "_x"])
                    y = float(r[n + "_y"])
                except Exception:
                    continue
                if c >= 0.5:
                    pts[i] = (int(x * W), int(y * H))
            for a, b in BONES:
                if a in pts and b in pts:
                    cv2.line(img, pts[a], pts[b], col, 3)
            for i, p in pts.items():
                cv2.circle(img, p, 6, col, -1)
            if pts:
                xs = [p[0] for p in pts.values()]
                ys = [p[1] for p in pts.values()]
                cv2.putText(img, lab, (min(xs), max(min(ys) - 8, 15)),
                            cv2.FONT_HERSHEY_SIMPLEX, 1.0, col, 2)
        out = os.path.join(BASE, "v2map_f%d.png" % fr)
        cv2.imwrite(out, img)
        print(f"wrote {out}", flush=True)
    cap.release()
    # hold orphan SIDs -> fragment ids they contain
    t = json.load(open(os.path.join(BASE, "v483_multi_tracks_v2.json")))
    print("hold orphan SIDs and their fragment ids:")
    for sid, st in sorted(t["tracks"].items(), key=lambda kv: kv[1]["first_frame"]):
        if st["label"] == "ORPHAN" and st["first_frame"] >= 680 and st["n_det"] >= 10:
            print(f"  {sid}: f{st['first_frame']}-{st['last_frame']} n={st['n_det']} "
                  f"frag_ids={st['top_bt_ids']}")


if __name__ == "__main__":
    main()
