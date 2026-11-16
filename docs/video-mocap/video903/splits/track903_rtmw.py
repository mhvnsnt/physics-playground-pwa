#!/usr/bin/env python3
"""RTMW (DWPose whole-body, 133 kpts) re-track of the 903 batting segments.

Why RTMW: the whole-file MediaPipe v3 track has NO usable body skeleton on
the batting swing (no hips/knees/ankles, arms nearly absent; l_elbow n=9,
r_wrist n=9 in the gate). RTMW/DWPose is the researched pick for thin
tracks (archive.org report §1: pip install rtmlib onnxruntime; compare
ok-rate + foot-bone CV side by side). Model: rtmlib Wholebody
mode='balanced' (YOLOX-m detector + RTMW-DW-X-L pose, 256x192, Apache 2.0,
weights auto-downloaded to ~/.cache/rtmlib/hub/checkpoints on first use).

Segments (PySceneDetect ContentDetector thr 27, min 15f, on v903_h264.mp4;
labels verified from mid-frame stills):
  B1 f0-108    batting, grey outfit (barefoot), "Dude forgot he's the cameraman"
  B2 f109-233  batting, black sports bra + grey shorts, "Send this to your teammate who skips practice"
  B3 f440-465  batting, grey outfit (26f insert)
  B4 f584-601  batting, black outfit (18f insert)
  B5 f767-806  batting, grey outfit (40f insert)
Men's talking-head bits are NOT tracked here at all (Jay's pick).

Outputs per segment, in splits/:
  v903_<seg>_pose.csv          MP33-format pose rows (RTMW body+feet mapped;
                               eye-in/out + mouth corners left blank — RTMW
                               face points are not MediaPipe eye landmarks)
  v903_<seg>_pose_rtmw_raw.json  all 133 RTMW kpts + scores per frame
  v903_<seg>_hands.csv        RTMW 21-pt hands (same order as MediaPipe)
  v903_<seg>_face_mesh.csv / _face_blendshapes.csv / _eyes_lips.csv /
  v903_<seg>_body_params.csv  sliced from the whole-file v3 run, re-indexed
                               to segment-local frames (face is turned away
                               in the batting clips; MediaPipe face data is
                               near-zero there and is kept as-is, not invented)
  v903_<seg>_rtmw_log.json    counts, timings, multi-detection frames
"""
import csv, json, math, os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.dirname(HERE)          # video903/
PARENT = os.path.dirname(D)        # video-mocap/
S = HERE                            # splits/
sys.path.insert(0, PARENT)

import cv2
import numpy as np

from tracklib_v2 import POSE_NAMES
from mocap_pipeline import write_csv, dist

VID = "903"
D = os.path.dirname(HERE)          # video903/
S = HERE                            # splits/
FPS = 30

SEGS = {
    "B1": (0, 108, "batting grey, 'Dude forgot he's the cameraman'"),
    "B2": (109, 233, "batting black, 'Send this to your teammate who skips practice'"),
    "B3": (440, 465, "batting grey insert"),
    "B4": (584, 601, "batting black insert"),
    "B5": (767, 806, "batting grey insert"),
}

# COCO-17 -> MediaPipe-33 (same as track898_rtmo.py)
COCO2MP = {0: 0, 1: 2, 2: 5, 3: 7, 4: 8, 5: 11, 6: 12, 7: 13, 8: 14,
           9: 15, 10: 16, 11: 23, 12: 24, 13: 25, 14: 26, 15: 27, 16: 28}
# RTMW feet (133-order) -> MediaPipe-33 foot joints
# RTMW: 17 l_big_toe, 18 l_small_toe, 19 l_heel, 20 r_big_toe, 21 r_small_toe, 22 r_heel
RTMW_FOOT2MP = {19: 29, 22: 30, 17: 31, 20: 32}
SCORE_THR = 0.3


