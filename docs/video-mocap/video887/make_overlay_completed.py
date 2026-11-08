#!/usr/bin/env python3
"""Completed overlay for the mocap-completion pilot (887).

Draws the skeleton from a COMPLETED pose CSV (tracked + IK-filled legs).
Tracked bones/joints: green lines / red dots (same as the v3 pipeline).
Completed bones/joints (knee/ankle with *_completed==1): ORANGE lines/dots.
Face mesh + hands: same as the v3 pipeline (blue/orange face dots, blue hand dots).
Joints outside the frame (0<=x<=1, 0<=y<=1) are not drawn — so the completed
ankles (y>1, below the frame) are not drawn, only the completed thighs
(hip->knee, in-frame) show. That is honest: the feet are below the frame.

Usage:
  python3 make_overlay_completed.py --video v887_h264.mp4 \
      --pose v887_pose_completed.csv --face v887_face_mesh.csv \
      --hands v887_hands.csv --out v887_overlay_completed.mp4
Runs under the venv python (needs cv2): ~/workspace/video-mocap/venv/bin/python
"""
import argparse, csv, os, subprocess, sys

# Same pairs as the v3 pipeline (mocap_pipeline.py POSE_PAIRS), MediaPipe indices.
POSE_PAIRS = [(11, 13), (13, 15), (12, 14), (14, 16),
              (11, 23), (12, 24), (23, 24),
              (23, 25), (25, 27), (27, 29), (29, 31),
              (24, 26), (26, 28), (28, 30), (30, 32)]
POSE_NAMES = ["nose", "l_eye_in", "l_eye", "l_eye_out", "r_eye_in", "r_eye",
              "r_eye_out", "l_ear", "r_ear", "l_mouth", "r_mouth",
              "l_shoulder", "r_shoulder", "l_elbow", "r_elbow",
              "l_wrist", "r_wrist", "l_pinky", "r_pinky", "l_index", "r_index",
              "l_thumb", "r_thumb", "l_hip", "r_hip", "l_knee", "r_knee",
              "l_ankle", "r_ankle", "l_heel", "r_heel", "l_foot", "r_foot"]
# BGR colours (OpenCV): green tracked, orange completed, red tracked joints.
GREEN = (0, 255, 0)
ORANGE = (0, 165, 255)
RED = (0, 0, 255)
COMPLETED_JOINTS = {"l_knee", "r_knee", "l_ankle", "r_ankle"}

def load_csv(path):
    with open(path) as f:
        return {int(r["frame"]): r for r in csv.DictReader(f)}

def fval(r, k):
    try:
        v = float(r[k])
    except (KeyError, TypeError, ValueError):
        return None
    return v

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--video", required=True)
    p.add_argument("--pose", required=True)
    p.add_argument("--face", required=True)
    p.add_argument("--hands", required=True)
    p.add_argument("--out", required=True)
    a = p.parse_args()
    import cv2
    pose = load_csv(a.pose)
    face = load_csv(a.face)
    hands = load_csv(a.hands)
    cap = cv2.VideoCapture(a.video)
    W = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    H = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    out = cv2.VideoWriter(a.out, cv2.VideoWriter_fourcc(*"mp4v"), fps, (W, H))
    drawn = {"pose_bones": 0, "completed_bones": 0, "pose_joints": 0,
             "completed_joints": 0, "face_frames": 0, "hand_joints": 0}
    i = 0
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        pr = pose.get(i, {})
        fr = face.get(i, {})
        hr = hands.get(i, {})
        view = pr.get("view", "")
        if not view and str(fr.get("detected", "0")) == "1":
            for dd in range(1, 31):
                for j in (i - dd, i + dd):
                    nr = pose.get(j)
                    if nr and str(nr.get("detected", "0")) == "1" and nr.get("view"):
                        view = nr["view"]
                        break
                if view:
                    break
        if (str(fr.get("detected", "0")) == "1" and str(fr.get("face_stable", "1")) == "1"
                and view in ("front", "side")):
            drawn["face_frames"] += 1
            for k in range(0, 478, 8):
                x, y = fval(fr, f"lm{k}_x"), fval(fr, f"lm{k}_y")
                if x is not None and y is not None and 0 <= x <= 1 and 0 <= y <= 1:
                    cv2.circle(frame, (int(x * W), int(y * H)), 3, (255, 128, 0), -1)
        if str(hr.get("detected", "0")) == "1":
            for hi in range(2):
                if str(hr.get(f"hand{hi}_ok", "0")) != "1":
                    continue
                for j in range(21):
                    x, y = fval(hr, f"hand{hi}_lm{j}_x"), fval(hr, f"hand{hi}_lm{j}_y")
                    if x is not None and y is not None and 0 <= x <= 1 and 0 <= y <= 1:
                        cv2.circle(frame, (int(x * W), int(y * H)), 4, (255, 0, 0), -1)
                        drawn["hand_joints"] += 1
        if str(pr.get("detected", "0")) == "1":
            pts = {}
            is_completed = {}
            for idx, n in enumerate(POSE_NAMES):
                if str(pr.get(f"{n}_ok", "0")) != "1":
                    continue
                x, y = fval(pr, f"{n}_x"), fval(pr, f"{n}_y")
                if x is not None and y is not None and 0 <= x <= 1 and 0 <= y <= 1:
                    pts[idx] = (int(x * W), int(y * H))
                    is_completed[idx] = (str(pr.get(f"{n}_completed", "0")) == "1")
            for a_idx, b_idx in POSE_PAIRS:
                if a_idx in pts and b_idx in pts:
                    comp = is_completed.get(a_idx) or is_completed.get(b_idx)
                    cv2.line(frame, pts[a_idx], pts[b_idx],
                             ORANGE if comp else GREEN, 3)
                    if comp:
                        drawn["completed_bones"] += 1
                    else:
                        drawn["pose_bones"] += 1
            for idx, pt in pts.items():
                if idx < 11:
                    continue
                if is_completed.get(idx):
                    cv2.circle(frame, pt, 5, ORANGE, -1)
                    drawn["completed_joints"] += 1
                else:
                    cv2.circle(frame, pt, 5, RED, -1)
                    drawn["pose_joints"] += 1
        out.write(frame)
        i += 1
    out.release()
    cap.release()
    n_frames = int(subprocess.check_output(
        ["ffprobe", "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream=nb_frames", "-of", "csv=p=0", a.out]).strip())
    assert n_frames == i, f"overlay frame mismatch {n_frames} vs {i}"
    print({"frames": i, "overlay": os.path.basename(a.out), "drawn": drawn})

if __name__ == "__main__":
    main()
