#!/usr/bin/env python3
"""Test IMAGE mode (fresh detection every frame, no tracking lock-in) on f0-60.
VIDEO mode may be locking onto 1-3 people and never re-detecting the rest.
IMAGE mode + my own assignment replaces MediaPipe's internal tracking anyway.
"""
import collections
import cv2, os
import mediapipe as mp
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision as mp_vision

BASE = os.path.dirname(os.path.abspath(__file__))
VIDEO = os.path.join(BASE, "v483_h264.mp4")
POSE_TASK = "/home/hatch/workspace/video-mocap/pose_landmarker.task"

def main():
    cap = cv2.VideoCapture(VIDEO)
    frames = []
    i = 0
    while i <= 60:
        ok, frame = cap.read()
        if not ok:
            break
        frames.append((i, frame))
        i += 1
    cap.release()
    print(f"loaded {len(frames)} frames", flush=True)
    for conf in (0.5, 0.3):
        opts = mp_vision.PoseLandmarkerOptions(
            base_options=mp_python.BaseOptions(model_asset_path=POSE_TASK),
            running_mode=mp_vision.RunningMode.IMAGE, num_poses=8,
            min_pose_detection_confidence=conf, min_pose_presence_confidence=conf,
            min_tracking_confidence=conf)
        with mp_vision.PoseLandmarker.create_from_options(opts) as pose:
            counts = []
            for i, frame in frames:
                mp_img = mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
                pr = pose.detect(mp_img)
                counts.append(len(pr.pose_landmarks))
            dist = dict(sorted(collections.Counter(counts).items()))
            print(f"IMAGE conf={conf}: n={len(counts)} max={max(counts)} mean={sum(counts)/len(counts):.2f} dist={dist}", flush=True)

if __name__ == "__main__":
    main()
