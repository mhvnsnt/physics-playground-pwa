#!/usr/bin/env python3
"""Two-person track for video 898 with RTMO-m poses + MediaPipe face/hands.

Why RTMO: MediaPipe num_poses=2 (0.5 and 0.3 confidence) returns ONE pose
on every frame of this clip — the detector merges the two entangled bodies
(the man draped over the woman's shoulders) into a single detection. This
is a DETECTION failure, the same class 483 had; the 483-proven fix is
RTMO-m (one-stage, CrowdPose-trained, Apache 2.0), which splits tangled
people. Model: video483/rtmo-m/end2end.onnx (rtmo-m_16xb16, 640x640).

Per frame, one pass:
  RTMO-m (num people as detected) -> COCO-17 keypoints per person
  MediaPipe FaceLandmarker num_faces=2, HandLandmarker num_hands=4,
  ImageSegmenter (one merged mask for both people)
Identity: P1 = woman (carrier), P2 = man (carried). Init = larger vertical
span; continuity = hip-midpoint (+ nose) nearest neighbour, swap accepted
only if cost_swap < 0.6 * cost_direct, every swap logged.
Face -> person only when the face-mesh nose tip (lm1) is within 0.15
normalised of that person's RTMO nose. Hand -> person only when the hand
wrist (lm0) is within 0.15 of that person's RTMO wrist. Else unassigned.

Pose rows are written in the STANDARD v3 column format (MediaPipe-33
names) with COCO-17 mapped onto it; unmapped joints are left blank, _z
is 0.0 (RTMO is 2D), _v is the RTMO keypoint score. The standard stages
(clean, recover, regions, overlay, gate) then run per person via
run898_two.py with vid 898_P1 / 898_P2. Pose source is RTMO-m, NOT
MediaPipe — recorded in v898_two_track_rtmo.json and INDEX-UPDATE.md.
pose_recover is SKIPPED for both people: it re-runs MediaPipe pose, which
only ever finds the woman and would corrupt P2's gaps.
"""
import json, math, os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
PARENT = os.path.dirname(HERE)
sys.path.insert(0, PARENT)
sys.path.insert(0, HERE)

import cv2
import numpy as np

from tracklib_v2 import POSE_NAMES
from mocap_pipeline import (BLEND_KEYS, FPS, dist, mask_row_widths,
                            model_path, write_csv)

VID = "898"
D = HERE
RTMO_MODEL = os.path.join(PARENT, "video483", "rtmo-m", "end2end.onnx")
NOSE_GATE = 0.15
SWAP_RATIO = 0.6
SCORE_THR = 0.3    # RTMO person-detection score threshold (same as 483)
KPT_MIN = 0.5      # keypoint counted as visible (same as 483)
DET_MIN_KPTS = 4   # a detection needs >=4 visible kpts to be kept

# COCO-17 index -> MediaPipe-33 index
COCO2MP = {0: 0, 1: 2, 2: 5, 3: 7, 4: 8, 5: 11, 6: 12, 7: 13, 8: 14,
           9: 15, 10: 16, 11: 23, 12: 24, 13: 25, 14: 26, 15: 27, 16: 28}
MP2COCO = {v: k for k, v in COCO2MP.items()}


def mp_joint(kpts, mp_idx):
    """(x, y, score) for a MediaPipe joint from COCO kpts, or None."""
    ci = MP2COCO.get(mp_idx)
    if ci is None:
        return None
    x, y, s = kpts[ci]
    if s < SCORE_THR:
        return None
    return (x, y, s)


