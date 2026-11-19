#!/usr/bin/env python3
"""MediaPipe Pose Landmarker (heavy) over reel.mp4, VIDEO mode, every frame."""
import cv2, json, sys
import mediapipe as mp
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision

VIDEO = "/home/hatch/workspace/_glute-study-20261108/reel.mp4"
MODEL = "/home/hatch/workspace/_glute-study-20261108/pose_landmarker.task"
OUT = "/home/hatch/workspace/_glute-study-20261108/landmarks.json"

opts = vision.PoseLandmarkerOptions(
    base_options=mp_python.BaseOptions(model_asset_path=MODEL),
    running_mode=vision.RunningMode.VIDEO,
    num_poses=1,
    min_pose_detection_confidence=0.5,
    min_pose_presence_confidence=0.5,
    min_tracking_confidence=0.5,
    output_segmentation_masks=False,
)

import glob
files = sorted(glob.glob("/home/hatch/workspace/_glute-study-20261108/frames/f*.png"))
fps = 2997 / 100
n = len(files)
W, H = 1440, 2560
print(f"fps={fps} frames={n} {W}x{H} (PNG sequence; cv2 cannot decode AV1)", flush=True)

rows = []
with vision.PoseLandmarker.create_from_options(opts) as lm:
    idx = 0
    for fp in files:
        frame = cv2.imread(fp)
        if frame is None:
            rows.append({"frame": idx, "t": idx / fps})
            idx += 1
            continue
        # downscale to 720 wide for inference speed; coords are normalized anyway
        small = cv2.resize(frame, (720, 1280))
        rgb = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)
        img = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
        ts = int(round(idx / fps * 1000))
        res = lm.detect_for_video(img, ts)
        rec = {"frame": idx, "t": idx / fps}
        if res.pose_landmarks:
            lms = res.pose_landmarks[0]
            rec["landmarks"] = [
                {"x": p.x, "y": p.y, "z": p.z, "v": p.visibility} for p in lms
            ]
            if res.pose_world_landmarks:
                wl = res.pose_world_landmarks[0]
                rec["world"] = [{"x": p.x, "y": p.y, "z": p.z} for p in wl]
        rows.append(rec)
        idx += 1
        if idx % 30 == 0:
            print(f"{idx}/{n}", flush=True)
det = sum(1 for r in rows if "landmarks" in r)
print(f"detected {det}/{len(rows)}")
json.dump({"fps": fps, "width": W, "height": H, "frames": rows}, open(OUT, "w"))
print("wrote", OUT)
