#!/usr/bin/env python3
"""Phase 2 landmark harness — Pilot 1 (Daldri likeness).
MediaPipe Face Landmarker (Apache 2.0), IMAGE mode, reuse of the
established mocap-pipeline calling convention (mocap_pipeline.py):
  RunningMode.IMAGE, num_faces=1, output_face_blendshapes=True,
  min_face_detection_confidence=0.5, model face-mocap/face_landmarker.task.
Landmarks only — no FLAME/SMPL/BFM/DECA/EMOCA/MICA anywhere.
Reads the 3 photos read-only; writes JSON + annotated stills to
~/workspace/likeness-pilot1/landmarks/.
"""
import json, os, hashlib, math
import cv2
import mediapipe as mp
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision as mp_vision

PHOTOS = {
    "photo_1986": os.path.expanduser("~/workspace/user/files/1000181986_0_3rwg.jpg"),
    "photo_1985": os.path.expanduser("~/workspace/user/files/1000181985_1_qr70.jpg"),
    "photo_1984": os.path.expanduser("~/workspace/user/files/1000181984_2_5s3p.jpg"),
}
OUT = os.path.expanduser("~/workspace/likeness-pilot1/landmarks")
MODEL = os.path.expanduser("~/workspace/video-mocap/face-mocap/face_landmarker.task")

# MediaPipe Face Mesh canonical index groups (468-point mesh; 468-477 = iris).
# Glasses occlude eyes + brows in ALL 3 photos -> OCCLUDED / DOWN-WEIGHT.
OCCLUDED = {
    "left_eye_outline":  [33, 7, 163, 144, 145, 153, 154, 155, 133, 173, 157, 158, 159, 160, 161, 246],
    "right_eye_outline": [362, 382, 381, 380, 374, 373, 390, 249, 263, 466, 388, 387, 386, 385, 384, 398],
    "left_iris":  [468, 469, 470, 471, 472],
    "right_iris": [473, 474, 475, 476, 477],
    "left_brow":  [70, 63, 105, 66, 107, 55, 65, 52, 53, 46],
    "right_brow": [296, 334, 293, 300, 276, 283, 282, 295, 285, 336],
}

def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def main():
    os.makedirs(OUT, exist_ok=True)
    opts = mp_vision.FaceLandmarkerOptions(
        base_options=mp_python.BaseOptions(model_asset_path=MODEL),
        running_mode=mp_vision.RunningMode.IMAGE,
        num_faces=1,
        output_face_blendshapes=True,
        min_face_detection_confidence=0.5)
    results = {}
    with mp_vision.FaceLandmarker.create_from_options(opts) as lm:
        for name, path in PHOTOS.items():
            img_bgr = cv2.imread(path)
            assert img_bgr is not None, f"cannot read {path}"
            h, w = img_bgr.shape[:2]
            img = mp.Image(image_format=mp.ImageFormat.SRGB,
                           data=cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB))
            res = lm.detect(img)
            n_faces = len(res.face_landmarks)
            rec = {
                "photo": os.path.basename(path),
                "source_path": path,
                "sha256": sha256(path),
                "image_width_px": w, "image_height_px": h,
                "tool": "MediaPipe Face Landmarker (mediapipe "
                        + mp.__version__ + "), IMAGE mode, num_faces=1, "
                        "output_face_blendshapes=True, min_face_detection_confidence=0.5",
                "model_asset": MODEL,
                "faces_detected": n_faces,
                "landmarks": [], "blendshapes": {}, "face_bbox": None,
                "face_width_px": None,
            }
            if n_faces == 0:
                rec["status"] = "FAIL — no face detected; no landmarks filled in"
                print(f"{name}: FAIL no face")
            else:
                flm = res.face_landmarks[0]
                rec["status"] = "OK" if len(flm) == 478 else f"PARTIAL — {len(flm)} landmarks"
                rec["landmarks"] = [{"index": i, "x": round(l.x, 6), "y": round(l.y, 6),
                                     "z": round(l.z, 6)} for i, l in enumerate(flm)]
                if res.face_blendshapes:
                    rec["blendshapes"] = {c.category_name: round(c.score, 4)
                                          for c in res.face_blendshapes[0]}
                # bounding box from the 468 face points (excl. iris) in pixels
                xs = [l.x * w for l in flm[:468]]
                ys = [l.y * h for l in flm[:468]]
                rec["face_bbox"] = {"x_min_px": round(min(xs), 1), "x_max_px": round(max(xs), 1),
                                    "y_min_px": round(min(ys), 1), "y_max_px": round(max(ys), 1),
                                    "width_px": round(max(xs) - min(xs), 1),
                                    "height_px": round(max(ys) - min(ys), 1)}
                # face width = cheek-to-cheek (landmark 234 left cheek, 454 right cheek)
                rec["face_width_px"] = round(
                    math.hypot((flm[454].x - flm[234].x) * w,
                               (flm[454].y - flm[234].y) * h), 1)
                # annotated still: landmarks drawn on the photo
                ann = img_bgr.copy()
                for i, l in enumerate(flm):
                    px, py = int(l.x * w), int(l.y * h)
                    col = (0, 0, 255) if any(i in v for v in OCCLUDED.values()) else (0, 255, 0)
                    cv2.circle(ann, (px, py), 2, col, -1)
                cv2.imwrite(os.path.join(OUT, f"{name}_annotated.jpg"), ann)
                bs = rec["blendshapes"]
                print(f"{name}: {len(flm)} landmarks, faces={n_faces}, "
                      f"face_width={rec['face_width_px']}px bbox_w={rec['face_bbox']['width_px']}px, "
                      f"smileL={bs.get('mouthSmileLeft')} smileR={bs.get('mouthSmileRight')} "
                      f"jawOpen={bs.get('jawOpen')}")
            with open(os.path.join(OUT, f"{name}.json"), "w") as f:
                json.dump(rec, f, indent=2)
            results[name] = rec
    return results

if __name__ == "__main__":
    main()
