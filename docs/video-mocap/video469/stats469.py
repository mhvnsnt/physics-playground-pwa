#!/usr/bin/env python3
"""Stats for video 469 — counts, TRUE-frame blendshape maxima, jiggle proxy,
scene cuts from pts_time (NOT the showinfo n: counter), contact sheet.
Fixes the two known bugs from batch 465-468:
- csv_counts maxima 'frame' was a detected-row index; here the peak frame is
  the TRUE frame number from the CSV's own frame column.
- scene_cuts recorded showinfo counter n:; here cuts come from pts_time x fps.
Run with plain python3 (no venv needed). Usage: python3 stats469.py
Writes stats469.json + segments.json (cut frames only; labels added in finalize)."""
import csv, json, math, os, re, subprocess, sys

BASE = "/home/hatch/workspace/video-mocap"
FOLDER = os.path.join(BASE, "video469")
NUM = 469
FPS = 30.0
sys.path.insert(0, os.path.join(BASE, "batch-465-468"))
from stats_common import extract_frames

def run(cmd, timeout=600, cwd=None):
    return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, cwd=cwd)

def rows(name):
    p = os.path.join(FOLDER, name)
    if not os.path.exists(p):
        return []
    with open(p, newline="") as f:
        return list(csv.DictReader(f))

def main():
    pose = rows(f"v{NUM}_pose.csv"); face = rows(f"v{NUM}_face_mesh.csv")
    blend = rows(f"v{NUM}_face_blendshapes.csv"); eyes = rows(f"v{NUM}_eyes_lips.csv")
    hands = rows(f"v{NUM}_hands.csv"); body = rows(f"v{NUM}_body_params.csv")
    def det(rs):
        return sum(1 for r in rs if str(r.get("detected", "0")) == "1")
    hand_frames = sum(1 for r in hands if str(r.get("detected", "0")) == "1")
    hand_two = sum(1 for r in hands if str(r.get("n_hands", "0")) == "2")
    hand_one = hand_frames - hand_two
    seg = sum(1 for r in body if str(r.get("seg_detected", "0")) == "1")
    stats = {"frames": len(pose), "pose": det(pose), "face_mesh": det(face),
             "blendshapes": det(blend), "eyes_lips": det(eyes), "hands": hand_frames,
             "hands_one": hand_one, "hands_two": hand_two,
             "body_rows": len(body), "seg_detected": seg}
    keys = ["mouthPucker", "mouthFunnel", "jawOpen", "browInnerUp", "browDownLeft", "browDownRight",
            "eyeBlinkLeft", "eyeBlinkRight", "eyeLookUpLeft", "eyeLookUpRight", "mouthSmileLeft", "mouthSmileRight",
            "mouthFrownLeft", "mouthFrownRight", "cheekPuff", "noseSneerLeft", "noseSneerRight"]
    maxima = {}
    for k in keys:
        vals = []  # (true_frame, value) for detected rows only
        for r in blend:
            try:
                if r.get(k) not in (None, ""):
                    vals.append((int(r["frame"]), float(r[k])))
            except Exception:
                pass
        if vals:
            tf, mx = max(vals, key=lambda t: t[1])
            svals = sorted(v for _, v in vals)
            maxima[k] = {"max": round(mx, 4), "frame": tf, "median": round(svals[len(svals)//2], 4)}
    jiggle = {}
    for col in ["hip_width_mask_norm", "shoulder_width_mask_norm", "waist_width_mask_norm", "chest_width_mask_norm"]:
        vals = []
        for r in body:
            try:
                if r.get(col) not in (None, ""):
                    vals.append(float(r[col]))
            except Exception:
                pass
        if len(vals) >= 30:
            s = sorted(vals); med = s[len(s)//2]
            iqr = s[int(len(s)*0.75)] - s[int(len(s)*0.25)]
            mean = sum(vals)/len(vals)
            var = sum((x-mean)**2 for x in vals)/len(vals)
            jiggle[col] = {"n": len(vals), "median": round(med, 4), "iqr": round(iqr, 4),
                           "std": round(math.sqrt(var), 4),
                           "iqr_pct_of_median": round(100*iqr/med, 2) if med else None}
    # Scene cuts from pts_time (true source frames), threshold 0.35 as in batch 465-468.
    src = os.path.join(FOLDER, f"v{NUM}.mp4")
    cuts = []
    try:
        p = run(["ffmpeg", "-i", src, "-vf", "select='gt(scene,0.35)',showinfo", "-f", "null", "-"], timeout=600, cwd=FOLDER)
        logtxt = (p.stderr or "") + (p.stdout or "")
        for line in logtxt.splitlines():
            if "showinfo" in line:
                m = re.search(r"pts_time:\s*([\d.]+)", line)
                if m:
                    f = int(round(float(m.group(1)) * FPS))
                    if f > 0 and (not cuts or f != cuts[-1]):
                        cuts.append(f)
    except Exception as e:
        print("scene cuts failed:", e)
    doc = {"stats": stats, "maxima": maxima, "jiggle": jiggle, "cuts": cuts}
    json.dump(doc, open(os.path.join(FOLDER, "stats469.json"), "w"), indent=2)
    # segments.json skeleton with ids (labels filled in finalize after viewing boundary frames)
    bounds = [0] + cuts + [stats["frames"]]
    segs = []
    for i in range(len(bounds) - 1):
        segs.append({"id": i, "start_frame": bounds[i], "end_frame": bounds[i+1] - 1,
                     "start_s": round(bounds[i] / FPS, 3), "end_s": round((bounds[i+1] - 1) / FPS, 3),
                     "label": "TBD"})
    json.dump({"segments": segs, "cuts": cuts}, open(os.path.join(FOLDER, "segments.json"), "w"), indent=2)
    extract_frames(src, FOLDER, stats["frames"])
    json.dump(maxima, open(os.path.join(FOLDER, "maxima469_true.json"), "w"), indent=2)
    print(json.dumps(doc, indent=1))

if __name__ == "__main__":
    main()
