#!/usr/bin/env python3
"""Probe: does MediaPipe num_poses=2 at 0.3 confidence find a 2nd pose on 898?
Sample every 15th frame; report detections per frame + the 2nd pose's span/nose.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
PARENT = os.path.dirname(HERE)
sys.path.insert(0, PARENT)
sys.path.insert(0, HERE)
import cv2
import mediapipe as mp
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision as mp_vision
from mocap_pipeline import model_path

D = HERE
video_path = os.path.join(D, "v898_h264.mp4")
cap = cv2.VideoCapture(video_path)
fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
opts = mp_vision.PoseLandmarkerOptions(
    base_options=mp_python.BaseOptions(model_asset_path=model_path(D, "pose_landmarker.task")),
    running_mode=mp_vision.RunningMode.VIDEO, num_poses=2,
    min_pose_detection_confidence=0.3, min_tracking_confidence=0.3)
two = 0
n = 0
with mp_vision.PoseLandmarker.create_from_options(opts) as pose:
    i = 0
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        if i % 15 == 0:
            ts_ms = int(i / fps * 1000)
            mp_img = mp.Image(image_format=mp.ImageFormat.SRGB,
                              data=cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
            pr = pose.detect_for_video(mp_img, ts_ms)
            n += 1
            k = len(pr.pose_landmarks)
            if k == 2:
                two += 1
                spans = []
                noses = []
                for plm in pr.pose_landmarks:
                    ys = [lm.y for lm in plm]
                    spans.append(round(max(ys) - min(ys), 3))
                    noses.append((round(plm[0].x, 2), round(plm[0].y, 2)))
                print(f"f{i}: 2 poses spans={spans} noses={noses}")
            else:
                print(f"f{i}: {k} pose(s)")
        i += 1
cap.release()
print(f"sampled {n} frames, 2-pose frames: {two}")
