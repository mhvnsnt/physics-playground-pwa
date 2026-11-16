#!/usr/bin/env python3
"""FETCH-VERIFY MediaPipe Hand Landmarker on real hook-take frames.
Runs google-ai-edge/mediapipe Hand Landmarker (Apache-2.0, v1.2.3 wheel +
hand_landmarker.task float16) on the rendered hook frames (frames_hook_r4,
540x960, the same take as the body) and cross-checks its index-finger
flexion against the hook solve's recorded curls (render_data_hook_r4.json).
Writes out/mediapipe_verify.json."""
import json, os, sys
import numpy as np
os.environ.setdefault("MEDIAPIPE_DISABLE_GPU", "1")
import mediapipe as mp
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision

FRAMES = "/home/hatch/workspace/_adri-hook-fix-20261116/frames_hook_r4"
RD = "/home/hatch/workspace/_adri-hook-fix-20261116/render_data_hook_r4.json"
OUT = "/home/hatch/workspace/_ceiling-100-20261116/build/w6-hands/out/mediapipe_verify.json"
os.makedirs(os.path.dirname(OUT), exist_ok=True)

rd = json.load(open(RD))
curls = {f["i"]: f["arm"]["curls"] for f in rd["frames"]}

base = mp_python.BaseOptions(model_asset_path="/home/hatch/workspace/_ceiling-100-20261116/build/w6-hands/hand_landmarker.task")
opts = vision.HandLandmarkerOptions(base_options=base, num_hands=2,
    min_hand_detection_confidence=0.3, min_hand_presence_confidence=0.3,
    min_tracking_confidence=0.3)
det = vision.HandLandmarker.create_from_options(opts)

def flexion(lm, a, b, c):
    # angle at b between a-b and c-b, flexion from straight (deg)
    v1 = np.array(lm[a]) - np.array(lm[b]); v2 = np.array(lm[c]) - np.array(lm[b])
    cos = np.clip(np.dot(v1, v2) / (np.linalg.norm(v1) * np.linalg.norm(v2)), -1, 1)
    return float(np.degrees(np.arccos(cos)))

rows = []
idxs = list(range(0, 391, 10)) + [210]
for i in sorted(set(idxs)):
    path = os.path.join(FRAMES, f"f{i:04d}.png")
    img = mp.Image.create_from_file(path)
    res = det.detect(img)
    hands = []
    if res.hand_landmarks:
        for h, lm in enumerate(res.hand_landmarks):
            pts = [[p.x, p.y, p.z] for p in lm]
            idx_flex = [flexion(pts, 5, 6, 7), flexion(pts, 6, 7, 8)]
            hands.append({"handedness": res.handedness[h][0].category_name,
                          "score": float(res.handedness[h][0].score),
                          "index_pip_deg": idx_flex[0], "index_dip_deg": idx_flex[1]})
    rec = curls[i]["index"]  # rad MCP/PIP/DIP
    rows.append({"frame": i, "n_hands": len(hands), "hands": hands,
                 "recorded_index_curls_rad": rec,
                 "recorded_index_pip_deg": float(np.degrees(rec[1])),
                 "recorded_index_dip_deg": float(np.degrees(rec[2]))})
    print(i, "hands:", len(hands), hands, "recorded PIP/DIP deg:",
          round(float(np.degrees(rec[1])), 1), round(float(np.degrees(rec[2])), 1))

detected = sum(1 for r in rows if r["n_hands"] > 0)
errs = []
for r in rows:
    if r["hands"]:
        # compare first detected hand's PIP/DIP flexion vs recorded (flexion from straight:
        # MediaPipe angle at joint is interior angle; flexion = 180 - interior)
        h = r["hands"][0]
        errs.append(abs((180 - h["index_pip_deg"]) - r["recorded_index_pip_deg"]))
        errs.append(abs((180 - h["index_dip_deg"]) - r["recorded_index_dip_deg"]))
summary = {"model": "hand_landmarker.task float16", "mediapipe": mp.__version__,
           "frames_sampled": len(rows), "frames_with_hand": detected,
           "detection_rate": detected / len(rows),
           "mean_abs_flexion_err_deg": float(np.mean(errs)) if errs else None,
           "rows": rows}
json.dump(summary, open(OUT, "w"), indent=1)
print("detection", detected, "/", len(rows), "mean|flex err| deg:", summary["mean_abs_flexion_err_deg"])
