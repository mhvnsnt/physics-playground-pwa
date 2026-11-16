#!/usr/bin/env python3
"""Whole-body track with RTMW (OpenMMLab, via rtmlib) + MediaPipe face/hands.

Why RTMW: MediaPipe Pose (v3 baseline) FAILS honestly on thin tracks
(898 carrier 0.306 / carried 0.152, 900 0.553, 902 0.056, 890 0.408,
894 0.406, 895 0.329, 507 0.569, 897 foot-bone CV only). The bar is never
lowered — the tracker has to get better. RTMW is the highest usable
whole-body tracker under a permissive licence that runs on this CPU-only
VM: 133 keypoints/person (17 body + 6 foot + 68 face + 42 hand), trained
on 14 datasets, RTMW-l 70.2 whole-body AP on COCO-WholeBody (first open
model over 70), foot AP 79.6%. Apache 2.0. rtmlib = pip-install wrapper,
pure Python + ONNX, no mmcv/mmdet build.

Modes (rtmlib 0.0.16 Wholebody.MODE, verified from installed source):
  performance = YOLOX-m det + RTMW-X-L pose 384x288 (the biggest, best)
  balanced    = YOLOX-m det + RTMW-X-L pose 256x192 (same weights, smaller)
  lightweight = YOLOX-tiny det + RTMW-L-M pose 256x192 (fastest)
Models auto-download from download.openmmlab.com on first use.

Architecture: RTMW replaces the BODY pose detector ONLY. MediaPipe
FaceLandmarker (468 mesh + 52 blendshapes), HandLandmarker and
ImageSegmenter stay — they feed face/hands/regions CSVs exactly as
before. The pose CSV gets RTMW body+feet+hands mapped onto the standard
33 MediaPipe joint names (WB133 -> MP33 table below); _z is 0.0 (RTMW
is 2D), _v is the RTMW keypoint score. Downstream stages (clean,
recover, regions, overlay, gate) then run UNCHANGED on the new CSVs —
same meters, same bars. stage_pose_recover is SKIPPED (it re-runs
MediaPipe pose and would corrupt the RTMW track); stage_recover (face
crop) is kept — it only anchors on the pose nose.

WB133 layout (COCO-WholeBody standard, verified empirically on frame 0
before the full run — see v<vid>_rtmw_layout_check.json):
  0-16 body (nose, l/r eye, l/r ear, l/r shoulder, l/r elbow, l/r wrist,
        l/r hip, l/r knee, l/r ankle)
  17-22 feet (l big toe, l small toe, l heel, r big toe, r small toe,
        r heel)
  23-90 face 68 (0-16 jawline, 17-21 l brow, 22-26 r brow, 27-35 nose,
        36-41 l eye, 42-47 r eye, 48-59 mouth outer, 60-67 mouth inner)
  91-111 left hand 21 (wrist, thumb x4, index x4, middle x4, ring x4,
        pinky x4); 112-132 right hand 21 (same order)
Identity (2-person): same rule as 898/483 — init = larger vertical
span; continuity = hip-midpoint (+ nose) nearest neighbour, swap
accepted only if cost_swap < 0.6 * cost_direct, every swap logged.
Face -> person only when the face-mesh nose tip (lm1) is within 0.15
normalised of that person's RTMW nose. Hand -> person only when the
hand wrist (lm0) is within 0.15 of that person's RTMW wrist.

Usage:
  venv/bin/python track_rtmw.py --vid 897 --mode performance
  venv/bin/python track_rtmw.py --vid 898 --persons 2 --mode performance
Outputs into video<vid>/rtmw/ (v3 files untouched): v<vid>_pose.csv
(+ face_mesh, face_blendshapes, eyes_lips, hands, body_params),
v<vid>_rtmw_track.json, v<vid>_pose_rtmw_raw.json.
NOTE (2026-11-08): the home disk quota is AT its edge and flaps — a
write can fail with Errno 122 even though df shows 47G free. So the
final outputs are written to /tmp FIRST (tmpfs, no quota), then copied
into OUT with retries; if the copy cannot finish, the /tmp copies are
kept and their path is printed — the compute is never lost to a quota
flap.
CHECKPOINTS (2026-11-08, after TWO runtime restarts killed tracks
mid-run with zero outputs — 902 lost at 330/450, 897 at 60/852, 898 at
60/334, plus /tmp wiped each time): every 30 frames the accumulated
rows are ALSO flushed to OUT/checkpoint/ (same filenames, home disk,
NOT /tmp — /tmp does not survive a restart). A killed run leaves a
usable snapshot there; copy checkpoint/* over OUT/ and run run_rtmw.py
on it. The flush is wrapped so it can NEVER kill the track: any error
is printed and tracking continues. No resume-from-checkpoint yet — the
snapshot is salvage, not auto-resume.
RESUME (2026-11-08, GPU move): --resume <checkpoint dir> loads the
checkpoint CSVs + raw + track JSON, restores rows/log/raw and the
per-person identity anchors from the last pose rows, seeks the video
to the checkpoint frame, and continues appending — never restarts
from frame 0. --device cuda runs RTMW on the GPU (onnxruntime-gpu);
--device cpu is the default and changes nothing locally.
"""
import argparse, json, math, os, shutil, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import csv

