#!/usr/bin/env python3
"""Build corrected face timelines for the Adri 143 v2 videos.

V2-IMPROVED (face_timeline_v2.json):
  - Every channel = the tracked face_timeline.json values, UNCHANGED,
    except the two blink channels, which are conditioned (see below).
  - The amplitude fix (div2 keys keyed at 2x value, cap 2.0 instead of
    the v1 cap 1.0) lives in apply_face_timeline_v2.py, NOT here.

Blink conditioning (the v1 eyes twitched and never closed):
  The tracked eyeBlink signal sits on a high floor (median L 0.340, R
  0.111) for most of the clip because the subject looks DOWN with
  heavy lids (eyeLookDown median ~0.8, eye_open_l 0.08-0.20 the whole
  clip — her eyes are open-but-downcast, not shut). Keying that raw
  signal 2x pinned the lids ~2/3 closed for half the video, and the
  real blinks (fast rises of ~0.1-0.3 above the floor) barely read.
  Fix: detect blink EVENTS from fast rises of the tracked signal
  (prominence >= 0.08 over the preceding 10 frames) and render each
  event as a full closure profile (rise 2f, hold 2f, fall 3f = 7 source
  frames, so it always covers >= 2 rendered frames at the every-3rd
  sampling). Event TIMES are tracked (cross-checked against the
  eye_open dips in v143_eyes_lips.csv); the closure DEPTH is a mapping
  correction, same honesty class as the div2 amplitude fix. Everywhere
  else blink = 0 (eyes open; the downcast itself is carried by the
  tracked eyeLookDown keys, which are untouched).

O-FACE (face_timeline_oface.json) — AUTHORED variant:
  Same as v2, plus an authored O-face pose blended in over f300-330
  (smoothstep) and held to f456: eyes rolled back (eyeLookUp -> 0.9),
  heavy lids (blink -> 0.45), jaw open sustained (max(tracked, 0.95))
  with a slow authored sway (+/-0.06 at 1.5 Hz, "jaw open and moving"),
  mouth open not puckered (pucker x0.4, funnel -> 0.55, lowerDown ->
  0.6, upperUp -> 0.5), eyes not wide (eyeWide x0). All other channels
  stay tracked. Labelled AUTHORED in the file metadata, the report,
  and the video file name. Never presented as tracked motion.
"""
import json, math, statistics

SRC = "/home/hatch/workspace/video-mocap/video143/animation/face_timeline.json"
OUT_V2 = "/home/hatch/workspace/video-mocap/video143/animation/face_timeline_v2.json"
OUT_OFACE = "/home/hatch/workspace/video-mocap/video143/animation/face_timeline_oface.json"
REPORT = "/home/hatch/workspace/video-mocap/video143/animation/adri/v2diag/timeline_v2_report.json"

tl = json.load(open(SRC))
frames = tl["frames"]
N = len(frames)
assert N == 457, N

# ---------- blink event detection ----------
def rolling_median(v, win=31):
    h = win // 2
    return [statistics.median(v[max(0, i - h):min(len(v), i + h + 1)])
            for i in range(len(v))]

def blink_events(ch):
    v = [f["blendshapes"].get(ch, 0.0) for f in frames]
    base = rolling_median(v)
    fast = [x - b for x, b in zip(v, base)]
    # local maxima of fast with prominence >= 0.08 over preceding 10 frames
    cands = []
    for i in range(len(v)):
        if i < 3 or i > len(v) - 4:
            continue
        if fast[i] < 0.05:
            continue
        if fast[i] != max(fast[i - 3:i + 4]):
            continue
        prom = fast[i] - min(fast[max(0, i - 10):i + 1])
        if prom >= 0.08:
            cands.append((i, fast[i], prom))
    # merge candidates within 10 frames, keep the strongest
    merged = []
    for c in cands:
        if merged and c[0] - merged[-1][0] <= 10:
            if c[1] > merged[-1][1]:
                merged[-1] = c
        else:
            merged.append(c)
    # render each event as a 7-frame closure profile
    prof = [0.25, 0.60, 1.00, 1.00, 0.70, 0.40, 0.15]  # offsets -2..+4
    out = [0.0] * len(v)
    events = []
    for (p, fv, prom) in merged:
        strength = min(1.0, max(0.7, 0.7 + prom))
        for k, pv in enumerate(prof):
            idx = p - 2 + k
            if 0 <= idx < len(v):
                out[idx] = max(out[idx], pv * strength)
        events.append({"frame": int(frames[p]["frame"]), "peak_frame": int(p),
                       "raw_blink": round(v[p], 3), "fast": round(fv, 3),
                       "prominence": round(prom, 3), "strength": round(strength, 3)})
    return out, events

