#!/usr/bin/env python3
"""Decisive test on the EASIEST window (f0-60, group pose, all six separated).
Three methods, same 61 frames:
  A: conf=0.3 full frame
  B: conf=0.5, 2x upscale
  C: conf=0.5, two overlapping crops (left x0-0.60, right x0.45-1.0), num_poses=4 each,
     merged to full-frame coords, deduped by hip centre <0.05.
Prints per-method max/mean/distribution. A method must reach >=5 here to be viable.
"""
import collections
import cv2, os
import mediapipe as mp
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision as mp_vision

BASE = os.path.dirname(os.path.abspath(__file__))
VIDEO = os.path.join(BASE, "v483_h264.mp4")
POSE_TASK = "/home/hatch/workspace/video-mocap/pose_landmarker.task"
LO, HI = 0, 60

def landmarker(conf, nposes=8):
    opts = mp_vision.PoseLandmarkerOptions(
        base_options=mp_python.BaseOptions(model_asset_path=POSE_TASK),
        running_mode=mp_vision.RunningMode.VIDEO, num_poses=nposes,
        min_pose_detection_confidence=conf, min_pose_presence_confidence=conf,
        min_tracking_confidence=conf)
    return mp_vision.PoseLandmarker.create_from_options(opts)

def frames_window():
    cap = cv2.VideoCapture(VIDEO)
    out = []
    i = 0
    while True:
        ok, frame = cap.read()
        if not ok or i > HI:
            break
        if i >= LO:
            out.append((i, frame))
        i += 1
    cap.release()
    return out

def report(name, counts):
    dist = dict(sorted(collections.Counter(counts).items()))
    print(f"{name}: n={len(counts)} max={max(counts)} mean={sum(counts)/len(counts):.2f} dist={dist}", flush=True)

def main():
    fr = frames_window()
    print(f"loaded {len(fr)} frames", flush=True)
    # A: conf 0.3 full
    with landmarker(0.3) as pose:
        counts = []
        for i, frame in fr:
            mp_img = mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
            pr = pose.detect_for_video(mp_img, int(i / 30 * 1000))
            counts.append(len(pr.pose_landmarks))
        report("A conf=0.3 full", counts)
    # B: conf 0.5, 2x upscale
    with landmarker(0.5) as pose:
        counts = []
        for i, frame in fr:
            big = cv2.resize(frame, None, fx=2.0, fy=2.0, interpolation=cv2.INTER_LINEAR)
            mp_img = mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(big, cv2.COLOR_BGR2RGB))
            pr = pose.detect_for_video(mp_img, int(i / 30 * 1000))
            counts.append(len(pr.pose_landmarks))
        report("B conf=0.5 2x upscale", counts)
    # C: crops
    with landmarker(0.5, 4) as pose_l, landmarker(0.5, 4) as pose_r:
        counts = []
        for i, frame in fr:
            h, w = frame.shape[:2]
            crops = [(0.0, 0.60, pose_l), (0.45, 1.0, pose_r)]
            hips = []
            for x0n, x1n, lm in crops:
                x0, x1 = int(x0n * w), int(x1n * w)
                crop = frame[:, x0:x1]
                mp_img = mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(crop, cv2.COLOR_BGR2RGB))
                pr = lm.detect_for_video(mp_img, int(i / 30 * 1000))
                for plm in pr.pose_landmarks:
                    hx = (plm[23].x + plm[24].x) / 2
                    hy = (plm[23].y + plm[24].y) / 2
                    # crop-normalised x -> full-frame normalised x
                    fx = x0 / w + hx * (x1 - x0) / w
                    hips.append((fx, hy))
            # dedupe by hip centre < 0.05
            kept = []
            for hp in hips:
                if all((hp[0]-k[0])**2 + (hp[1]-k[1])**2 > 0.05**2 for k in kept):
                    kept.append(hp)
            counts.append(len(kept))
        report("C conf=0.5 crops merged", counts)

if __name__ == "__main__":
    main()