def build_pose_row(i, t, kpts, scores, W, H):
    """MP33 pose row from one RTMW detection (kpts (133,2) px, scores (133,))."""
    prow = {"frame": i, "t": t, "detected": 1}
    mp = {}
    for ci, mi in COCO2MP.items():
        if scores[ci] >= SCORE_THR:
            mp[mi] = (kpts[ci][0] / W, kpts[ci][1] / H, float(scores[ci]))
    for ri, mi in RTMW_FOOT2MP.items():
        if scores[ri] >= SCORE_THR:
            mp[mi] = (kpts[ri][0] / W, kpts[ri][1] / H, float(scores[ri]))
    for mi, name in enumerate(POSE_NAMES):
        j = mp.get(mi)
        if j is None:
            continue
        x, y, s = j
        prow[f"{name}_x"] = round(x, 4)
        prow[f"{name}_y"] = round(y, 4)
        prow[f"{name}_z"] = 0.0
        prow[f"{name}_v"] = round(s, 3)
    lh, rh = mp.get(23), mp.get(24)
    ls, rs = mp.get(11), mp.get(12)
    if lh and rh:
        hx, hy = (lh[0] + rh[0]) / 2, (lh[1] + rh[1]) / 2
        prow["hip_cx"] = round(hx, 4)
        prow["hip_cy"] = round(hy, 4)
        prow["hip_width"] = round(abs(lh[0] - rh[0]), 4)
    if ls and rs:
        sx, sy = (ls[0] + rs[0]) / 2, (ls[1] + rs[1]) / 2
        prow["sh_cx"] = round(sx, 4)
        prow["sh_cy"] = round(sy, 4)
        prow["shoulder_width"] = round(abs(ls[0] - rs[0]), 4)
    if lh and rh and ls and rs:
        prow["torso_lean_deg"] = round(math.degrees(math.atan2(sx - hx, sy - hy)), 1)
        prow["sh_hip_dy"] = round(sy - hy, 4)
    return prow


def build_hand_row(i, t, kpts, scores, W, H):
    """RTMW hands -> MediaPipe-format hands row. RTMW hand order is the same
    21-point order as MediaPipe (wrist, thumb 1-4, index 5-8, middle 9-12,
    ring 13-16, pinky 17-20). 91-111 = subject's left hand, 112-132 = right."""
    hrow = {"frame": i, "t": t, "detected": 0, "n_hands": 0}
    hi = 0
    for base, label in ((91, "Left"), (112, "Right")):
        pts = [(kpts[base + j][0] / W, kpts[base + j][1] / H, float(scores[base + j]))
               for j in range(21)]
        vis = sum(1 for _, _, s in pts if s >= SCORE_THR)
        if vis < 8 or pts[0][2] < SCORE_THR:
            continue
        for j, (x, y, s) in enumerate(pts):
            hrow[f"hand{hi}_lm{j}_x"] = round(x, 4)
            hrow[f"hand{hi}_lm{j}_y"] = round(y, 4)
            hrow[f"hand{hi}_lm{j}_z"] = 0.0
        hrow[f"hand{hi}_label"] = label
        hi += 1
    hrow["n_hands"] = hi
    hrow["detected"] = 1 if hi else 0
    return hrow


def slice_csv(src, dst, f0, f1):
    """Slice whole-file CSV rows f0..f1 (global frames) -> local 0-based."""
    with open(src, newline="") as f:
        rows = list(csv.DictReader(f))
    out = []
    for r in rows:
        try:
            g = int(r["frame"])
        except (KeyError, ValueError):
            continue
        if f0 <= g <= f1:
            r = dict(r)
            r["frame"] = g - f0
            if "t" in r:
                r["t"] = round((g - f0) / FPS, 3)
            out.append(r)
    write_csv(dst, out)
    return len(out)


