#!/usr/bin/env python3
"""Combined multi-person overlay for video 2504 (four women, frog clip).

Draws ALL FOUR cleaned per-person tracks on the same video, with the exact
drawing rules of mocap_pipeline.stage_overlay (only ok-flagged joints,
bones only when both ends ok, face mesh only in front/side view when
detected + stable, hands only when wrist-gated, NO TEXT). Adapted from
video898/overlay898_multi.py.
  P1 (red-haired centre, front): green bones, red dots.
  P2: cyan bones, magenta dots.
  P3: yellow bones, white dots.
  P4: orange bones, blue dots.
Draw order P4, P3, P2, P1 — P1 (front woman) on top.
Reads the CLEANED per-person CSVs (after run2504_four.py).
"""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PARENT = os.path.dirname(HERE)
sys.path.insert(0, PARENT)

import cv2

from mocap_pipeline import FPS, POSE_NAMES, POSE_PAIRS, fval, load_csv

D = HERE
VID = "2504"
PEOPLE = ("P1", "P2", "P3", "P4")

STYLE = {
    "P1": {"bone": (0, 255, 0), "joint": (0, 0, 255),
           "face": (255, 128, 0), "hand": (255, 0, 0)},
    "P2": {"bone": (255, 255, 0), "joint": (255, 0, 255),
           "face": (255, 0, 255), "hand": (255, 0, 255)},
    "P3": {"bone": (0, 255, 255), "joint": (255, 255, 255),
           "face": (255, 255, 255), "hand": (255, 255, 255)},
    "P4": {"bone": (0, 165, 255), "joint": (255, 0, 0),
           "face": (255, 0, 0), "hand": (255, 0, 0)},
}


def main():
    video = os.path.join(D, f"v{VID}_h264.mp4")
    out_p = os.path.join(D, f"v{VID}_overlay_multi_v2.mp4")
    data = {}
    for who in PEOPLE:
        data[who] = {
            "pose": {int(r["frame"]): r for r in load_csv(os.path.join(D, f"v{VID}_{who}_pose.csv"))},
            "face": {int(r["frame"]): r for r in load_csv(os.path.join(D, f"v{VID}_{who}_face_mesh.csv"))},
            "hands": {int(r["frame"]): r for r in load_csv(os.path.join(D, f"v{VID}_{who}_hands.csv"))},
        }
    cap = cv2.VideoCapture(video)
    W = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    H = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = cap.get(cv2.CAP_PROP_FPS) or FPS
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    out = cv2.VideoWriter(out_p, fourcc, fps, (W, H))
    drawn = {who: {"pose_joints": 0, "pose_bones": 0, "face_frames": 0, "hand_joints": 0}
             for who in PEOPLE}
    i = 0
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        for who in reversed(PEOPLE):  # P4 first, P1 on top
            pr = data[who]["pose"].get(i, {})
            fr = data[who]["face"].get(i, {})
            hr = data[who]["hands"].get(i, {})
            st = STYLE[who]
            view = pr.get("view", "")
            if not view and str(fr.get("detected", "0")) == "1":
                for dd in range(1, 31):
                    for j in (i - dd, i + dd):
                        nr = data[who]["pose"].get(j)
                        if nr and str(nr.get("detected", "0")) == "1" and nr.get("view"):
                            view = nr["view"]
                            break
                    if view:
                        break
            if (str(fr.get("detected", "0")) == "1"
                    and str(fr.get("face_stable", "1")) == "1"
                    and view in ("front", "side")):
                drawn[who]["face_frames"] += 1
                for k in range(0, 478, 8):
                    x, y = fval(fr, f"lm{k}_x"), fval(fr, f"lm{k}_y")
                    if x is not None and y is not None and 0 <= x <= 1 and 0 <= y <= 1:
                        cv2.circle(frame, (int(x * W), int(y * H)), 3, st["face"], -1)
            if str(hr.get("detected", "0")) == "1":
                for hi in range(2):
                    if str(hr.get(f"hand{hi}_ok", "0")) != "1":
                        continue
                    for j in range(21):
                        x, y = fval(hr, f"hand{hi}_lm{j}_x"), fval(hr, f"hand{hi}_lm{j}_y")
                        if x is not None and y is not None and 0 <= x <= 1 and 0 <= y <= 1:
                            cv2.circle(frame, (int(x * W), int(y * H)), 4, st["hand"], -1)
                            drawn[who]["hand_joints"] += 1
            if str(pr.get("detected", "0")) == "1":
                pts = {}
                for idx, n in enumerate(POSE_NAMES):
                    if str(pr.get(f"{n}_ok", "0")) != "1":
                        continue
                    x, y = fval(pr, f"{n}_x"), fval(pr, f"{n}_y")
                    if x is not None and y is not None and 0 <= x <= 1 and 0 <= y <= 1:
                        pts[idx] = (int(x * W), int(y * H))
                for a, b in POSE_PAIRS:
                    if a in pts and b in pts:
                        cv2.line(frame, pts[a], pts[b], st["bone"], 3)
                        drawn[who]["pose_bones"] += 1
                for idx, p in pts.items():
                    if idx < 11:
                        continue  # face joints are the mesh, not pose dots
                    cv2.circle(frame, p, 5, st["joint"], -1)
                    drawn[who]["pose_joints"] += 1
        out.write(frame)
        i += 1
    out.release()
    cap.release()
    n_frames = int(subprocess.check_output(
        ["ffprobe", "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream=nb_frames", "-of", "csv=p=0", out_p]).strip())
    assert n_frames == i, f"overlay frame mismatch {n_frames} vs {i}"
    print(json.dumps({"frames": i, "overlay": os.path.basename(out_p), "drawn": drawn}, indent=1))


if __name__ == "__main__":
    main()
