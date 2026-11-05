#!/usr/bin/env python3
"""Full-landmark re-track (Lane 4 fix).

Fixes the bug in track.py: its output `keys` list omitted l_elbow/r_elbow/
l_wrist/r_wrist even though the tracker computed them, so every prior pose CSV
is spine/hips/legs only in effect (retarget.py's arm segment reads then fail
silently and arms key at rest). This script writes the SAME sampling
(every 2nd frame, ~15 fps) with elbow/wrist columns INCLUDED, to a NEW
*_full_pose.csv in retarget/full/ — originals untouched.
Usage: venv/bin/python track_full.py <mp4> [<mp4> ...]
"""
import cv2, csv, sys, math, os
import mediapipe as mp
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision as mp_vision

KEYS = ["frame", "t", "detected",
        "nose_x", "nose_y",
        "l_shoulder_x", "l_shoulder_y", "r_shoulder_x", "r_shoulder_y",
        "l_elbow_x", "l_elbow_y", "r_elbow_x", "r_elbow_y",
        "l_wrist_x", "l_wrist_y", "r_wrist_x", "r_wrist_y",
        "l_hip_x", "l_hip_y", "r_hip_x", "r_hip_y",
        "l_knee_x", "l_knee_y", "r_knee_x", "r_knee_y",
        "l_ankle_x", "l_ankle_y", "r_ankle_x", "r_ankle_y",
        "hip_cx", "hip_cy", "sh_cx", "sh_cy", "torso_lean_deg", "hip_width", "sh_hip_dy"]
LM = [("nose", 0), ("l_shoulder", 11), ("r_shoulder", 12), ("l_elbow", 13),
      ("r_elbow", 14), ("l_wrist", 15), ("r_wrist", 16), ("l_hip", 23),
      ("r_hip", 24), ("l_knee", 25), ("r_knee", 26), ("l_ankle", 27), ("r_ankle", 28)]

def run(path, out_csv, model):
    cap = cv2.VideoCapture(path)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    opts = mp_vision.PoseLandmarkerOptions(
        base_options=mp_python.BaseOptions(model_asset_path=model),
        running_mode=mp_vision.RunningMode.VIDEO, num_poses=1,
        min_pose_detection_confidence=0.5, min_tracking_confidence=0.5)
    rows = []
    with mp_vision.PoseLandmarker.create_from_options(opts) as lmker:
        i = 0
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            if i % 2 == 0:
                mp_img = mp.Image(image_format=mp.ImageFormat.SRGB,
                                  data=cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
                res = lmker.detect_for_video(mp_img, int(i / fps * 1000))
                r = {"frame": i, "t": round(i / fps, 3)}
                if res.pose_landmarks:
                    lm = res.pose_landmarks[0]
                    for name, idx in LM:
                        r[f"{name}_x"] = round(lm[idx].x, 4)
                        r[f"{name}_y"] = round(lm[idx].y, 4)
                    hx = (lm[23].x + lm[24].x) / 2; hy = (lm[23].y + lm[24].y) / 2
                    sx = (lm[11].x + lm[12].x) / 2; sy = (lm[11].y + lm[12].y) / 2
                    r["hip_cx"] = round(hx, 4); r["hip_cy"] = round(hy, 4)
                    r["sh_cx"] = round(sx, 4); r["sh_cy"] = round(sy, 4)
                    r["torso_lean_deg"] = round(math.degrees(math.atan2(sx - hx, sy - hy)), 1)
                    r["hip_width"] = round(abs(lm[23].x - lm[24].x), 4)
                    r["sh_hip_dy"] = round(sy - hy, 4)
                    r["detected"] = 1
                else:
                    r["detected"] = 0
                rows.append(r)
            i += 1
    cap.release()
    os.makedirs(os.path.dirname(out_csv), exist_ok=True)
    with open(out_csv, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=KEYS, extrasaction="ignore")
        w.writeheader(); w.writerows(rows)
    det = sum(1 for r in rows if r.get("detected") == 1)
    print(f"{path}: sampled={len(rows)} detected={det} ({det/max(len(rows),1)*100:.1f}%) fps_src={fps} -> {out_csv}", flush=True)
    return rows

if __name__ == "__main__":
    base = os.path.dirname(os.path.abspath(__file__))
    model = os.path.join(os.path.dirname(base), "pose_landmarker.task")
    outdir = os.path.join(base, "full")
    for p in sys.argv[1:]:
        stem = os.path.splitext(os.path.basename(p))[0].replace("-h264", "")
        run(p, os.path.join(outdir, stem + "_full_pose.csv"), model)