import cv2
import numpy as np

from tracklib_v2 import POSE_NAMES
from mocap_pipeline import (BLEND_KEYS, FPS, dist, mask_row_widths,
                            model_path, write_csv)

NOSE_GATE = 0.15
SWAP_RATIO = 0.6
# Score calibration (MEASURED 2026-11-07, rtmw_score_survey.py — NOT guessed):
# RTMW scores are raw SimCC max logits, not probabilities. Survey across
# 897 (headstand, body present), 902 (back view, face absent), 890
# (close-up, body partly out of frame): body joints that are really there
# score 2.2-6.4 (897: all 17 >= 2.0 on every sampled frame); genuinely
# hard/absent frames drop to 6-11/17 >= 2.0 (890 close-up, 902 f300).
# Face-68 scores do NOT separate present from absent (897 face med 1.3-2.1
# present vs 902 face med 1.5-2.9 absent) — but on 902 the face points
# land on the back of the head, geometrically coherent above the shoulders
# (better than v3 MediaPipe's nose-on-mid-back), so they stay on the same
# threshold with the caveat recorded, not silently dropped.
# _v is informational only (clean/gate never read it — ok comes from jump /
# bone / mask / out-of-frame checks); mapped so threshold reads 0.25 and a
# confident joint reads 1.0.
SCORE_THR = 2.0    # keypoint counted as present (raw SimCC score)
KPT_MIN = 2.0      # keypoint counted as visible (identity + params)
DET_MIN_KPTS = 4   # a detection needs >=4 visible body kpts to be kept
CHECKPOINT_EVERY = 30  # frames between checkpoint flushes to OUT/checkpoint/


def write_checkpoint(OUT, VID, args, persons, rows, log, raw, i, fps, W, H, t0, start_frame=0, t_loop=None):
    """Flush accumulated rows to OUT/checkpoint/ (home disk, survives a
    restart). Same filenames as the final outputs, so a killed run is
    salvageable by copying checkpoint/* over OUT/. Never raises — any
    error is printed and the caller keeps tracking."""
    try:
        ck = os.path.join(OUT, "checkpoint")
        os.makedirs(ck, exist_ok=True)
        for p in persons:
            suffix = "" if args.persons == 1 else f"_{p}"
            write_csv(os.path.join(ck, f"v{VID}_pose{suffix}.csv"), rows[p]["pose"])
            write_csv(os.path.join(ck, f"v{VID}_face_mesh{suffix}.csv"), rows[p]["face"])
            write_csv(os.path.join(ck, f"v{VID}_face_blendshapes{suffix}.csv"), rows[p]["blend"])
            write_csv(os.path.join(ck, f"v{VID}_eyes_lips{suffix}.csv"), rows[p]["eyes"])
            write_csv(os.path.join(ck, f"v{VID}_hands{suffix}.csv"), rows[p]["hands"])
            write_csv(os.path.join(ck, f"v{VID}_body_params{suffix}.csv"), rows[p]["params"])
        cklog = dict(log)
        cklog["frames"] = i
        cklog["elapsed_s"] = round(time.time() - t0, 1)
        # On a resumed run the rate is over NEW frames only (dividing by
        # total frames would understate it); t_loop starts when the loop
        # starts, after model load.
        if start_frame and t_loop is not None:
            cklog["s_per_frame"] = round((time.time() - t_loop) / max(i - start_frame, 1), 3)
        else:
            cklog["s_per_frame"] = round((time.time() - t0) / max(i, 1), 3)
        cklog["checkpoint"] = True
        with open(os.path.join(ck, f"v{VID}_rtmw_track.json"), "w") as f:
            json.dump(cklog, f, indent=1)
        with open(os.path.join(ck, f"v{VID}_pose_rtmw_raw.json"), "w") as f:
            json.dump({"video": f"v{VID}.mp4", "frames": i, "fps": fps, "w": W, "h": H,
                       "mode": args.mode, "frames_data": raw}, f)
        print(f"checkpoint frame {i} -> {ck}", flush=True)
    except Exception as e:
        print(f"checkpoint frame {i} FAILED (tracking continues): {e}", flush=True)


