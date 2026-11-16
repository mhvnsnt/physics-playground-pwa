#!/usr/bin/env python3
"""Video 483 MULTI-POSE detection (Stage A): MediaPipe PoseLandmarker, num_poses=8.

Why 8: 6 women + male referee + headroom for an audience member behind the
ropes (visible in the background). Identity assignment is NOT done here —
this stage dumps RAW detections per frame so assignment can be tuned without
re-running MediaPipe. Stage B (assign483_multi.py) does the ID assignment,
referee/audience filtering, and per-person CSVs.

Source: v483_h264.mp4 (SHA e359afc645b2fdd8fdd320f265165b293d966aa5611010c756211cbec8c47d17,
945 frames, 30 fps, 1708x932). No re-download. Lead-only results untouched.
"""
import cv2, json, os, time
import numpy as np
import mediapipe as mp
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision as mp_vision

BASE = os.path.dirname(os.path.abspath(__file__))
VIDEO = os.path.join(BASE, "v483_h264.mp4")
OUT = os.path.join(BASE, "v483_pose_multi_raw.json")
POSE_TASK = "/home/hatch/workspace/video-mocap/pose_landmarker.task"
NUM_POSES = 8

def main():
    cap = cv2.VideoCapture(VIDEO)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    W = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)); H = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    print(f"video {W}x{H} fps={fps}", flush=True)
    opts = mp_vision.PoseLandmarkerOptions(
        base_options=mp_python.BaseOptions(model_asset_path=POSE_TASK),
        running_mode=mp_vision.RunningMode.VIDEO,
        num_poses=NUM_POSES,
        min_pose_detection_confidence=0.5,
        min_pose_presence_confidence=0.5,
        min_tracking_confidence=0.5)
    frames = []
    t0 = time.time()
    with mp_vision.PoseLandmarker.create_from_options(opts) as pose:
        i = 0
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            ts_ms = int(i / fps * 1000)
            mp_img = mp.Image(image_format=mp.ImageFormat.SRGB,
                              data=cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
            pr = pose.detect_for_video(mp_img, ts_ms)
            dets = []
            for di, plm in enumerate(pr.pose_landmarks):
                lm = [[round(p.x, 4), round(p.y, 4), round(p.z, 4),
                       round(getattr(p, "visibility", 1.0), 3)] for p in plm]
                xs = [p[0] for p in lm]; ys = [p[1] for p in lm]
                hx = (plm[23].x + plm[24].x) / 2; hy = (plm[23].y + plm[24].y) / 2
                sx = (plm[11].x + plm[12].x) / 2; sy = (plm[11].y + plm[12].y) / 2
                dets.append({
                    "det_index": di,
                    "landmarks": lm,
                    "hip_cx": round(hx, 4), "hip_cy": round(hy, 4),
                    "sh_cx": round(sx, 4), "sh_cy": round(sy, 4),
                    "nose_x": round(plm[0].x, 4), "nose_y": round(plm[0].y, 4),
                    "bbox_h": round(max(ys) - min(ys), 4),
                    "bbox_w": round(max(xs) - min(xs), 4),
                    "bbox_cx": round((max(xs) + min(xs)) / 2, 4),
                })
            frames.append({"frame": i, "t": round(i / fps, 3), "n": len(dets), "dets": dets})
            i += 1
            if i % 60 == 0:
                print(f"frame {i} n={len(dets)} elapsed={time.time()-t0:.0f}s", flush=True)
    cap.release()
    with open(OUT, "w") as f:
        json.dump({"video": "v483_h264.mp4", "frames": 945, "fps": fps,
                   "w": W, "h": H, "num_poses": NUM_POSES, "data": frames}, f)
    import collections
    cnt = collections.Counter(fr["n"] for fr in frames)
    print(f"DONE frames={i} elapsed={time.time()-t0:.0f}s counts={dict(sorted(cnt.items()))}", flush=True)
    print(f"wrote {OUT} {os.path.getsize(OUT)} bytes", flush=True)

if __name__ == "__main__":
    main()
