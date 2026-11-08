#!/usr/bin/env python3
"""Video 483 multi-person overlay renderer (fixed renderer).

Reads v483_pose_multi.csv (YOLO + stable assignment).
Rules (mocap_motion_validation skill + quality coordinator fixes):
  - SIX colours, one per woman (W1..W6), stable across the clip.
  - Draw ONLY keypoints with conf >= 0.5. Hide, never draw a guess.
  - Bone-length gate: hide a limb whose length deviates >50% from that
    person's median for that bone (medians from v483_multi_quality.json).
  - Temporal smoothing for DISPLAY ONLY (3-frame centred moving average,
    only across consecutive detected frames of the same person).
    Raw CSVs are never smoothed.
  - NO title bar. NO text labels. NO face points (nose/eyes/ears, indices
    0-4, are skipped — they land on the back of the head in back views and
    this clip has no face data). Bones are ADJACENT joints only (shoulder
    width, upper arms, forearms, torso sides, hip width, thighs, shins) —
    no cross-body bone, so no long straight line across the chest.
  - Referee is NOT drawn (he is not one of the six).
Stills at f0/210/450/690/900 + ffmpeg libx264 encode to
overlays/v483_overlay_multi.mp4.
"""
import csv, json, math, os, subprocess, sys
import cv2

BASE = os.path.dirname(os.path.abspath(__file__))
W, H = 1708, 932
KPT_NAMES = ["nose", "l_eye", "r_eye", "l_ear", "r_ear", "l_shoulder", "r_shoulder",
             "l_elbow", "r_elbow", "l_wrist", "r_wrist", "l_hip", "r_hip",
             "l_knee", "r_knee", "l_ankle", "r_ankle"]
BONES = [(5, 6), (5, 7), (7, 9), (6, 8), (8, 10), (5, 11), (6, 12), (11, 12),
         (11, 13), (13, 15), (12, 14), (14, 16)]
BONE_NAMES = {(5, 6): "shoulder_w", (5, 7): "upper_arm_L", (7, 9): "forearm_L",
              (6, 8): "upper_arm_R", (8, 10): "forearm_R", (5, 11): "torso_L",
              (6, 12): "torso_R", (11, 12): "hip_w", (11, 13): "thigh_L",
              (13, 15): "shin_L", (12, 14): "thigh_R", (14, 16): "shin_R"}
# BGR, six distinct colours: red, green, blue, cyan, magenta, yellow
COLOURS = {"W1": (0, 0, 255), "W2": (0, 255, 0), "W3": (255, 0, 0),
           "W4": (255, 255, 0), "W5": (255, 0, 255), "W6": (0, 215, 255)}
PERSONS = ["W1", "W2", "W3", "W4", "W5", "W6"]
STILLS = [0, 210, 450, 690, 900]

def load_csv():
    rows = {}
    with open(os.path.join(BASE, "v483_pose_multi.csv")) as f:
        for r in csv.DictReader(f):
            fi = int(r["frame"])
            rows.setdefault(fi, {})[r["person_id"]] = r
    return rows

def kpt(r, i):
    n = KPT_NAMES[i]
    return float(r[f"{n}_x"]) * W, float(r[f"{n}_y"]) * H, float(r[f"{n}_c"])

def main():
    rows = load_csv()
    with open(os.path.join(BASE, "v483_multi_quality.json")) as f:
        qual = json.load(f)
    med = {}
    for lab, q in qual.items():
        med[lab] = {b: v["median_px"] for b, v in q.get("bone_flags", {}).items()}
    # display smoothing: 3-frame centred mean over consecutive detected frames
    def smooth(frames, lab, fi, i):
        pts = []
        for f2 in (fi - 1, fi, fi + 1):
            r = rows.get(f2, {}).get(lab)
            if r and int(r["detected"]):
                pts.append(kpt(r, i))
        if len(pts) < 2:
            return kpt(rows[fi][lab], i) if lab in rows.get(fi, {}) else None
        x = sum(p[0] for p in pts) / len(pts)
        y = sum(p[1] for p in pts) / len(pts)
        return x, y, kpt(rows[fi][lab], i)[2]
    tmpdir = os.path.join(BASE, "multi_tmp")
    os.makedirs(tmpdir, exist_ok=True)
    os.makedirs(os.path.join(BASE, "overlays"), exist_ok=True)
    cap = cv2.VideoCapture(os.path.join(BASE, "v483_h264.mp4"))
    n = 0
    while True:
        ok, fr = cap.read()
        if not ok:
            break
        fi = n
        n += 1
        frame_rows = rows.get(fi, {})
        for lab in PERSONS:
            r = frame_rows.get(lab)
            if not r or not int(r["detected"]):
                continue
            col = COLOURS[lab]
            pts = {}
            for i in range(5, 17):  # body only (shoulders..ankles); NO face points
                # (nose/eyes/ears land on the back of the head in back views and
                # this clip has no face data — face only front/side, and the
                # pile-up is backs-to-camera, so no face points are drawn)
                x, y, c = kpt(r, i)
                if c >= 0.5:
                    s = smooth(rows, lab, fi, i)
                    pts[i] = (int(s[0]), int(s[1])) if s else (int(x), int(y))
            for a, b in BONES:
                if a in pts and b in pts:
                    bl = math.hypot(pts[a][0] - pts[b][0], pts[a][1] - pts[b][1])
                    m = med.get(lab, {}).get(BONE_NAMES.get((a, b)))
                    if m and (bl > 1.5 * m or bl < 0.5 * m):
                        continue  # bone-length gate: hide the limb
                    cv2.line(fr, pts[a], pts[b], col, 3)
            for i, p in pts.items():
                cv2.circle(fr, p, 6, col, -1)
            # NO text labels and NO title bar (overlay rules: distinct colour
            # per person is the identity; the colour key is in REPORT-MULTI.md)
        cv2.imwrite(os.path.join(tmpdir, f"f{n-1:04d}.png"), fr)
        if fi in STILLS:
            cv2.imwrite(os.path.join(BASE, "overlays", f"v483_multi_f{fi}.png"), fr)
        if n % 200 == 0:
            print(f"rendered {n}", flush=True)
    cap.release()
    print(f"rendered {n} frames", flush=True)
    out = os.path.join(BASE, "overlays", "v483_overlay_multi.mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", "30", "-i",
                    os.path.join(tmpdir, "f%04d.png"), "-c:v", "libx264",
                    "-pix_fmt", "yuv420p", "-crf", "20", out], check=True)
    print(f"wrote {out}", flush=True)

if __name__ == "__main__":
    main()