def load_checkpoint(ckdir, VID, persons):
    """Load a checkpoint snapshot (OUT/checkpoint/) for --resume.
    Returns (rows, log, raw, start_frame). Fails LOUDLY (raises) if
    anything is missing or the per-person CSV row counts disagree —
    a resume must never silently restart from frame 0 or append onto
    a short snapshot. Rows come back as DictReader dicts (strings);
    write_csv writes them back verbatim, and new rows append after."""
    import csv as _csv
    key2file = {"pose": "pose", "face": "face_mesh", "blend": "face_blendshapes",
                "eyes": "eyes_lips", "hands": "hands", "params": "body_params"}
    if not os.path.isdir(ckdir):
        raise FileNotFoundError(f"--resume dir not found: {ckdir}")
    track_p = os.path.join(ckdir, f"v{VID}_rtmw_track.json")
    raw_p = os.path.join(ckdir, f"v{VID}_pose_rtmw_raw.json")
    if not os.path.exists(track_p):
        raise FileNotFoundError(f"--resume: no track JSON in {ckdir}")
    if not os.path.exists(raw_p):
        raise FileNotFoundError(f"--resume: no raw JSON in {ckdir}")
    with open(track_p) as f:
        log = json.load(f)
    with open(raw_p) as f:
        raw = json.load(f)["frames_data"]
    rows = {}
    start_frame = None
    for p in persons:
        suffix = "" if len(persons) == 1 else f"_{p}"
        rows[p] = {}
        for key, fname in key2file.items():
            fp = os.path.join(ckdir, f"v{VID}_{fname}{suffix}.csv")
            if not os.path.exists(fp):
                raise FileNotFoundError(f"--resume: missing {fp}")
            with open(fp, newline="") as f:
                rows[p][key] = list(_csv.DictReader(f))
        n = len(rows[p]["pose"])
        for key in key2file:
            if len(rows[p][key]) != n:
                raise ValueError(f"--resume: {p} {key} has "
                                 f"{len(rows[p][key])} rows, pose has {n}")
        if start_frame is None:
            start_frame = n
        elif n != start_frame:
            raise ValueError(f"--resume: {p} has {n} rows, expected "
                             f"{start_frame}")
    if log.get("frames") != start_frame:
        print(f"--resume: track JSON says frames={log.get('frames')} but "
              f"pose CSVs have {start_frame} rows; using CSV count",
              flush=True)
    if len(raw) != start_frame:
        print(f"--resume: raw JSON has {len(raw)} frames, CSVs have "
              f"{start_frame}; truncating raw to CSV count", flush=True)
        raw = raw[:start_frame]
    print(f"--resume: loaded checkpoint {ckdir}: {start_frame} frames, "
          f"persons={persons}", flush=True)
    return rows, log, raw, start_frame


def norm_v(s):
    return round(min(1.0, max(0.0, (s - 1.0) / 4.0)), 3)

# WB133 index -> MediaPipe-33 index
WB2MP = {
    0: 0,    # nose
    1: 2,    # l_eye
    2: 5,    # r_eye
    3: 7,    # l_ear
    4: 8,    # r_ear
    5: 11,   # l_shoulder
    6: 12,   # r_shoulder
    7: 13,   # l_elbow
    8: 14,   # r_elbow
    9: 15,   # l_wrist
    10: 16,  # r_wrist
    11: 23,  # l_hip
    12: 24,  # r_hip
    13: 25,  # l_knee
    14: 26,  # r_knee
    15: 27,  # l_ankle
    16: 28,  # r_ankle
    19: 29,  # l_heel
    22: 30,  # r_heel
    17: 31,  # l_foot (big toe)
    20: 32,  # r_foot (big toe)
    # face 68: WB 23 + face_idx
    23 + 39: 1,   # l_eye_in  (face 39)
    23 + 36: 3,   # l_eye_out (face 36)
    23 + 42: 4,   # r_eye_in  (face 42)
    23 + 45: 6,   # r_eye_out (face 45)
    23 + 48: 9,   # l_mouth   (face 48)
    23 + 54: 10,  # r_mouth   (face 54)
    # hands: L 91-111, R 112-132 (wrist, thumb tip, index tip, pinky tip)
    111: 17,  # l_pinky tip
    132: 18,  # r_pinky tip
    99: 19,   # l_index tip
    120: 20,  # r_index tip
    95: 21,   # l_thumb tip
    116: 22,  # r_thumb tip
}
MP2WB = {v: k for k, v in WB2MP.items()}
# COCO body indices (for detection filtering / identity anchors)
WB_BODY = list(range(0, 17))
WB_NOSE, WB_L_WRIST, WB_R_WRIST = 0, 9, 10


def mp_joint(kpts, mp_idx):
    """(x, y, score) for a MediaPipe joint from WB133 kpts, or None."""
    wi = MP2WB.get(mp_idx)
    if wi is None:
        return None
    x, y, s = kpts[wi]
    if s < SCORE_THR:
        return None
    return (x, y, s)


def centre_of(kpts, wb_idxs):
    pts = [(kpts[j][0], kpts[j][1]) for j in wb_idxs if kpts[j][2] >= KPT_MIN]
    if not pts:
        pts = [(kpts[j][0], kpts[j][1]) for j in wb_idxs]
    if not pts:
        return None
    return (float(np.mean([p[0] for p in pts])),
            float(np.mean([p[1] for p in pts])))


def build_pose_row(i, t, kpts, mask, W, H):
    prow = {"frame": i, "t": t, "detected": 1 if kpts else 0}
    if kpts:
        for mp_idx, name in enumerate(POSE_NAMES):
            j = mp_joint(kpts, mp_idx)
            if j is None:
                continue
            x, y, s = j
            prow[f"{name}_x"] = round(x, 4)
            prow[f"{name}_y"] = round(y, 4)
            prow[f"{name}_z"] = 0.0
            prow[f"{name}_v"] = norm_v(s)
        lh = mp_joint(kpts, 23)
        rh = mp_joint(kpts, 24)
        ls = mp_joint(kpts, 11)
        rs = mp_joint(kpts, 12)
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
        if mask is not None and mask.ndim == 3:
            mask = mask[:, :, 0]
        for mp_idx, name in enumerate(POSE_NAMES):
            j = mp_joint(kpts, mp_idx)
            if j is None:
                continue
            x, y, s = j
            if mask is not None and -0.02 <= x <= 1.02 and -0.02 <= y <= 1.02:
                px = min(W - 1, max(0, int(x * W)))
                py = min(H - 1, max(0, int(y * H)))
                prow[f"{name}_mask"] = 1 if bool(mask[py, px]) else 0
            elif mask is not None:
                prow[f"{name}_mask"] = 0
            else:
                prow[f"{name}_mask"] = ""
    return prow