def main():
    from rtmlib import Wholebody
    t0 = time.time()
    wb = Wholebody(mode="balanced")
    print(f"Wholebody init: {time.time()-t0:.1f}s", flush=True)
    only = sys.argv[1:] or None
    segs = {k: v for k, v in SEGS.items() if only is None or k in only}
    whole = {
        "face_mesh": os.path.join(D, "v903_face_mesh.csv"),
        "face_blendshapes": os.path.join(D, "v903_face_blendshapes.csv"),
        "eyes_lips": os.path.join(D, "v903_eyes_lips.csv"),
        "hands_mp": os.path.join(D, "v903_hands.csv"),
        "body_params": os.path.join(D, "v903_body_params.csv"),
    }
    for seg, (f0, f1, label) in segs.items():
        video_path = os.path.join(S, f"v903_{seg}.mp4")
        cap = cv2.VideoCapture(video_path)
        W = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        H = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        assert n == f1 - f0 + 1, f"{seg}: {n} frames, expected {f1-f0+1}"
        pose_rows, hand_rows, raw = [], [], []
        log = {"segment": seg, "global_frames": [f0, f1], "label": label,
               "frames": n, "pose_source": "RTMW (rtmlib Wholebody balanced: "
               "YOLOX-m det + RTMW-DW-X-L 256x192, onnxruntime cpu)",
               "detected": 0, "multi_det": 0, "no_det": 0, "hands_frames": 0,
               "kpt_ge03_per_frame": []}
        ts = time.time()
        i = 0
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            kpts_all, scores_all = wb(frame)
            if len(kpts_all) == 0:
                log["no_det"] += 1
                pose_rows.append({"frame": i, "t": round(i / FPS, 3), "detected": 0})
                hand_rows.append({"frame": i, "t": round(i / FPS, 3), "detected": 0, "n_hands": 0})
                raw.append({"frame": i, "global_frame": f0 + i, "n": 0, "kpts": None})
                i += 1
                continue
            if len(kpts_all) > 1:
                log["multi_det"] += 1
            # single person expected; pick the detection with most kpts >= 0.3
            best = max(range(len(kpts_all)),
                       key=lambda d: int((np.asarray(scores_all[d]) >= SCORE_THR).sum()))
            k = np.asarray(kpts_all[best], dtype=float)
            s = np.asarray(scores_all[best], dtype=float)
            log["detected"] += 1
            log["kpt_ge03_per_frame"].append(int((s >= SCORE_THR).sum()))
            pose_rows.append(build_pose_row(i, round(i / FPS, 3), k, s, W, H))
            hr = build_hand_row(i, round(i / FPS, 3), k, s, W, H)
            if hr["detected"]:
                log["hands_frames"] += 1
            hand_rows.append(hr)
            raw.append({"frame": i, "global_frame": f0 + i, "n": len(kpts_all),
                        "kpts": [[round(float(x), 1), round(float(y), 1), round(float(sc), 3)]
                                 for (x, y), sc in zip(k, s)]})
            i += 1
            if i % 20 == 0:
                el = time.time() - ts
                print(f"{seg} {i}/{n} ({el:.0f}s, {el/i:.2f}s/f)", flush=True)
        cap.release()
        write_csv(os.path.join(S, f"v903_{seg}_pose.csv"), pose_rows)
        write_csv(os.path.join(S, f"v903_{seg}_hands.csv"), hand_rows)
        with open(os.path.join(S, f"v903_{seg}_pose_rtmw_raw.json"), "w") as f:
            json.dump({"video": f"v903_{seg}.mp4", "frames": n, "fps": FPS, "w": W, "h": H,
                       "global_frames": [f0, f1], "frames_data": raw}, f)
        # slice MediaPipe face / body-param CSVs from the whole-file run
        for kind, src in (("face_mesh", whole["face_mesh"]),
                          ("face_blendshapes", whole["face_blendshapes"]),
                          ("eyes_lips", whole["eyes_lips"]),
                          ("body_params", whole["body_params"])):
            cnt = slice_csv(src, os.path.join(S, f"v903_{seg}_{kind}.csv"), f0, f1)
            log[f"sliced_{kind}"] = cnt
        log["seconds"] = round(time.time() - ts, 1)
        log["sec_per_frame"] = round((time.time() - ts) / max(n, 1), 2)
        with open(os.path.join(S, f"v903_{seg}_rtmw_log.json"), "w") as f:
            json.dump(log, f, indent=1)
        print(f"{seg} DONE: detected {log['detected']}/{n}, multi {log['multi_det']}, "
              f"none {log['no_det']}, hands {log['hands_frames']}f, "
              f"{log['seconds']}s", flush=True)
    print("TRACK ALL DONE", flush=True)


if __name__ == "__main__":
    main()