cond = {}
events = {}
for ch in ("eyeBlinkLeft", "eyeBlinkRight"):
    cond[ch], events[ch] = blink_events(ch)

# ---------- v2 timeline ----------
v2 = json.loads(json.dumps(tl))
v2["conditioning"] = {
    "blink": "event-based: fast-rise events from tracked eyeBlink "
             "(prominence>=0.08, 7-frame closure profile); "
             "times tracked, depth mapping-corrected; else 0. "
             "Downcast carried by tracked eyeLookDown.",
    "blink_events": events,
    "div2_amplitude_fix": "in apply_face_timeline_v2.py: div2 keys keyed "
                          "at 2x value, cap 2.0 (v1 capped at 1.0 = half the "
                          "Daz morph at best).",
}
for i, fr in enumerate(v2["frames"]):
    for ch in ("eyeBlinkLeft", "eyeBlinkRight"):
        fr["blendshapes"][ch] = round(cond[ch][i], 4)
json.dump(v2, open(OUT_V2, "w"), indent=1)

# ---------- O-face timeline (AUTHORED overlay on v2) ----------
def smoothstep(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)

oface = json.loads(json.dumps(v2))
oface["authored_variant"] = {
    "label": "AUTHORED O-face variant — eyes rolled back, jaw open and "
             "moving, orgasm face. NOT tracked motion.",
    "ramp_frames": [300, 330],
    "hold_to_frame": 456,
    "pose": {"eyeLookUp": 0.9, "blink_floor": 0.45, "jaw_floor": 0.95,
             "jaw_sway_amp": 0.06, "jaw_sway_hz": 1.5,
             "pucker_scale": 0.4, "funnel": 0.55, "lowerDown": 0.6,
             "upperUp": 0.5, "wide_scale": 0.0},
}
for i, fr in enumerate(oface["frames"]):
    f = fr["frame"]
    w = smoothstep(300, 330, f)
    if w <= 0:
        continue
    bs = fr["blendshapes"]
    sway = 0.06 * math.sin(2 * math.pi * 1.5 * (f - 300) / 30.0)
    bs["eyeLookUpLeft"] = max(bs.get("eyeLookUpLeft", 0), w * 0.9)
    bs["eyeLookUpRight"] = max(bs.get("eyeLookUpRight", 0), w * 0.9)
    bs["eyeBlinkLeft"] = max(bs.get("eyeBlinkLeft", 0), w * 0.45)
    bs["eyeBlinkRight"] = max(bs.get("eyeBlinkRight", 0), w * 0.45)
    bs["jawOpen"] = min(1.0, max(bs.get("jawOpen", 0), w * 0.95) + w * sway)
    bs["mouthPucker"] = bs.get("mouthPucker", 0) * (1 - w * 0.6)
    bs["mouthFunnel"] = max(bs.get("mouthFunnel", 0), w * 0.55)
    bs["mouthLowerDownLeft"] = max(bs.get("mouthLowerDownLeft", 0), w * 0.6)
    bs["mouthLowerDownRight"] = max(bs.get("mouthLowerDownRight", 0), w * 0.6)
    bs["mouthUpperUpLeft"] = max(bs.get("mouthUpperUpLeft", 0), w * 0.5)
    bs["mouthUpperUpRight"] = max(bs.get("mouthUpperUpRight", 0), w * 0.5)
    bs["eyeWideLeft"] = bs.get("eyeWideLeft", 0) * (1 - w)
    bs["eyeWideRight"] = bs.get("eyeWideRight", 0) * (1 - w)
json.dump(oface, open(OUT_OFACE, "w"), indent=1)

report = {"blink_events": events,
          "v2_file": OUT_V2, "oface_file": OUT_OFACE,
          "note": "v2: only blink channels conditioned; all other channels "
                  "are the tracked values. oface: AUTHORED overlay f300-456."}
json.dump(report, open(REPORT, "w"), indent=2)
print("blink events L:", [(e["frame"], e["strength"]) for e in events["eyeBlinkLeft"]])
print("blink events R:", [(e["frame"], e["strength"]) for e in events["eyeBlinkRight"]])
print("wrote", OUT_V2, "and", OUT_OFACE)