def build_face_rows(i, t, flm, blend_cats):
    frow = {"frame": i, "t": t, "detected": 1 if flm else 0}
    if flm:
        for idx, lm in enumerate(flm):
            frow[f"lm{idx}_x"] = round(lm.x, 4)
            frow[f"lm{idx}_y"] = round(lm.y, 4)
            frow[f"lm{idx}_z"] = round(lm.z, 4)
    brow = {"frame": i, "t": t, "detected": 1 if blend_cats else 0}
    if blend_cats:
        for c in blend_cats:
            brow[c.category_name] = round(c.score, 4)
    erow = {"frame": i, "t": t, "detected": 1 if flm else 0}
    if flm:
        def P(idx):
            return (flm[idx].x, flm[idx].y)
        l_eye_w = dist(P(33), P(133))
        r_eye_w = dist(P(263), P(362))
        l_c = ((P(33)[0] + P(133)[0]) / 2, (P(33)[1] + P(133)[1]) / 2)
        r_c = ((P(263)[0] + P(362)[0]) / 2, (P(263)[1] + P(362)[1]) / 2)
        if len(flm) >= 478:
            l_iris = (sum(flm[k].x for k in range(468, 473)) / 5,
                      sum(flm[k].y for k in range(468, 473)) / 5)
            r_iris = (sum(flm[k].x for k in range(473, 478)) / 5,
                      sum(flm[k].y for k in range(473, 478)) / 5)
        else:
            l_iris, r_iris = l_c, r_c
        mw = dist(P(61), P(291))
        mh = dist(P(13), P(14))
        erow.update({
            "eye_open_l": round(dist(P(159), P(145)) / l_eye_w, 4) if l_eye_w else "",
            "eye_open_r": round(dist(P(386), P(374)) / r_eye_w, 4) if r_eye_w else "",
            "gaze_dx_l": round((l_iris[0] - l_c[0]) / l_eye_w, 4) if l_eye_w else "",
            "gaze_dy_l": round((l_iris[1] - l_c[1]) / l_eye_w, 4) if l_eye_w else "",
            "gaze_dx_r": round((r_iris[0] - r_c[0]) / r_eye_w, 4) if r_eye_w else "",
            "gaze_dy_r": round((r_iris[1] - r_c[1]) / r_eye_w, 4) if r_eye_w else "",
            "brow_eye_dist_l": round(dist(P(52), P(159)), 4),
            "brow_eye_dist_r": round(dist(P(282), P(386)), 4),
            "jaw_open": round(mh, 4), "mouth_width": round(mw, 4),
            "mouth_open_ratio": round(mh / mw, 4) if mw else "",
            "smile_l": round(P(61)[1] - (P(13)[1] + P(14)[1]) / 2, 4),
            "smile_r": round(P(291)[1] - (P(13)[1] + P(14)[1]) / 2, 4),
            "lip_pucker_ratio": round(mw / mh, 3) if mh else "",
        })
        if blend_cats:
            dd = {c.category_name: round(c.score, 4) for c in blend_cats}
            for k in BLEND_KEYS:
                erow[k] = dd.get(k, "")
    return frow, brow, erow


def build_hand_row(i, t, hands):
    hrow = {"frame": i, "t": t, "detected": 1 if hands else 0,
            "n_hands": len(hands)}
    for hi, (hl, label) in enumerate(hands):
        for j, lm in enumerate(hl):
            hrow[f"hand{hi}_lm{j}_x"] = round(lm.x, 4)
            hrow[f"hand{hi}_lm{j}_y"] = round(lm.y, 4)
            hrow[f"hand{hi}_lm{j}_z"] = round(lm.z, 4)
        hrow[f"hand{hi}_label"] = label
    return hrow


