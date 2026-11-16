#!/usr/bin/env python3
"""Video 483 YOLOv8-pose multi-person tracking (Stage A for the YOLO route).

Why YOLO: MediaPipe BlazePose was tested 4 ways (VIDEO/IMAGE, conf 0.5/0.3,
2x upscale, crops) and caps at 3-4 people/frame even in the easiest window
(f0-60, all six separated). YOLOv8-pose + ByteTrack is the standard
multi-person pose tracker for crowded scenes. Runs in the separate
yolo-venv (torch CPU + ultralytics) so the mocap venv is untouched.

COCO-17 keypoints: 0 nose, 1 l_eye, 2 r_eye, 3 l_ear, 4 r_ear, 5 l_shoulder,
6 r_shoulder, 7 l_elbow, 8 r_elbow, 9 l_wrist, 10 r_wrist, 11 l_hip, 12 r_hip,
13 l_knee, 14 r_knee, 15 l_ankle, 16 r_ankle. All coords normalised 0-1.

Usage: TEST=1 -> frames 0-60 only (decisive window). Full run: no env var.
Output: v483_pose_yolo_raw.json (raw per-frame detections with ByteTrack IDs).
Source: v483_h264.mp4 (SHA e359afc6...). No re-download. Lead-only untouched.
"""
import cv2, json, os, time
import numpy as np

BASE = os.path.dirname(os.path.abspath(__file__))
VIDEO = os.path.join(BASE, "v483_h264.mp4")
MODEL = os.path.join(BASE, "models", "yolov8n-pose.pt")
TEST = os.environ.get("TEST", "") == "1"
CONF = float(os.environ.get("CONF", "0.35"))
IMGSZ = int(os.environ.get("IMGSZ", "640"))

def main():
    from ultralytics import YOLO
    model = YOLO(MODEL)
    cap = cv2.VideoCapture(VIDEO)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    W = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)); H = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    end = 60 if TEST else 944
    print(f"video {W}x{H} fps={fps} conf={CONF} imgsz={IMGSZ} test={TEST}", flush=True)
    frames = []
    t0 = time.time()
    i = 0
    while True:
        ok, frame = cap.read()
        if not ok or i > end:
            break
        res = model.track(frame, persist=True, conf=CONF, imgsz=IMGSZ,
                          verbose=False, tracker="bytetrack.yaml")[0]
        dets = []
        if res.boxes is not None and len(res.boxes) > 0 and res.keypoints is not None:
            ids = res.boxes.id.cpu().numpy() if res.boxes.id is not None else [None] * len(res.boxes)
            bconf = res.boxes.conf.cpu().numpy()
            bxyxy = res.boxes.xyxy.cpu().numpy()
            kxy = res.keypoints.xy.cpu().numpy()      # pixels in original frame
            kconf = res.keypoints.conf.cpu().numpy()
            for j in range(len(res.boxes)):
                k = kxy[j]; kc = kconf[j]
                kx = k[:, 0] / W; ky = k[:, 1] / H
                hx = float((kx[11] + kx[12]) / 2); hy = float((ky[11] + ky[12]) / 2)
                sx = float((kx[5] + kx[6]) / 2); sy = float((ky[5] + ky[6]) / 2)
                x1, y1, x2, y2 = bxyxy[j]
                dets.append({
                    "track_id": int(ids[j]) if ids[j] is not None else -1,
                    "box_conf": round(float(bconf[j]), 3),
                    "box": [round(float(x1 / W), 4), round(float(y1 / H), 4),
                            round(float(x2 / W), 4), round(float(y2 / H), 4)],
                    "kpts": [[round(float(a), 4), round(float(b), 4), round(float(c), 3)]
                             for a, b, c in zip(kx, ky, kc)],
                    "hip_cx": round(hx, 4), "hip_cy": round(hy, 4),
                    "sh_cx": round(sx, 4), "sh_cy": round(sy, 4),
                    "nose_x": round(float(kx[0]), 4), "nose_y": round(float(ky[0]), 4),
                    "bbox_h": round(float((y2 - y1) / H), 4),
                    "bbox_w": round(float((x2 - x1) / W), 4),
                    "bbox_cx": round(float((x1 + x2) / 2 / W), 4),
                })
        frames.append({"frame": i, "t": round(i / fps, 3), "n": len(dets), "dets": dets})
        i += 1
        if i % 60 == 0:
            print(f"frame {i} n={len(dets)} elapsed={time.time()-t0:.0f}s", flush=True)
    cap.release()
    out = os.path.join(BASE, "v483_pose_yolo_raw_test.json" if TEST else "v483_pose_yolo_raw.json")
    with open(out, "w") as f:
        json.dump({"video": "v483_h264.mp4", "frames": len(frames), "fps": fps, "w": W, "h": H,
                   "model": "yolov8n-pose.pt", "conf": CONF, "imgsz": IMGSZ,
                   "tracker": "bytetrack", "data": frames}, f)
    import collections
    cnt = collections.Counter(fr["n"] for fr in frames)
    print(f"DONE frames={len(frames)} elapsed={time.time()-t0:.0f}s counts={dict(sorted(cnt.items()))}", flush=True)
    print(f"wrote {out} {os.path.getsize(out)} bytes", flush=True)

if __name__ == "__main__":
    main()