def centre_of(kpts, coco_idxs):
    pts = [(kpts[j][0], kpts[j][1]) for j in coco_idxs if kpts[j][2] >= KPT_MIN]
    if not pts:
        pts = [(kpts[j][0], kpts[j][1]) for j in coco_idxs]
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
            prow[f"{name}_v"] = round(s, 3)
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
    nose = (kpts[0][0], kpts[0][1]) if kpts[0][2] >= KPT_MIN else None
    if nose is None:
        # fall back to head centre (eyes/ears) when the nose is weak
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
    import mediapipe as mp
    from mediapipe.tasks import python as mp_python
    from mediapipe.tasks.python import vision as mp_vision
    from rtmlib import RTMO

    video_path = os.path.join(D, "v898_h264.mp4")
    cap = cv2.VideoCapture(video_path)
    fps = cap.get(cv2.CAP_PROP_FPS) or FPS
    W = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    H = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    n_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    rtmo = RTMO(RTMO_MODEL, model_input_size=(640, 640), score_thr=SCORE_THR)
    face_opts = mp_vision.FaceLandmarkerOptions(
        base_options=mp_python.BaseOptions(model_asset_path=model_path(D, "face_landmarker.task")),
        running_mode=mp_vision.RunningMode.VIDEO, num_faces=2,
        output_face_blendshapes=True, output_facial_transformation_matrixes=False)
    hand_opts = mp_vision.HandLandmarkerOptions(
        base_options=mp_python.BaseOptions(model_asset_path=model_path(D, "hand_landmarker.task")),
        running_mode=mp_vision.RunningMode.VIDEO, num_hands=4)
    seg_opts = mp_vision.ImageSegmenterOptions(
        base_options=mp_python.BaseOptions(model_asset_path=model_path(D, "selfie_segmenter.tflite")),
        running_mode=mp_vision.RunningMode.VIDEO, output_category_mask=False,
        output_confidence_masks=True)

    rows = {p: {"pose": [], "face": [], "blend": [], "eyes": [], "hands": [], "params": []}
            for p in ("P1", "P2")}
    log = {"frames": n_frames, "pose_source": "RTMO-m (rtmo-m_16xb16-600e, 640x640, score_thr 0.3)",
           "init_frame": None, "init_spans": {},
           "rtmo_det_P1": 0, "rtmo_det_P2": 0, "rtmo_det_both": 0, "rtmo_det_none": 0,
           "rtmo_det_1": 0, "rtmo_det_3plus": 0,
           "face_det_P1": 0, "face_det_P2": 0, "face_unassigned": 0,
           "hand_det_P1": 0, "hand_det_P2": 0, "hand_unassigned": 0,
           "identity_swaps": [], "single_detection_frames": 0}
    raw = []

    prev = {"P1": None, "P2": None}
    t0 = time.time()
    with mp_vision.FaceLandmarker.create_from_options(face_opts) as face, \
         mp_vision.HandLandmarker.create_from_options(hand_opts) as hand, \
         mp_vision.ImageSegmenter.create_from_options(seg_opts) as seg:
        i = 0
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            ts_ms = int(i / fps * 1000)
            # ---- RTMO pose ----
            kpts_all, scores_all = rtmo(frame)
            dets = []
            for di in range(len(kpts_all)):
                vis = [j for j in range(17) if scores_all[di][j] >= KPT_MIN]
                if len(vis) < DET_MIN_KPTS:
                    continue
                kp = [[float(kpts_all[di][j][0]) / W, float(kpts_all[di][j][1]) / H,
                       float(scores_all[di][j])] for j in range(17)]
                dets.append(kp)
            if len(dets) == 1:
                log["rtmo_det_1"] += 1
            if len(dets) >= 3:
                log["rtmo_det_3plus"] += 1
            raw.append({"frame": i, "n": len(dets),
                        "dets": [[[round(x, 4), round(y, 4), round(s, 3)] for x, y, s in kp]
                                 for kp in dets]})
            # ---- identity assignment ----
            assign = {}
            if dets:
                anchors = [anchor_of(kp) for kp in dets]
                if prev["P1"] is None and prev["P2"] is None:
                    spans = []
                    for kp in dets:
                        ys = [kp[j][1] for j in range(17) if kp[j][2] >= KPT_MIN]
                        spans.append(max(ys) - min(ys) if ys else 0.0)
                    order = sorted(range(len(dets)), key=lambda k: -spans[k])
                    log["init_frame"] = i
                    log["init_spans"] = {f"det{k}": round(spans[k], 3) for k in range(len(dets))}
                    assign[order[0]] = "P1"
                    prev["P1"] = anchors[order[0]]
                    if len(order) >= 2:
                        assign[order[1]] = "P2"
                        prev["P2"] = anchors[order[1]]
                elif len(dets) == 2 and prev["P1"] is not None and prev["P2"] is not None:
                    c00 = anchor_cost(prev["P1"], anchors[0]) + anchor_cost(prev["P2"], anchors[1])
                    c01 = anchor_cost(prev["P1"], anchors[1]) + anchor_cost(prev["P2"], anchors[0])
                    if c01 < SWAP_RATIO * c00:
                        assign = {0: "P2", 1: "P1"}
                        log["identity_swaps"].append(i)
                    else:
                        assign = {0: "P1", 1: "P2"}
                    prev["P1"] = anchors[0 if assign[0] == "P1" else 1]
                    prev["P2"] = anchors[0 if assign[0] == "P2" else 1]
                else:
                    # single detection: nearest prev anchor wins
                    d1 = anchor_cost(prev["P1"], anchors[0]) if prev["P1"] else 1e9
                    d2 = anchor_cost(prev["P2"], anchors[0]) if prev["P2"] else 1e9
                    who = "P1" if d1 <= d2 else "P2"
                    assign = {0: who}
                    prev[who] = anchors[0]
                    log["single_detection_frames"] += 1
            kpts_by = {"P1": None, "P2": None}
            for di, who in assign.items():
                kpts_by[who] = dets[di]
            if kpts_by["P1"] is not None:
                log["rtmo_det_P1"] += 1
            if kpts_by["P2"] is not None:
                log["rtmo_det_P2"] += 1
            if kpts_by["P1"] is not None and kpts_by["P2"] is not None:
                log["rtmo_det_both"] += 1
            if not dets:
                log["rtmo_det_none"] += 1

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

            # faces: 0.15 gate vs RTMO nose (or head centre fallback)
            face_by = {"P1": None, "P2": None}
            blend_by = {"P1": None, "P2": None}
            for fi, flm in enumerate(fr.face_landmarks or []):
                nose_tip = (flm[1].x, flm[1].y)
                best, best_d = None, None
                for who in ("P1", "P2"):
                    kp = kpts_by[who]
                    if kp is None:
                        continue
                    _, nose = anchor_of(kp)
                    if nose is None:
                        continue
                    d = dist(nose_tip, nose)
                    if d is not None and (best_d is None or d < best_d):
                        best, best_d = who, d
                if best is not None and best_d <= NOSE_GATE and face_by[best] is None:
                    face_by[best] = flm
                    blend_by[best] = fr.face_blendshapes[fi] if fr.face_blendshapes and fi < len(fr.face_blendshapes) else None
                else:
                    log["face_unassigned"] += 1
            for who in ("P1", "P2"):
                if face_by[who] is not None:
                    log[f"face_det_{who}"] += 1

            # hands: 0.15 gate vs RTMO wrists
            hands_by = {"P1": [], "P2": []}
            for hi, hl in enumerate(hr.hand_landmarks or []):
                wrist = (hl[0].x, hl[0].y)
                best, best_d = None, None
                for who in ("P1", "P2"):
                    kp = kpts_by[who]
                    if kp is None:
                        continue
                    for ci in (9, 10):  # COCO l/r wrist
                        if kp[ci][2] < KPT_MIN:
                            continue
                        d = dist(wrist, (kp[ci][0], kp[ci][1]))
                        if d is not None and (best_d is None or d < best_d):
                            best, best_d = who, d
                label = ""
                if hr.handedness and hi < len(hr.handedness):
                    label = hr.handedness[hi][0].category_name
                if best is not None and best_d <= NOSE_GATE and len(hands_by[best]) < 2:
                    hands_by[best].append((hl, label))
                else:
                    log["hand_unassigned"] += 1
            for who in ("P1", "P2"):
                if hands_by[who]:
                    log[f"hand_det_{who}"] += 1

            for who in ("P1", "P2"):
                kp = kpts_by[who]
                prow = build_pose_row(i, t, kp, mask, W, H)
                frow, brow, erow = build_face_rows(i, t, face_by[who], blend_by[who])
                hrow = build_hand_row(i, t, hands_by[who])
                prow2 = build_param_row(i, t, kp, mask, W, H)
                rows[who]["pose"].append(prow)
                rows[who]["face"].append(frow)
                rows[who]["blend"].append(brow)
                rows[who]["eyes"].append(erow)
                rows[who]["hands"].append(hrow)
                rows[who]["params"].append(prow2)
            i += 1
            if i % 60 == 0:
                el = time.time() - t0
                print(f"frame {i}/{n_frames} ({el:.0f}s, {el/i:.2f}s/f) "
                      f"P1={kpts_by['P1'] is not None} P2={kpts_by['P2'] is not None}",
                      flush=True)
    cap.release()

    for who in ("P1", "P2"):
        write_csv(os.path.join(D, f"v{VID}_pose_{who}.csv"), rows[who]["pose"])
        write_csv(os.path.join(D, f"v{VID}_face_mesh_{who}.csv"), rows[who]["face"])
        write_csv(os.path.join(D, f"v{VID}_face_blendshapes_{who}.csv"), rows[who]["blend"])
        write_csv(os.path.join(D, f"v{VID}_eyes_lips_{who}.csv"), rows[who]["eyes"])
        write_csv(os.path.join(D, f"v{VID}_hands_{who}.csv"), rows[who]["hands"])
        write_csv(os.path.join(D, f"v{VID}_body_params_{who}.csv"), rows[who]["params"])
    log["frames"] = i
    with open(os.path.join(D, f"v{VID}_two_track_rtmo.json"), "w") as f:
        json.dump(log, f, indent=1)
    with open(os.path.join(D, f"v{VID}_pose_rtmo_raw.json"), "w") as f:
        json.dump({"video": f"v{VID}.mp4", "frames": i, "fps": 30, "w": W, "h": H,
                   "frames_data": raw}, f)
    print("TRACK DONE:", json.dumps(log, indent=1))


if __name__ == "__main__":
    main()
