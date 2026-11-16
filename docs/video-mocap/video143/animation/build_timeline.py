#!/usr/bin/env python3
"""Build v143 face-animation timeline JSON from tracked blendshapes.
Source: ../v143_face_blendshapes.csv (457 rows, 30 fps) + ../v143_eyes_lips.csv (gaze).
Smoothing: 3-frame median filter on every blendshape channel. This removes
single-frame spikes only; it does not invent, interpolate, or fill values.
All 457 frames are detected=1 in the source, so no gaps to fill.
Gaze: derived per eye from iris-geometry columns in eyes_lips (gaze_dx/dy),
plus the eyeLook* blendshapes kept verbatim in the timeline.
Output: face_timeline.json
"""
import csv, json, os, statistics

SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BLEND = os.path.join(SRC, "v143_face_blendshapes.csv")
EYES = os.path.join(SRC, "v143_eyes_lips.csv")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "face_timeline.json")

def median3(vals):
    out = []
    for i, v in enumerate(vals):
        w = vals[max(0, i - 1):i + 2]
        out.append(round(statistics.median(w), 4))
    return out

blend_rows = list(csv.DictReader(open(BLEND)))
eye_rows = {int(r["frame"]): r for r in csv.DictReader(open(EYES))}
channels = [c for c in blend_rows[0] if c not in ("frame", "t", "detected")]  # 52 incl. _neutral (always 0.0)
smoothed = {}
for ch in channels:
    smoothed[ch] = median3([float(r[ch]) for r in blend_rows])

frames = []
for i, r in enumerate(blend_rows):
    f = int(r["frame"])
    e = eye_rows.get(f, {})
    frames.append({
        "frame": f,
        "time_s": round(float(r["t"]), 4),
        "detected": int(r["detected"]),
        "blendshapes": {ch: smoothed[ch][i] for ch in channels},
        "gaze": {
            "left": {"dx": float(e.get("gaze_dx_l", 0) or 0), "dy": float(e.get("gaze_dy_l", 0) or 0)},
            "right": {"dx": float(e.get("gaze_dx_r", 0) or 0), "dy": float(e.get("gaze_dy_r", 0) or 0)},
        },
        "eye_open": {"left": float(e.get("eye_open_l", 0) or 0), "right": float(e.get("eye_open_r", 0) or 0)},
    })

# Blink/closure episodes: eyeBlink > 0.5, contiguous ranges.
def episodes(col, thr=0.5):
    out, cur = [], None
    for r in blend_rows:
        f = int(r["frame"])
        if float(r[col]) > thr:
            cur = [f, f] if cur is None else [cur[0], f]
        elif cur:
            out.append(cur); cur = None
    if cur: out.append(cur)
    return out

data = {
    "tool": "video143 face bake",
    "source_video": "v143.mp4 (cristongue22, extreme head-and-shoulders close-up)",
    "source_csv": "v143_face_blendshapes.csv + v143_eyes_lips.csv",
    "frame_count": len(frames),
    "fps": 30,
    "duration_s": round(float(blend_rows[-1]["t"]) + 1 / 30, 4),
    "channels": channels,
    "channel_count": len(channels),
    "smoothing": "3-frame median filter on every blendshape channel; removes single-frame spikes only, no values invented, no gaps filled (all 457 frames detected=1)",
    "gaze_note": "gaze_dx/dy are 2D iris-geometry estimates from eyes_lips, not eye-tracker data",
    "tongue_note": "NO tongue channel exists in MediaPipe's 52 blendshapes or in this timeline. A model test will have a still tongue unless a tongue layer is authored separately.",
    "blink_episodes_eyeBlinkLeft_gt_0.5": episodes("eyeBlinkLeft"),
    "blink_episodes_eyeBlinkRight_gt_0.5": episodes("eyeBlinkRight"),
    "blink_caveat": "Long ranges (e.g. left 173-197) are sustained eye closure/squint, not single blinks; short ranges are blink-like.",
    "frames": frames,
}
json.dump(data, open(OUT, "w"), indent=1)
print(f"wrote {OUT}: {len(frames)} frames, {len(channels)} channels")