def build_param_row(i, t, kpts, mask, W, H):
    prow2 = {"frame": i, "t": t, "pose_detected": 1 if kpts else 0,
             "seg_detected": 1 if mask is not None and mask.sum() > 1000 else 0,
             "frame_w_px": W, "frame_h_px": H}
    def Y(mp_idx):
        j = mp_joint(kpts, mp_idx) if kpts else None
        return int(j[1] * H) if j else None
    def X(mp_idx):
        j = mp_joint(kpts, mp_idx) if kpts else None
        return int(j[0] * W) if j else None
    def V(mp_idx):
        j = mp_joint(kpts, mp_idx) if kpts else None
        return j[2] if j else 0
    if kpts:
        ls, rs = mp_joint(kpts, 11), mp_joint(kpts, 12)
        lh, rh = mp_joint(kpts, 23), mp_joint(kpts, 24)
        if ls and rs:
            prow2["shoulder_width_pose_norm"] = round(abs(ls[0] - rs[0]), 4)
        if lh and rh:
            prow2["hip_width_pose_norm"] = round(abs(lh[0] - rh[0]), 4)
            prow2["hip_cx"] = round((lh[0] + rh[0]) / 2, 4)
            prow2["hip_cy"] = round((lh[1] + rh[1]) / 2, 4)
    if mask is not None and prow2["seg_detected"]:
        ys = {}
        if kpts and V(11) >= 0.5 and V(12) >= 0.5:
            ys["shoulder"] = (Y(11) + Y(12)) // 2
        if kpts and V(23) >= 0.5 and V(24) >= 0.5:
            ys["hip"] = (Y(23) + Y(24)) // 2
        if "shoulder" in ys and "hip" in ys:
            ys["chest"] = (ys["shoulder"] + ys["hip"]) // 2
            ys["waist"] = ys["shoulder"] + int(0.66 * (ys["hip"] - ys["shoulder"]))
        if "hip" in ys and kpts and V(25) >= 0.5 and V(26) >= 0.5:
            ky = (Y(25) + Y(26)) // 2
            ys["thigh"] = ys["hip"] + int(0.3 * (ky - ys["hip"]))
        if kpts and V(25) >= 0.5 and V(26) >= 0.5 and V(27) >= 0.5 and V(28) >= 0.5:
            ky = (Y(25) + Y(26)) // 2
            ay = (Y(27) + Y(28)) // 2
            ys["calf"] = ky + (ay - ky) // 2
        for name, y_px in ys.items():
            w_px, intervals = mask_row_widths(mask, y_px)
            if w_px is not None:
                prow2[f"{name}_width_mask_px"] = w_px
                prow2[f"{name}_width_mask_norm"] = round(w_px / W, 4)
                prow2[f"{name}_circ_est_px"] = round(math.pi * w_px, 1)
        if "thigh" in ys:
            _, intervals = mask_row_widths(mask, ys["thigh"])
            if not intervals:
                prow2["thigh_gap_px"] = ""
            elif len(intervals) == 1:
                prow2["thigh_gap_px"] = 0
                prow2["thigh_width_combined_px"] = intervals[0][1] - intervals[0][0]
            else:
                prow2["thigh_gap_px"] = intervals[1][0] - intervals[0][1]
                for side, kx in [("L", X(25)), ("R", X(26))]:
                    for iv in intervals:
                        if kx is not None and iv[0] <= kx <= iv[1]:
                            prow2[f"thigh_width_{side}_px"] = iv[1] - iv[0]
    prow2["buttock_lobes_visible"] = ""
    prow2["buttock_crack_line_present"] = ""
    prow2["buttock_view"] = ""
    return prow2


def anchor_of(kpts):
    hip = centre_of(kpts, (11, 12))
    nose = (kpts[WB_NOSE][0], kpts[WB_NOSE][1]) if kpts[WB_NOSE][2] >= KPT_MIN else None
    if nose is None:
        nose = centre_of(kpts, (1, 2, 3, 4))
    return hip, nose


