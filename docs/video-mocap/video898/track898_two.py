#!/usr/bin/env python3
"""Two-person track for video 898 (AngelFerrnandezz carry clip).

The standard v3 pipeline is single-person only (num_poses=1). Jay says this
clip is a 2-body mocap, so this script tracks BOTH people with MediaPipe
num_poses=2 / num_faces=2 / num_hands=4 and stable per-person IDs, then
writes per-person raw CSVs in the EXACT column format of
mocap_pipeline.stage_track, so the standard stages (pose_recover, clean,
recover, regions, overlay, gate) can run per person via the driver
run898_two.py with vid 898_P1 / 898_P2.

Identity rules (two-shot rule):
- P1 = the woman (carrier, upright, head-to-feet); P2 = the man (carried,
  draped over her shoulders). Init: larger vertical landmark span.
- Continuity: hip-midpoint (+ nose) nearest neighbour to the previous
  frame's assignment. A swap is accepted only if its total cost is
  < 0.6x the direct cost, and every swap is logged.
- Face -> person only when the face-mesh nose tip (lm1) is within 0.15
  normalised of that person's pose nose. Otherwise unassigned (never a guess).
- Hand -> person only when the hand wrist (lm0) is within 0.15 normalised
  of that person's pose wrist (15/16). Otherwise unassigned.
- detected=0 stays 0. Nothing is filled.
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PARENT = os.path.dirname(HERE)
sys.path.insert(0, PARENT)
sys.path.insert(0, HERE)

import cv2
import numpy as np

from tracklib_v2 import POSE_NAMES
from mocap_pipeline import (BLEND_KEYS, FPS, dist, ensure_h264,
                            mask_row_widths, model_path, write_csv)

VID = "898"
D = HERE
NOSE_GATE = 0.15   # normalised, face/hand assignment gate (two-shot rule)
SWAP_RATIO = 0.6   # swap accepted only if cost_swap < 0.6 * cost_direct


def hip_mid(plm):
    return ((plm[23].x + plm[24].x) / 2, (plm[23].y + plm[24].y) / 2)


def vspan(plm):
    ys = [lm.y for lm in plm]
    return max(ys) - min(ys)


def pose_anchor(plm):
    """(hip_mid, nose) anchor for identity continuity."""
    nose = (plm[0].x, plm[0].y)
    return hip_mid(plm), nose


def anchor_cost(a_prev, a_cur):
    hp, np_ = a_prev
    hc, nc = a_cur
    c = dist(hp, hc)
    if np_ is not None and nc is not None:
        c += 0.5 * dist(np_, nc)
    return c


def build_pose_row(i, t, plm, mask, W, H):
    prow = {"frame": i, "t": t, "detected": 1 if plm else 0}
    if plm:
        for idx, n in enumerate(POSE_NAMES):
            lm = plm[idx]
            prow[f"{n}_x"] = round(lm.x, 4)
            prow[f"{n}_y"] = round(lm.y, 4)
            prow[f"{n}_z"] = round(lm.z, 4)
            prow[f"{n}_v"] = round(getattr(lm, "visibility", 1.0), 3)
        hx = (plm[23].x + plm[24].x) / 2
        hy = (plm[23].y + plm[24].y) / 2
        sx = (plm[11].x + plm[12].x) / 2
        sy = (plm[11].y + plm[12].y) / 2
        prow.update({"hip_cx": round(hx, 4), "hip_cy": round(hy, 4),
                     "sh_cx": round(sx, 4), "sh_cy": round(sy, 4),
                     "torso_lean_deg": round(math.degrees(math.atan2(sx - hx, sy - hy)), 1),
                     "hip_width": round(abs(plm[23].x - plm[24].x), 4),
                     "shoulder_width": round(abs(plm[11].x - plm[12].x), 4),
                     "sh_hip_dy": round(sy - hy, 4)})
        if mask is not None and mask.ndim == 3:
            mask = mask[:, :, 0]
        for idx, n in enumerate(POSE_NAMES):
            lm = plm[idx]
            if mask is not None and -0.02 <= lm.x <= 1.02 and -0.02 <= lm.y <= 1.02:
                px = min(W - 1, max(0, int(lm.x * W)))
                py = min(H - 1, max(0, int(lm.y * H)))
                prow[f"{n}_mask"] = 1 if bool(mask[py, px]) else 0
            elif mask is not None:
                prow[f"{n}_mask"] = 0
            else:
                prow[f"{n}_mask"] = ""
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
    """hands: list of (landmarks, handedness_label) assigned to this person."""
    hrow = {"frame": i, "t": t, "detected": 1 if hands else 0,
            "n_hands": len(hands)}
    for hi, (hl, label) in enumerate(hands):
        for j, lm in enumerate(hl):
            hrow[f"hand{hi}_lm{j}_x"] = round(lm.x, 4)
            hrow[f"hand{hi}_lm{j}_y"] = round(lm.y, 4)
            hrow[f"hand{hi}_lm{j}_z"] = round(lm.z, 4)
        hrow[f"hand{hi}_label"] = label
    return hrow


def build_param_row(i, t, plm, mask, W, H):
    prow2 = {"frame": i, "t": t, "pose_detected": 1 if plm else 0,
             "seg_detected": 1 if mask is not None and mask.sum() > 1000 else 0,
             "frame_w_px": W, "frame_h_px": H}
    def vis(idx):
        return getattr(plm[idx], "visibility", 0) if plm else 0
    def Y(idx):
        return int(plm[idx].y * H) if plm else None
    def X(idx):
        return int(plm[idx].x * W) if plm else None
    if plm:
        prow2["shoulder_width_pose_norm"] = round(abs(plm[11].x - plm[12].x), 4)
        prow2["hip_width_pose_norm"] = round(abs(plm[23].x - plm[24].x), 4)
        prow2["hip_cx"] = round((plm[23].x + plm[24].x) / 2, 4)
        prow2["hip_cy"] = round((plm[23].y + plm[24].y) / 2, 4)
    if mask is not None and prow2["seg_detected"]:
        ys = {}
        if plm and vis(11) >= 0.5 and vis(12) >= 0.5:
            ys["shoulder"] = (Y(11) + Y(12)) // 2
        if plm and vis(23) >= 0.5 and vis(24) >= 0.5:
            ys["hip"] = (Y(23) + Y(24)) // 2
        if "shoulder" in ys and "hip" in ys:
            ys["chest"] = (ys["shoulder"] + ys["hip"]) // 2
            ys["waist"] = ys["shoulder"] + int(0.66 * (ys["hip"] - ys["shoulder"]))
        if "hip" in ys and plm and vis(25) >= 0.5 and vis(26) >= 0.5:
            ky = (Y(25) + Y(26)) // 2
            ys["thigh"] = ys["hip"] + int(0.3 * (ky - ys["hip"]))
        if plm and vis(25) >= 0.5 and vis(26) >= 0.5 and vis(27) >= 0.5 and vis(28) >= 0.5:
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


def main():
    import mediapipe as mp
    from mediapipe.tasks import python as mp_python
    from mediapipe.tasks.python import vision as mp_vision

    video_path = ensure_h264(D, VID)
    cap = cv2.VideoCapture(video_path)
    fps = cap.get(cv2.CAP_PROP_FPS) or FPS
    W = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    H = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    pose_opts = mp_vision.PoseLandmarkerOptions(
        base_options=mp_python.BaseOptions(model_asset_path=model_path(D, "pose_landmarker.task")),
        running_mode=mp_vision.RunningMode.VIDEO, num_poses=2,
        min_pose_detection_confidence=0.5, min_tracking_confidence=0.5)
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
    log = {"frames": 0, "init_frame": None, "init_spans": {},
           "pose_det_P1": 0, "pose_det_P2": 0, "pose_det_both": 0, "pose_det_none": 0,
           "face_det_P1": 0, "face_det_P2": 0, "face_unassigned": 0,
           "hand_det_P1": 0, "hand_det_P2": 0, "hand_unassigned": 0,
           "identity_swaps": [], "single_detection_frames": 0}

    prev = {"P1": None, "P2": None}   # anchors
    i = 0
    with mp_vision.PoseLandmarker.create_from_options(pose_opts) as pose, \
         mp_vision.FaceLandmarker.create_from_options(face_opts) as face, \
         mp_vision.HandLandmarker.create_from_options(hand_opts) as hand, \
         mp_vision.ImageSegmenter.create_from_options(seg_opts) as seg:
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            ts_ms = int(i / fps * 1000)
            mp_img = mp.Image(image_format=mp.ImageFormat.SRGB,
                              data=cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
            pr = pose.detect_for_video(mp_img, ts_ms)
            fr = face.detect_for_video(mp_img, ts_ms)
            hr = hand.detect_for_video(mp_img, ts_ms)
            sr = seg.segment_for_video(mp_img, ts_ms)
            t = round(i / fps, 3)

            detected = list(pr.pose_landmarks)  # 0..2 poses
            # ---- identity assignment ----
            assign = {}  # det index -> "P1"/"P2"
            if detected:
                anchors = [pose_anchor(plm) for plm in detected]
                if prev["P1"] is None and prev["P2"] is None:
                    # init: P1 = larger vertical span (upright carrier)
                    spans = [vspan(plm) for plm in detected]
                    order = sorted(range(len(detected)), key=lambda k: -spans[k])
                    log["init_frame"] = i
                    log["init_spans"] = {f"det{k}": round(spans[k], 3) for k in range(len(detected))}
                    if len(order) >= 1:
                        assign[order[0]] = "P1"
                        prev["P1"] = anchors[order[0]]
                    if len(order) >= 2:
                        assign[order[1]] = "P2"
                        prev["P2"] = anchors[order[1]]
                elif len(detected) == 2 and prev["P1"] is not None and prev["P2"] is not None:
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
            # poses per person
            plm_by = {"P1": None, "P2": None}
            for di, who in assign.items():
                plm_by[who] = detected[di]
            if plm_by["P1"] is not None:
                log["pose_det_P1"] += 1
            if plm_by["P2"] is not None:
                log["pose_det_P2"] += 1
            if plm_by["P1"] is not None and plm_by["P2"] is not None:
                log["pose_det_both"] += 1
            if not detected:
                log["pose_det_none"] += 1

            # ---- mask (one segmenter mask, both people merged) ----
            mask = None
            if sr.confidence_masks:
                try:
                    m = sr.confidence_masks[0].numpy_view()
                    mask = (np.asarray(m) > 0.5)
                    if mask.shape != (H, W):
                        mask = cv2.resize(mask.astype(np.uint8), (W, H)).astype(bool)
                except Exception:
                    mask = None

            # ---- faces: assign by 0.15 nose gate ----
            face_by = {"P1": None, "P2": None}
            blend_by = {"P1": None, "P2": None}
            for fi, flm in enumerate(fr.face_landmarks or []):
                nose_tip = (flm[1].x, flm[1].y)
                best, best_d = None, None
                for who in ("P1", "P2"):
                    plm = plm_by[who]
                    if plm is None:
                        continue
                    d = dist(nose_tip, (plm[0].x, plm[0].y))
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

            # ---- hands: assign by 0.15 wrist gate ----
            hands_by = {"P1": [], "P2": []}
            for hi, hl in enumerate(hr.hand_landmarks or []):
                wrist = (hl[0].x, hl[0].y)
                best, best_d = None, None
                for who in ("P1", "P2"):
                    plm = plm_by[who]
                    if plm is None:
                        continue
                    for wi in (15, 16):
                        d = dist(wrist, (plm[wi].x, plm[wi].y))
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

            # ---- build per-person rows ----
            for who in ("P1", "P2"):
                plm = plm_by[who]
                flm = face_by[who]
                cats = blend_by[who]
                prow = build_pose_row(i, t, plm, mask, W, H)
                frow, brow, erow = build_face_rows(i, t, flm, cats)
                hrow = build_hand_row(i, t, hands_by[who])
                prow2 = build_param_row(i, t, plm, mask, W, H)
                rows[who]["pose"].append(prow)
                rows[who]["face"].append(frow)
                rows[who]["blend"].append(brow)
                rows[who]["eyes"].append(erow)
                rows[who]["hands"].append(hrow)
                rows[who]["params"].append(prow2)
            i += 1
            if i % 60 == 0:
                print(f"frame {i} poses={len(detected)} P1={plm_by['P1'] is not None} "
                      f"P2={plm_by['P2'] is not None}", flush=True)
    cap.release()

    for who in ("P1", "P2"):
        write_csv(os.path.join(D, f"v{VID}_pose_{who}.csv"), rows[who]["pose"])
        write_csv(os.path.join(D, f"v{VID}_face_mesh_{who}.csv"), rows[who]["face"])
        write_csv(os.path.join(D, f"v{VID}_face_blendshapes_{who}.csv"), rows[who]["blend"])
        write_csv(os.path.join(D, f"v{VID}_eyes_lips_{who}.csv"), rows[who]["eyes"])
        write_csv(os.path.join(D, f"v{VID}_hands_{who}.csv"), rows[who]["hands"])
        write_csv(os.path.join(D, f"v{VID}_body_params_{who}.csv"), rows[who]["params"])
    log["frames"] = i
    with open(os.path.join(D, f"v{VID}_two_track.json"), "w") as f:
        json.dump(log, f, indent=1)
    print("TRACK DONE:", json.dumps(log, indent=1))


if __name__ == "__main__":
    main()
