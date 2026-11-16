#!/usr/bin/env python3
"""Build-A-Bod custom — video 2509 frame scoring (neutral-frame selection).

Adapted from Pilot 1's landmarks_v2/run_landmarks_v2.py (same tool, same
calling convention): MediaPipe Face Landmarker (Apache 2.0), IMAGE mode,
num_faces=1, output_face_blendshapes=True, min_face_detection_confidence=0.5,
model face-mocap/face_landmarker.task. Reads the 60 sampled frames
(every 4th frame of v2509.mp4, 576x1024, 30fps) from fit/frames/.

Per frame it records: face detected?, 478 landmarks, all 52 blendshapes,
face bbox + cheek-to-cheek face width. Smile score = max(mouthSmileLeft,
mouthSmileRight). The identity average (next step) uses the least-smiling
frames only — the same rule Pilot 2 used on video 457 (clip median smile
0.75-0.81, fit used the neutral set only). No landmarks are invented:
frames with no detected face are recorded as FAIL and never averaged.
"""
import argparse
import json, math, os, re
import cv2
import mediapipe as mp
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision as mp_vision

FIT = os.path.expanduser("~/workspace/buildabod-custom/fit")
MODEL = os.path.expanduser("~/workspace/video-mocap/face-mocap/face_landmarker.task")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--frames", default=os.path.join(FIT, "frames"))
    ap.add_argument("--out", default=os.path.join(FIT, "frame_landmarks"))
    ap.add_argument("--offset", type=int, default=0,
                    help="add to the file's frame number to get the source frame")
    args = ap.parse_args()
    FRAMES, OUT = args.frames, args.out
    os.makedirs(OUT, exist_ok=True)
    files = sorted(os.listdir(FRAMES),
                   key=lambda f: int(re.search(r"frame_(\d+)\.jpg", f).group(1)))
    print(f"{len(files)} sampled frames from {FRAMES} (offset {args.offset})")
    opts = mp_vision.FaceLandmarkerOptions(
        base_options=mp_python.BaseOptions(model_asset_path=MODEL),
        running_mode=mp_vision.RunningMode.IMAGE,
        num_faces=1,
        output_face_blendshapes=True,
        min_face_detection_confidence=0.5)
    rows = []
    with mp_vision.FaceLandmarker.create_from_options(opts) as lm:
        for fn in files:
            src_frame = int(re.search(r"frame_(\d+)\.jpg", fn).group(1)) + args.offset
            path = os.path.join(FRAMES, fn)
            img_bgr = cv2.imread(path)
            h, w = img_bgr.shape[:2]
            img = mp.Image(image_format=mp.ImageFormat.SRGB,
                           data=cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB))
            res = lm.detect(img)
            n_faces = len(res.face_landmarks)
            rec = {"frame": src_frame, "file": fn,
                   "tool": "MediaPipe Face Landmarker (mediapipe "
                           + mp.__version__ + "), IMAGE mode, num_faces=1, "
                           "output_face_blendshapes=True, min_face_detection_confidence=0.5",
                   "model_asset": MODEL, "faces_detected": n_faces,
                   "landmarks": [], "blendshapes": {},
                   "face_width_px": None, "face_bbox": None}
            if n_faces == 0:
                rec["status"] = "FAIL — no face detected; no landmarks filled in"
                print(f"f{src_frame}: FAIL no face")
            else:
                flm = res.face_landmarks[0]
                rec["status"] = "OK" if len(flm) == 478 else f"PARTIAL — {len(flm)} landmarks"
                rec["landmarks"] = [{"index": i, "x": round(l.x, 6), "y": round(l.y, 6),
                                     "z": round(l.z, 6)} for i, l in enumerate(flm)]
                if res.face_blendshapes:
                    rec["blendshapes"] = {c.category_name: round(c.score, 4)
                                          for c in res.face_blendshapes[0]}
                xs = [l.x * w for l in flm[:468]]
                ys = [l.y * h for l in flm[:468]]
                rec["face_bbox"] = {"x_min_px": round(min(xs), 1), "x_max_px": round(max(xs), 1),
                                    "y_min_px": round(min(ys), 1), "y_max_px": round(max(ys), 1),
                                    "width_px": round(max(xs) - min(xs), 1),
                                    "height_px": round(max(ys) - min(ys), 1)}
                rec["face_width_px"] = round(
                    math.hypot((flm[454].x - flm[234].x) * w,
                               (flm[454].y - flm[234].y) * h), 1)
                bs = rec["blendshapes"]
                smile = max(bs.get("mouthSmileLeft", 0.0), bs.get("mouthSmileRight", 0.0))
                rec["smile"] = round(smile, 4)
                rec["jaw_open"] = bs.get("jawOpen")
                rows.append((src_frame, smile, bs.get("jawOpen"), rec["face_width_px"]))
                print(f"f{src_frame}: OK smile={smile:.3f} jawOpen={bs.get('jawOpen'):.3f} "
                      f"face_w={rec['face_width_px']}px")
            with open(os.path.join(OUT, f"frame_{src_frame}.json"), "w") as f:
                json.dump(rec, f, indent=2)
    rows.sort(key=lambda r: r[1])
    print("\nLeast-smiling frames (frame, smile, jawOpen, face_w_px):")
    for r in rows[:15]:
        print(f"  f{r[0]}: smile={r[1]:.4f} jawOpen={r[2]} face_w={r[3]}px")
    smiles = [r[1] for r in rows]
    import statistics
    print(f"\nface detected: {len(rows)}/{len(files)} sampled frames; "
          f"smile median={statistics.median(smiles):.3f} "
          f"mean={statistics.mean(smiles):.3f} min={min(smiles):.3f} max={max(smiles):.3f}")
    print(f"frames with smile<=0.05: {sum(1 for s in smiles if s <= 0.05)}; "
          f"<=0.10: {sum(1 for s in smiles if s <= 0.10)}; "
          f"<=0.15: {sum(1 for s in smiles if s <= 0.15)}; "
          f"<=0.32: {sum(1 for s in smiles if s <= 0.32)}")

if __name__ == "__main__":
    main()