def anchor_cost(a_prev, a_cur):
    hp, np_ = a_prev
    hc, nc = a_cur
    if hp is None or hc is None:
        return 1e9
    c = dist(hp, hc)
    if np_ is not None and nc is not None:
        c += 0.5 * dist(np_, nc)
    return c


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--vid", required=True)
    ap.add_argument("--mode", default="balanced",
                    choices=["performance", "balanced", "lightweight"])
    ap.add_argument("--persons", type=int, default=1)
    ap.add_argument("--max-frames", type=int, default=0)
    ap.add_argument("--out-dir", default=None)
    ap.add_argument("--device", default="cpu", choices=["cpu", "cuda"],
                    help="RTMW device: cpu (default) or cuda (Colab T4, needs onnxruntime-gpu)")
    ap.add_argument("--resume", default=None,
                    help="checkpoint dir (OUT/checkpoint) to resume from; never restarts from frame 0")
    ap.add_argument("--layout-check", action="store_true",
                    help="track frame 0 only, dump raw keypoints, exit")
    args = ap.parse_args()

    VID = args.vid
    D = os.path.join(HERE, f"video{VID}")
    OUT = args.out_dir or os.path.join(D, "rtmw")
    os.makedirs(OUT, exist_ok=True)

    import mediapipe as mp
    from mediapipe.tasks import python as mp_python
    from mediapipe.tasks.python import vision as mp_vision
    from rtmlib import Wholebody

    video_path = os.path.join(D, f"v{VID}_h264.mp4")
    if not os.path.exists(video_path):
        video_path = os.path.join(D, f"v{VID}.mp4")
    cap = cv2.VideoCapture(video_path)
    fps = cap.get(cv2.CAP_PROP_FPS) or FPS
    W = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    H = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    n_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    print(f"video {video_path} {W}x{H} {n_frames}f @{fps}fps mode={args.mode}")

    wholebody = Wholebody(mode=args.mode, device=args.device, backend="onnxruntime")
    print("Wholebody loaded (mode=%s device=%s)" % (args.mode, args.device), flush=True)

    if args.layout_check:
        ok, frame = cap.read()
        assert ok, "no frame 0"
        kpts_all, scores_all = wholebody(frame)
        print("n_persons:", len(kpts_all))
        for di in range(len(kpts_all)):
            ka = np.asarray(kpts_all[di])
            sa = np.asarray(scores_all[di])
            print(f"person {di}: kpts shape {ka.shape} scores shape {sa.shape} "
                  f"mean_score {float(sa.mean()):.3f}")
            print("  body 0-16 px:", [[round(float(x), 1), round(float(y), 1), round(float(s), 2)]
                                      for (x, y), s in zip(ka[0:17], sa[0:17])])
            print("  feet 17-22 px:", [[round(float(x), 1), round(float(y), 1), round(float(s), 2)]
                                       for (x, y), s in zip(ka[17:23], sa[17:23])])
        with open(os.path.join(OUT, f"v{VID}_rtmw_layout_check.json"), "w") as f:
            json.dump({"video": os.path.basename(video_path), "w": W, "h": H,
                       "n_persons": len(kpts_all),
                       "persons": [{"kpts_px": [[round(float(x), 1), round(float(y), 1)] for x, y in np.asarray(kpts_all[di])],
                                    "scores": [round(float(s), 3) for s in np.asarray(scores_all[di])]}
                                   for di in range(len(kpts_all))]}, f)
        print("layout check written")
        return

    n_faces = max(1, args.persons)
    n_hands = 2 * max(1, args.persons)
    face_opts = mp_vision.FaceLandmarkerOptions(
        base_options=mp_python.BaseOptions(model_asset_path=model_path(D, "face_landmarker.task")),
        running_mode=mp_vision.RunningMode.VIDEO, num_faces=n_faces,
        output_face_blendshapes=True, output_facial_transformation_matrixes=False)
    hand_opts = mp_vision.HandLandmarkerOptions(
        base_options=mp_python.BaseOptions(model_asset_path=model_path(D, "hand_landmarker.task")),
        running_mode=mp_vision.RunningMode.VIDEO, num_hands=n_hands)
    seg_opts = mp_vision.ImageSegmenterOptions(
        base_options=mp_python.BaseOptions(model_asset_path=model_path(D, "selfie_segmenter.tflite")),
        running_mode=mp_vision.RunningMode.VIDEO, output_category_mask=False,
        output_confidence_masks=True)

    persons = ["P1"] if args.persons == 1 else [f"P{i+1}" for i in range(args.persons)]
    rows = {p: {"pose": [], "face": [], "blend": [], "eyes": [], "hands": [], "params": []}
            for p in persons}
    log = {"video": f"v{VID}.mp4", "pose_source": f"RTMW (rtmlib Wholebody mode={args.mode})",
           "frames": n_frames, "w": W, "h": H, "persons": args.persons,
           "rtmw_det": {p: 0 for p in persons}, "rtmw_det_both": 0,
           "rtmw_det_none": 0, "rtmw_det_3plus": 0,
           "face_det": {p: 0 for p in persons}, "face_unassigned": 0,
           "hand_det": {p: 0 for p in persons}, "hand_unassigned": 0,
           "identity_swaps": [], "single_detection_frames": 0}
    raw = []
    prev = {p: None for p in persons}
    t0 = time.time()

    # ---- resume from checkpoint (never restart from frame 0) ----
    start_frame = 0
    if args.resume:
        rows, log, raw, start_frame = load_checkpoint(args.resume, VID, persons)
        log["resumed_from_frame"] = start_frame
        log["resume_device"] = args.device
        log["pose_source"] = (f"RTMW (rtmlib Wholebody mode={args.mode}, "
                              f"device={args.device}, resumed f{start_frame})")
        # Restore identity anchors from each person's last pose row
        # (hip centre, else shoulder centre; nose) so the first resumed
        # frame continues the same person labels instead of re-initing.
        for p in persons:
            prow = rows[p]["pose"]
            if not prow:
                continue
            last = prow[-1]
            def _f(k):
                try:
                    v = float(last[k])
                    return v if v == v else None
                except Exception:
                    return None
            hx, hy = _f("hip_cx"), _f("hip_cy")
            if hx is None or hy is None:
                hx, hy = _f("sh_cx"), _f("sh_cy")
            nx, ny = _f("nose_x"), _f("nose_y")
            hip = (hx, hy) if hx is not None and hy is not None else None
            nose = (nx, ny) if nx is not None and ny is not None else None
            prev[p] = (hip, nose)
        print(f"--resume: anchors restored, starting at frame {start_frame}",
              flush=True)
        cap.set(cv2.CAP_PROP_POS_FRAMES, start_frame)
        print(f"--resume: seeked to frame {start_frame} "
              f"(pos now {cap.get(cv2.CAP_PROP_POS_FRAMES)})", flush=True)

    with mp_vision.FaceLandmarker.create_from_options(face_opts) as face, \
         mp_vision.HandLandmarker.create_from_options(hand_opts) as hand, \
         mp_vision.ImageSegmenter.create_from_options(seg_opts) as seg:
        i = start_frame
        t_loop = time.time()
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            if args.max_frames and i >= args.max_frames:
                break
            ts_ms = int(i / fps * 1000)
            # ---- RTMW pose ----
            kpts_all, scores_all = wholebody(frame)
            dets = []
            for di in range(len(kpts_all)):
                ka = np.asarray(kpts_all[di])
                sa = np.asarray(scores_all[di])
                vis = [j for j in WB_BODY if sa[j] >= KPT_MIN]
                if len(vis) < DET_MIN_KPTS:
                    continue
                kp = [[float(ka[j][0]) / W, float(ka[j][1]) / H, float(sa[j])]
                      for j in range(len(ka))]
                dets.append(kp)
            if len(dets) >= 3:
                log["rtmw_det_3plus"] += 1
            raw.append({"frame": i, "n": len(dets),
                        "dets": [[[round(x, 4), round(y, 4), round(s, 3)] for x, y, s in kp]
                                 for kp in dets]})
            # ---- identity assignment ----
            assign = {}
            if dets:
                anchors = [anchor_of(kp) for kp in dets]
                if all(prev[p] is None for p in persons):
                    spans = []
                    for kp in dets:
                        ys = [kp[j][1] for j in WB_BODY if kp[j][2] >= KPT_MIN]
                        spans.append(max(ys) - min(ys) if ys else 0.0)
                    order = sorted(range(len(dets)), key=lambda k: -spans[k])
                    for pi, p in enumerate(persons):
                        if pi < len(order):
                            assign[order[pi]] = p
                            prev[p] = anchors[order[pi]]
                elif len(dets) == len(persons) and all(prev[p] is not None for p in persons):
                    # try direct vs swapped (2-person case)
                    import itertools
                    best_perm, best_cost = None, None
                    for perm in itertools.permutations(range(len(dets))):
                        c = sum(anchor_cost(prev[p], anchors[perm[pi]])
                                for pi, p in enumerate(persons))
                        if best_cost is None or c < best_cost:
                            best_cost, best_perm = c, perm
                    direct = sum(anchor_cost(prev[p], anchors[pi])
                                 for pi, p in enumerate(persons))
                    if best_cost < SWAP_RATIO * direct and best_perm != tuple(range(len(dets))):
                        log["identity_swaps"].append(i)
                    assign = {best_perm[pi]: p for pi, p in enumerate(persons)}
                    for pi, p in enumerate(persons):
                        prev[p] = anchors[best_perm[pi]]
                else:
                    # fewer detections than persons: nearest prev anchor wins
                    claimed = set()
                    for di in range(len(dets)):
                        best, best_d = None, None
                        for p in persons:
                            if prev[p] is None or p in claimed:
                                continue
                            d = anchor_cost(prev[p], anchors[di])
                            if best_d is None or d < best_d:
                                best, best_d = p, d
                        if best is not None:
                            assign[di] = best
                            prev[best] = anchors[di]
                            claimed.add(best)
                    # late init (BUGFIX 2026-11-08): a detection nobody
                    # claimed initialises a person never seen yet (prev
                    # None). Without this, P2 stays None forever when
                    # frame 0 has only 1 detection — 898 f0 has 1 det,
                    # first 2-det frame is f7, and both dets mapped to P1
                    # (P2 0/60 in the f60 checkpoint) — the same bug the
                    # v3 RTMO script had and fixed. Now the leftover det
                    # becomes P2 at f7.
                    for di in range(len(dets)):
                        if di in assign:
                            continue
                        for p in persons:
                            if prev[p] is None:
                                assign[di] = p
                                prev[p] = anchors[di]
                                break
                    log["single_detection_frames"] += 1
            kpts_by = {p: None for p in persons}
            for di, who in assign.items():
                kpts_by[who] = dets[di]
            for p in persons:
                if kpts_by[p] is not None:
                    log["rtmw_det"][p] += 1
            if all(kpts_by[p] is not None for p in persons):
                log["rtmw_det_both"] += 1
            if not dets:
                log["rtmw_det_none"] += 1

            # ---- MediaPipe face / hands / segmenter on the same frame ----
            mp_img = mp.Image(image_format=mp.ImageFormat.SRGB,
                              data=cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
            fr = face.detect_for_video(mp_img, ts_ms)
            hr = hand.detect_for_video(mp_img, ts_ms)
            sr = seg.segment_for_video(mp_img, ts_ms)
            t = round(i / fps, 3)

            mask = None
            if sr.confidence_masks:
                try:
                    m = sr.confidence_masks[0].numpy_view()
                    mask = (np.asarray(m) > 0.5)
                    if mask.shape != (H, W):
                        mask = cv2.resize(mask.astype(np.uint8), (W, H)).astype(bool)
                except Exception:
                    mask = None

            face_by = {p: None for p in persons}
            blend_by = {p: None for p in persons}
            for fi, flm in enumerate(fr.face_landmarks or []):
                nose_tip = (flm[1].x, flm[1].y)
                best, best_d = None, None
                for p in persons:
                    kp = kpts_by[p]
                    if kp is None:
                        continue
                    _, nose = anchor_of(kp)
                    if nose is None:
                        continue
                    d = dist(nose_tip, nose)
                    if d is not None and (best_d is None or d < best_d):
                        best, best_d = p, d
                if best is not None and best_d <= NOSE_GATE and face_by[best] is None:
                    face_by[best] = flm
                    blend_by[best] = fr.face_blendshapes[fi] if fr.face_blendshapes and fi < len(fr.face_blendshapes) else None
                else:
                    log["face_unassigned"] += 1
            for p in persons:
                if face_by[p] is not None:
                    log[f"face_det"][p] += 1

            hands_by = {p: [] for p in persons}
            for hi, hl in enumerate(hr.hand_landmarks or []):
                wrist = (hl[0].x, hl[0].y)
                best, best_d = None, None
                for p in persons:
                    kp = kpts_by[p]
                    if kp is None:
                        continue
                    for ci in (WB_L_WRIST, WB_R_WRIST):
                        if kp[ci][2] < KPT_MIN:
                            continue
                        d = dist(wrist, (kp[ci][0], kp[ci][1]))
                        if d is not None and (best_d is None or d < best_d):
                            best, best_d = p, d
                label = ""
                if hr.handedness and hi < len(hr.handedness):
                    label = hr.handedness[hi][0].category_name
                if best is not None and best_d <= NOSE_GATE and len(hands_by[best]) < 2:
                    hands_by[best].append((hl, label))
                else:
                    log["hand_unassigned"] += 1
            for p in persons:
                if hands_by[p]:
                    log[f"hand_det"][p] += 1

            for p in persons:
                kp = kpts_by[p]
                prow = build_pose_row(i, t, kp, mask, W, H)
                frow, brow, erow = build_face_rows(i, t, face_by[p], blend_by[p])
                hrow = build_hand_row(i, t, hands_by[p])
                prow2 = build_param_row(i, t, kp, mask, W, H)
                rows[p]["pose"].append(prow)
                rows[p]["face"].append(frow)
                rows[p]["blend"].append(brow)
                rows[p]["eyes"].append(erow)
                rows[p]["hands"].append(hrow)
                rows[p]["params"].append(prow2)
            i += 1
            if i % 30 == 0:
                el = time.time() - t0
                print(f"frame {i}/{n_frames} ({el:.0f}s, {el/i:.2f}s/f) "
                      f"det={ {p: kpts_by[p] is not None for p in persons} }",
                      flush=True)
                # Checkpoint: flush to home so a restart/kill loses at most
                # 30 frames. Wrapped inside write_checkpoint — it can never
                # kill the track.
                write_checkpoint(OUT, VID, args, persons, rows, log, raw,
                                 i, fps, W, H, t0, start_frame, t_loop)
    cap.release()

    # Quota-safe write: /tmp first (no quota), then copy into OUT with
    # retries. A quota flap mid-copy must never lose hours of tracking.
    tmpd = f"/tmp/rtmw_out_{VID}_{args.mode}"
    os.makedirs(tmpd, exist_ok=True)
    for p in persons:
        suffix = "" if args.persons == 1 else f"_{p}"
        write_csv(os.path.join(tmpd, f"v{VID}_pose{suffix}.csv"), rows[p]["pose"])
        write_csv(os.path.join(tmpd, f"v{VID}_face_mesh{suffix}.csv"), rows[p]["face"])
        write_csv(os.path.join(tmpd, f"v{VID}_face_blendshapes{suffix}.csv"), rows[p]["blend"])
        write_csv(os.path.join(tmpd, f"v{VID}_eyes_lips{suffix}.csv"), rows[p]["eyes"])
        write_csv(os.path.join(tmpd, f"v{VID}_hands{suffix}.csv"), rows[p]["hands"])
        write_csv(os.path.join(tmpd, f"v{VID}_body_params{suffix}.csv"), rows[p]["params"])
    log["frames"] = i
    log["elapsed_s"] = round(time.time() - t0, 1)
    if start_frame:
        log["s_per_frame"] = round((time.time() - t_loop) / max(i - start_frame, 1), 3)
    else:
        log["s_per_frame"] = round((time.time() - t0) / max(i, 1), 3)
    with open(os.path.join(tmpd, f"v{VID}_rtmw_track.json"), "w") as f:
        json.dump(log, f, indent=1)
    with open(os.path.join(tmpd, f"v{VID}_pose_rtmw_raw.json"), "w") as f:
        json.dump({"video": f"v{VID}.mp4", "frames": i, "fps": fps, "w": W, "h": H,
                   "mode": args.mode, "frames_data": raw}, f)
    print(f"outputs staged in {tmpd}", flush=True)
    failed = []
    for name in sorted(os.listdir(tmpd)):
        src = os.path.join(tmpd, name)
        dst = os.path.join(OUT, name)
        ok = False
        for attempt in range(30):
            try:
                shutil.copyfile(src, dst)
                ok = True
                break
            except OSError as e:
                print(f"copy {name} attempt {attempt+1}/30 failed: {e}; "
                      f"retrying in 60s", flush=True)
                time.sleep(60)
        if not ok:
            failed.append(name)
    if failed:
        print(f"TRACK COMPUTE SAFE in {tmpd} but copy to {OUT} FAILED for: "
              f"{failed} — copy them by hand when the quota clears",
              flush=True)
        print("TRACK DONE (unlanded):", json.dumps(log, indent=1))
        sys.exit(1)
    print("TRACK DONE:", json.dumps(log, indent=1))


if __name__ == "__main__":
    main()
