#!/usr/bin/env python3
"""Phase 2 landmark harness — Pilot 1 (Daldri likeness).
MediaPipe Face Landmarker (Apache 2.0), IMAGE mode, reuse of the
established mocap-pipeline calling convention (mocap_pipeline.py):
  RunningMode.IMAGE, num_faces=1, output_face_blendshapes=True,
  min_face_detection_confidence=0.5, model face-mocap/face_landmarker.task.
Landmarks only — no FLAME/SMPL/BFM/DECA/EMOCA/MICA anywhere.
V2 (2026-11-08): Jay's 10 new no-glasses photos; the Facebook-post screenshot
1000182397_12_9aaa.jpg is EXCLUDED entirely (gallery UI, mirror selfie, low quality).
No glasses in any photo, so OCCLUDED is empty — nothing down-weighted on that basis.
Reads the 3 photos read-only; writes JSON + annotated stills to
~/workspace/likeness-pilot1/landmarks/.
"""
import json, os, hashlib, math
import cv2
import mediapipe as mp
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision as mp_vision

PHOTOS = {
    "photo_2412": os.path.expanduser("~/workspace/user/files/1000182412_3_up28.jpg"),
    "photo_2411": os.path.expanduser("~/workspace/user/files/1000182411_4_p0g6.jpg"),
    "photo_2410": os.path.expanduser("~/workspace/user/files/1000182410_5_mqlg.jpg"),
    "photo_2407": os.path.expanduser("~/workspace/user/files/1000182407_6_7r5z.jpg"),
    "photo_2406": os.path.expanduser("~/workspace/user/files/1000182406_7_6hal.jpg"),
    "photo_2409": os.path.expanduser("~/workspace/user/files/1000182409_8_zkii.jpg"),
    "photo_2408": os.path.expanduser("~/workspace/user/files/1000182408_9_gqfn.jpg"),
    "photo_2399": os.path.expanduser("~/workspace/user/files/1000182399_10_k1pa.jpg"),
    "photo_2403": os.path.expanduser("~/workspace/user/files/1000182403_11_sxb1.png"),
}
OUT = os.path.expanduser("~/workspace/likeness-pilot1/landmarks_v2")
MODEL = os.path.expanduser("~/workspace/video-mocap/face-mocap/face_landmarker.task")

# MediaPipe Face Mesh canonical index groups (468-point mesh; 468-477 = iris).
# Glasses occlude eyes + brows in ALL 3 photos -> OCCLUDED / DOWN-WEIGHT.
OCCLUDED = {}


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
