#!/usr/bin/env python3
"""Score survey: calibrate the RTMW SimCC presence threshold from data.

RTMW scores are raw SimCC max logits (NOT probabilities) — frame 0 of
897 showed body joints at 2.5-6.1 and face points at 1.3-1.7. The
pipeline's clean stage does NOT read _v (ok is decided by jump /
bone-deviation / mask / out-of-frame), so the TRACK-time presence
threshold is the real confidence gate. This survey samples frames
across clips with known present/absent joints and prints the score
distribution per joint group, so the threshold is set from measured
separation, not guessed.
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import cv2
import numpy as np


def survey(vid, frames):
    from rtmlib import Wholebody
    D = os.path.join(HERE, f"video{vid}")
    vp = os.path.join(D, f"v{vid}_h264.mp4")
    if not os.path.exists(vp):
        vp = os.path.join(D, f"v{vid}.mp4")
    cap = cv2.VideoCapture(vp)
    W = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    H = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    wb = Wholebody(mode="performance", device="cpu", backend="onnxruntime")
    out = {"vid": vid, "w": W, "h": H, "frames": {}}
    for f in frames:
        if f >= n:
            continue
        cap.set(cv2.CAP_PROP_POS_FRAMES, f)
        ok, frame = cap.read()
        if not ok:
            continue
        kpts_all, scores_all = wb(frame)
        fr = {}
        for di in range(len(kpts_all)):
            ka = np.asarray(kpts_all[di])
            sa = np.asarray(scores_all[di])
            fr[f"p{di}"] = {
                "body": [round(float(x), 2) for x in sa[0:17]],
                "feet": [round(float(x), 2) for x in sa[17:23]],
                "face": [round(float(x), 2) for x in sa[23:91]],
                "hands": [round(float(x), 2) for x in sa[91:133]],
                "n_body_ge2": int(sum(1 for x in sa[0:17] if x >= 2.0)),
                "n_body_ge1": int(sum(1 for x in sa[0:17] if x >= 1.0)),
            }
        out["frames"][str(f)] = fr
        print(f"{vid} f{f}: " + "; ".join(
            f"p{di} body[min {min(v['body']):.2f} med {float(np.median(v['body'])):.2f} max {max(v['body']):.2f} n>=2:{v['n_body_ge2']}] "
            f"feet[min {min(v['feet']):.2f} med {float(np.median(v['feet'])):.2f}] "
            f"face[med {float(np.median(v['face'])):.2f}] "
            f"hands[med {float(np.median(v['hands'])):.2f}]"
            for di, v in fr.items()), flush=True)
    cap.release()
    with open(os.path.join(HERE, f"rtmw_score_survey_{vid}.json"), "w") as fh:
        json.dump(out, fh)
    return out


if __name__ == "__main__":
    # 897 headstand (face visible but inverted; feet foreshortened)
    survey("897", [0, 100, 200, 300, 400, 500, 600, 700, 800])
    # 902 back view the whole clip (face ABSENT — hallucination check)
    survey("902", [0, 100, 200, 300, 400])
    # 890 goth deck close-up (body thin, legs/hips close-up)
    survey("890", [0, 50, 100, 150, 200])
