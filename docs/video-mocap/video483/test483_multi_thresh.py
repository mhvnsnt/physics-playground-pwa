#!/usr/bin/env python3
"""Quick test: does lowering the pose thresholds recover more people?
Runs PoseLandmarker (num_poses=8) on two windows — f0-60 (group pose, all six
separated/upright, easiest) and f200-260 (Devil's Kiss pile-up, hardest) —
at detection/presence/tracking confidence 0.5 vs 0.3. Prints per-frame counts.
"""
import cv2, os, sys
import mediapipe as mp
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision as mp_vision

BASE = os.path.dirname(os.path.abspath(__file__))
VIDEO = os.path.join(BASE, "v483_h264.mp4")
POSE_TASK = "/home/hatch/workspace/video-mocap/pose_landmarker.task"
WINDOWS = [(0, 60), (200, 260)]

def run_window(lo, hi, conf):
    cap = cv2.VideoCapture(VIDEO)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    opts = mp_vision.PoseLandmarkerOptions(
        base_options=mp_python.BaseOptions(model_asset_path=POSE_TASK),
        running_mode=mp_vision.RunningMode.VIDEO, num_poses=8,
        min_pose_detection_confidence=conf, min_pose_presence_confidence=conf,
        min_tracking_confidence=conf)
    counts = []
    with mp_vision.PoseLandmarker.create_from_options(opts) as pose:
        i = 0
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            if lo <= i <= hi:
                ts_ms = int(i / fps * 1000)
                mp_img = mp.Image(image_format=mp.ImageFormat.SRGB,
                                  data=cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
                pr = pose.detect_for_video(mp_img, ts_ms)
                counts.append(len(pr.pose_landmarks))
            i += 1
            if i > hi:
                break
    cap.release()
    return counts

for conf in (0.5, 0.3):
    for lo, hi in WINDOWS:
        c = run_window(lo, hi, conf)
        import collections
        dist = dict(sorted(collections.Counter(c).items()))
        print(f"conf={conf} frames {lo}-{hi}: n={len(c)} max={max(c)} mean={sum(c)/len(c):.2f} dist={dist}", flush=True)
