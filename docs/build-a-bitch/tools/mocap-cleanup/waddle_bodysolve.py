#!/usr/bin/env python3
"""Build a W5 body-solve JSON for the Adri waddle from the on-disk MediaPipe capture.

Source (verified on disk 2026-11-17, L5a):
  ~/workspace/_glute-study-20261108/landmarks.json
  — Facebook reel 2430215264052490, "How I be walking around the gym on leg day",
    squishyymama, posted 2026-11-05; raw reel.mp4, 188 frames, 6.29 s.
  — MediaPipe Pose world landmarks (33 pts / frame, hip-centred metres).

Body-solve schema (as consumed by smoothnet_bakeoff.py / cleanup_pipeline.py):
  {"fps": float, "frames": [{"root": [x,y,z], "ankL": [...], "ankR": [...],
                             "kneeL": [...], "kneeR": [...]}, ...]}
  root  = midpoint of hips (MediaPipe 23/24)
  kneeL = 25, kneeR = 26, ankL = 27, ankR = 28 (MediaPipe Pose indices)
  No filtering, no gap-fill, no inventing: raw world positions verbatim, so the
  bake-off measures the filters, not this script. Units are metres as tracked.

Usage: python3 waddle_bodysolve.py [landmarks.json] [out.json]
Defaults: the glute-study landmarks.json above, out = waddle_body_solve.json
"""
import json
import os
import sys

DEFAULT_SRC = os.path.expanduser(
    "~/workspace/_glute-study-20261108/landmarks.json")
DEFAULT_OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "waddle_body_solve.json")

HIP_L, HIP_R, KNEE_L, KNEE_R, ANK_L, ANK_R = 23, 24, 25, 26, 27, 28


def _pt(p):
    return [float(p["x"]), float(p["y"]), float(p["z"])]


def build(src_path):
    doc = json.load(open(src_path))
    fps = float(doc.get("fps", 29.97))
    frames = []
    for f in doc["frames"]:
        w = f["world"]
        assert len(w) == 33, f"frame {f.get('frame')}: {len(w)} landmarks, expected 33"
        hl, hr = _pt(w[HIP_L]), _pt(w[HIP_R])
        root = [(hl[i] + hr[i]) / 2.0 for i in range(3)]
        frames.append({
            "root": root,
            "kneeL": _pt(w[KNEE_L]), "kneeR": _pt(w[KNEE_R]),
            "ankL": _pt(w[ANK_L]), "ankR": _pt(w[ANK_R]),
        })
    return {"fps": fps, "frames": frames,
            "source": "waddle MediaPipe Pose world landmarks, "
                      "FB reel 2430215264052490 (squishyymama, 2026-11-05), "
                      "188 frames, raw positions, no filtering"}


def main():
    src = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_SRC
    out = sys.argv[2] if len(sys.argv) > 2 else DEFAULT_OUT
    doc = build(src)
    json.dump(doc, open(out, "w"), indent=1)
    print(f"waddle body-solve -> {out}: {len(doc['frames'])} frames @ {doc['fps']} fps")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
