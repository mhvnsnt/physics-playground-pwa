#!/usr/bin/env python3
"""Step 1: run MediaPipe Face Landmarker (IMAGE mode) over all candidate
stills/frames, score each for the paint extraction, and save landmarks.

Candidates: source-hunt best stills + extracted frames in paint-source/frames/.
Scores: frontality (yaw/pitch from the face transformation matrix),
sharpness (Laplacian variance on the face crop), face size, mouth openness
(lip distance / face height), eyes-on-camera (iris centres near eye centres).
Run with the paint-source venv: ./venv-mp/bin/python run_facemesh.py
"""
import json, os, sys
import cv2
import numpy as np
import mediapipe as mp
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision

BASE = "/home/hatch/workspace/_honeybebou-newmodel-20261117/paint-source"
HUNT = "/home/hatch/workspace/_honeybebou-newmodel-20261117/source-hunt"
TASK = "/home/hatch/workspace/_adri-performance-20261108/track/face_landmarker.task"

CANDIDATES = [
    ("best_fb330", HUNT + "/best/exact_fb-ruff_f330.png", "exact"),
    ("best_ig156", HUNT + "/best/exact_ig-reel-smile_f156.png", "exact"),
    ("best_fb225", HUNT + "/best/exact_fb-ruff_f225.png", "exact"),
    ("best_igpull0", HUNT + "/best/exact_ig-reel-mouthpull_f000.png", "exact-pull"),
    ("fb_20", BASE + "/frames/fb_20.png", "exact"),
    ("fb_25", BASE + "/frames/fb_25.png", "exact"),
    ("fb_230", BASE + "/frames/fb_230.png", "exact"),
    ("fb_235", BASE + "/frames/fb_235.png", "exact"),
    ("fb_320", BASE + "/frames/fb_320.png", "exact"),
    ("fb_340", BASE + "/frames/fb_340.png", "exact"),
    ("ig_150", BASE + "/frames/ig_150.png", "exact"),
    ("ig_170", BASE + "/frames/ig_170.png", "exact"),
    ("ig_185", BASE + "/frames/ig_185.png", "exact"),
    ("ig_200", BASE + "/frames/ig_200.png", "exact"),
    ("ig_210", BASE + "/frames/ig_210.png", "exact"),
    ("orig_190", BASE + "/frames/orig_190.png", "exact"),
    ("orig_200", BASE + "/frames/orig_200.png", "exact"),
    ("orig_210", BASE + "/frames/orig_210.png", "exact"),
    ("var_face195", HUNT + "/best/variant_do-the-face_f195.png", "variant"),
    ("var_heart150", HUNT + "/best/variant_red-heart-nose_f150.png", "variant"),
]

def yaw_pitch(matrix):
    """Face transformation matrix is 4x4 row-major (rotation + translation).
    Extract yaw/pitch in degrees from the rotation part."""
    R = np.array(matrix, dtype=np.float64).reshape(4, 4)[:3, :3]
    # R = Ry(yaw) * Rx(pitch) * Rz(roll) (MediaPipe convention)
    pitch = np.degrees(np.arcsin(np.clip(-R[2, 0], -1, 1)))
    yaw = np.degrees(np.arctan2(R[1, 0], R[0, 0]))
    roll = np.degrees(np.arctan2(R[2, 1], R[2, 2]))
    return yaw, pitch, roll

def main():
    opts = vision.FaceLandmarkerOptions(
        base_options=mp_python.BaseOptions(model_asset_path=TASK),
        running_mode=vision.RunningMode.IMAGE,
        num_faces=1,
        output_face_blendshapes=False,
        output_facial_transformation_matrixes=True,
        min_face_detection_confidence=0.4,
        min_face_presence_confidence=0.4,
        min_tracking_confidence=0.4)
    out = []
    with vision.FaceLandmarker.create_from_options(opts) as fl:
        for name, path, kind in CANDIDATES:
            bgr = cv2.imread(path)
            if bgr is None:
                print(f"{name}: UNREADABLE {path}", flush=True)
                out.append({"name": name, "path": path, "kind": kind, "ok": False})
                continue
            h, w = bgr.shape[:2]
            rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
            img = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
            res = fl.detect(img)
            if not res.face_landmarks:
                print(f"{name}: NO FACE", flush=True)
                out.append({"name": name, "path": path, "kind": kind, "ok": False,
                            "w": w, "h": h})
                continue
            lm = res.face_landmarks[0]
            pts = np.array([[p.x * w, p.y * h] for p in lm], dtype=np.float64)
            # face bbox + size
            x0, y0 = pts.min(axis=0); x1, y1 = pts.max(axis=0)
            face_w, face_h = x1 - x0, y1 - y0
            # sharpness: Laplacian variance on the face crop (grayscale)
            gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
            cx0, cy0 = max(0, int(x0)), max(0, int(y0))
            cx1, cy1 = min(w, int(x1)), min(h, int(y1))
            crop = gray[cy0:cy1, cx0:cx1]
            lap_var = float(cv2.Laplacian(crop, cv2.CV_64F).var()) if crop.size else 0.0
            # frontality from the transformation matrix
            yaw = pitch = roll = None
            if res.facial_transformation_matrixes:
                yaw, pitch, roll = yaw_pitch(res.facial_transformation_matrixes[0])
            # mouth openness: upper lip 13 - lower lip 14, / face height
            mouth_open = float(np.linalg.norm(pts[13] - pts[14]) / max(face_h, 1))
            # eyes on camera: iris centres (468, 473) vs eye centres (approx
            # midpoint of eye corners 33/133 and 263/362)
            ec_r = (pts[33] + pts[133]) / 2
            ec_l = (pts[263] + pts[362]) / 2
            iris_r = pts[468]; iris_l = pts[473]
            eye_w = float(np.linalg.norm(pts[33] - pts[133]))
            gaze = float((np.linalg.norm(iris_r - ec_r) + np.linalg.norm(iris_l - ec_l)) / 2 / max(eye_w, 1))
            rec = {"name": name, "path": path, "kind": kind, "ok": True,
                   "w": w, "h": h, "face_w": float(face_w), "face_h": float(face_h),
                   "face_frac": float((face_w * face_h) / (w * h)),
                   "lap_var": lap_var, "yaw_deg": yaw, "pitch_deg": pitch,
                   "roll_deg": roll, "mouth_open": mouth_open, "gaze_off": gaze,
                   "landmarks": pts.tolist()}
            print(f"{name}: ok yaw={yaw if yaw is None else round(yaw,1)} pitch={pitch if pitch is None else round(pitch,1)} "
                  f"lap={lap_var:.0f} face_frac={rec['face_frac']:.2f} mouth={mouth_open:.3f} gaze={gaze:.3f}", flush=True)
            out.append(rec)
    json.dump(out, open(BASE + "/facemesh.json", "w"), indent=1)
    print("wrote", BASE + "/facemesh.json", len(out), "records")

if __name__ == "__main__":
    main()
