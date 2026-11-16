#!/usr/bin/env python3
"""Four-person track for video 2504 with RTMO-m poses + MediaPipe face/hands.

Why RTMO: MediaPipe num_poses=4 returns ONE pose on most frames of this
clip — the detector merges the four crouched, overlapping women into a
single detection (same DETECTION failure class as 483 and 898). The
483/898-proven fix is RTMO-m (one-stage, CrowdPose-trained, Apache 2.0),
which splits tangled people. Model: video483/rtmo-m/end2end.onnx
(rtmo-m_16xb16, 640x640). Pose builders are imported from
video898/track898_rtmo.py (same COCO-17 -> MediaPipe-33 mapping).

Per frame, one pass:
  RTMO-m (num people as detected) -> COCO-17 keypoints per person
  MediaPipe FaceLandmarker num_faces=4, HandLandmarker num_hands=8,
  ImageSegmenter (one merged mask for all people)
Identity: init = larger vertical span first (P1 largest ... P4 smallest);
continuity = brute-force permutations of detected anchors vs previous
anchors, min total cost wins; partial detections go greedy-nearest; a
detection with no previous anchor to match gets a LATE INIT on an unused
person ID (logged). Every swap / late init is logged.
Face -> person only when the face-mesh nose tip (lm1) is within 0.15
normalised of that person's RTMO nose. Hand -> person only when the hand
wrist (lm0) is within 0.15 of that person's RTMO wrist. Else unassigned.

Pose rows are written in the STANDARD v3 column format (MediaPipe-33
names) with COCO-17 mapped onto it; unmapped joints are left blank, _z
is 0.0 (RTMO is 2D), _v is the RTMO keypoint score. The standard stages
(clean, recover, regions, overlay, gate) then run per person via
run2504_four.py with vid 2504_P1..2504_P4. Pose source is RTMO-m, NOT
MediaPipe — recorded in v2504_four_track_rtmo.json and INDEX-UPDATE.md.
pose_recover is SKIPPED for every person: it re-runs MediaPipe pose, which
only ever finds the front woman and would corrupt the others' gaps.
"""
import itertools
import json, math, os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
PARENT = os.path.dirname(HERE)
sys.path.insert(0, PARENT)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(PARENT, "video898"))

import cv2
import numpy as np

from tracklib_v2 import POSE_NAMES
from mocap_pipeline import (BLEND_KEYS, FPS, dist, mask_row_widths,
                            model_path, write_csv)
from track898_rtmo import (anchor_cost, anchor_of, build_face_rows,
                           build_hand_row, build_param_row, build_pose_row)

VID = "2504"
D = HERE
PEOPLE = ("P1", "P2", "P3", "P4")
RTMO_MODEL = os.path.join(PARENT, "video483", "rtmo-m", "end2end.onnx")
NOSE_GATE = 0.15
SCORE_THR = 0.3    # RTMO person-detection score threshold (same as 483/898)
KPT_MIN = 0.5      # keypoint counted as visible (same as 483/898)
DET_MIN_KPTS = 4   # a detection needs >=4 visible kpts to be kept


def vspan_kp(kp):
    ys = [kp[j][1] for j in range(17) if kp[j][2] >= KPT_MIN]
    return (max(ys) - min(ys)) if ys else 0.0


def assign_identities(dets, anchors, prev, log, i):
    """Return {det_idx: who}. dets: list of COCO kpt lists; anchors: list of
    (hip, nose); prev: {who: anchor}."""
    n = len(dets)
    active = [w for w in PEOPLE if prev.get(w) is not None]
    assign = {}
    if not active:
        spans = [vspan_kp(kp) for kp in dets]
        order = sorted(range(n), key=lambda k: -spans[k])
        log["init_frame"] = i
        log["init_spans"] = {f"det{k}": round(spans[k], 3) for k in range(n)}
        log["init_order"] = [PEOPLE[r] for r in range(len(order))]
        hx = {}
        for r, di in enumerate(order):
            who = PEOPLE[r]
            assign[di] = who
            hx[who] = round(anchors[di][0][0], 3) if anchors[di][0] else None
        log["init_hip_x"] = dict(sorted(
            ((w, x) for w, x in hx.items() if x is not None),
            key=lambda kv: kv[1]))
        return assign
    if n == len(active):
        best, best_cost = None, None
        for perm in itertools.permutations(range(n)):
            cost = sum(anchor_cost(prev[active[j]], anchors[perm[j]])
                       for j in range(n))
            if best_cost is None or cost < best_cost:
                best, best_cost = perm, cost
        assign = {perm_j: active[j] for j, perm_j in enumerate(best)}
        swapped = [active[j] for j, perm_j in enumerate(best) if perm_j != j]
        if swapped:
            log["identity_swaps"].append({"frame": i, "swapped": swapped})
        return assign
    # partial set: greedy nearest unassigned anchor, then late-init leftovers
    used = set()
    pairs = []
    for di in range(n):
        for w in active:
            pairs.append((anchor_cost(prev[w], anchors[di]), di, w))
    pairs.sort()
    for _, di, w in pairs:
        if di not in assign and w not in used:
            assign[di] = w
            used.add(w)
    for di in range(n):
        if di not in assign:
            free = [w for w in PEOPLE if w not in used and prev.get(w) is None]
            if free:
                who = free[0]
                assign[di] = who
                used.add(who)
                log["late_inits"].append({"frame": i, "who": who,
                                          "span": round(vspan_kp(dets[di]), 3)})
            else:
                log["dropped_detections"] += 1
    return assign


def main():
    import mediapipe as mp
    from mediapipe.tasks import python as mp_python
    from mediapipe.tasks.python import vision as mp_vision
    from rtmlib import RTMO

    video_path = os.path.join(D, "v2504_h264.mp4")
    cap = cv2.VideoCapture(video_path)
    fps = cap.get(cv2.CAP_PROP_FPS) or FPS
    W = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    H = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    n_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    rtmo = RTMO(RTMO_MODEL, model_input_size=(640, 640), score_thr=SCORE_THR)
    face_opts = mp_vision.FaceLandmarkerOptions(
        base_options=mp_python.BaseOptions(model_asset_path=model_path(D, "face_landmarker.task")),
        running_mode=mp_vision.RunningMode.VIDEO, num_faces=4,
        output_face_blendshapes=True, output_facial_transformation_matrixes=False)
    hand_opts = mp_vision.HandLandmarkerOptions(
        base_options=mp_python.BaseOptions(model_asset_path=model_path(D, "hand_landmarker.task")),
        running_mode=mp_vision.RunningMode.VIDEO, num_hands=8)
    seg_opts = mp_vision.ImageSegmenterOptions(
        base_options=mp_python.BaseOptions(model_asset_path=model_path(D, "selfie_segmenter.tflite")),
        running_mode=mp_vision.RunningMode.VIDEO, output_category_mask=False,
        output_confidence_masks=True)

    rows = {p: {"pose": [], "face": [], "blend": [], "eyes": [], "hands": [], "params": []}
            for p in PEOPLE}
    log = {"frames": n_frames,
           "pose_source": "RTMO-m (rtmo-m_16xb16-600e, 640x640, score_thr 0.3)",
           "init_frame": None, "init_spans": {}, "init_order": [],
           "init_hip_x": {}, "identity_swaps": [], "late_inits": [],
           "dropped_detections": 0, "partial_frames": 0,
           "rtmo_det_none": 0, "face_unassigned": 0, "hand_unassigned": 0}
    for p in PEOPLE:
        log[f"rtmo_det_{p}"] = 0
        log[f"face_det_{p}"] = 0
        log[f"hand_det_{p}"] = 0
    log["rtmo_det_all4"] = 0
    log["rtmo_det_1"] = 0
    log["rtmo_det_3plus"] = 0
    raw = []

    prev = {p: None for p in PEOPLE}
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
            if 0 < len(dets) < 4:
                log["partial_frames"] += 1
            raw.append({"frame": i, "n": len(dets),
                        "dets": [[[round(x, 4), round(y, 4), round(s, 3)] for x, y, s in kp]
                                 for kp in dets]})
            # ---- identity assignment ----
            anchors = [anchor_of(kp) for kp in dets]
            assign = assign_identities(dets, anchors, prev, log, i) if dets else {}
            for di, who in assign.items():
                prev[who] = anchors[di]
            kpts_by = {p: None for p in PEOPLE}
            for di, who in assign.items():
                kpts_by[who] = dets[di]
            for p in PEOPLE:
                if kpts_by[p] is not None:
                    log[f"rtmo_det_{p}"] += 1
            if all(kpts_by[p] is not None for p in PEOPLE):
                log["rtmo_det_all4"] += 1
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
            face_by = {p: None for p in PEOPLE}
            blend_by = {p: None for p in PEOPLE}
            for fi, flm in enumerate(fr.face_landmarks or []):
                nose_tip = (flm[1].x, flm[1].y)
                best, best_d = None, None
                for who in PEOPLE:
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
            for who in PEOPLE:
                if face_by[who] is not None:
                    log[f"face_det_{who}"] += 1

            # hands: 0.15 gate vs RTMO wrists
            hands_by = {p: [] for p in PEOPLE}
            for hi, hl in enumerate(hr.hand_landmarks or []):
                wrist = (hl[0].x, hl[0].y)
                best, best_d = None, None
                for who in PEOPLE:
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
            for who in PEOPLE:
                if hands_by[who]:
                    log[f"hand_det_{who}"] += 1

            for who in PEOPLE:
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
            if i % 120 == 0:
                el = time.time() - t0
                print(f"frame {i}/{n_frames} ({el:.0f}s, {el/i:.2f}s/f) " +
                      " ".join(f"{p}={kpts_by[p] is not None}" for p in PEOPLE),
                      flush=True)
    cap.release()

    for who in PEOPLE:
        write_csv(os.path.join(D, f"v{VID}_pose_{who}.csv"), rows[who]["pose"])
        write_csv(os.path.join(D, f"v{VID}_face_mesh_{who}.csv"), rows[who]["face"])
        write_csv(os.path.join(D, f"v{VID}_face_blendshapes_{who}.csv"), rows[who]["blend"])
        write_csv(os.path.join(D, f"v{VID}_eyes_lips_{who}.csv"), rows[who]["eyes"])
        write_csv(os.path.join(D, f"v{VID}_hands_{who}.csv"), rows[who]["hands"])
        write_csv(os.path.join(D, f"v{VID}_body_params_{who}.csv"), rows[who]["params"])
    log["frames"] = i
    with open(os.path.join(D, f"v{VID}_four_track_rtmo.json"), "w") as f:
        json.dump(log, f, indent=1)
    with open(os.path.join(D, f"v{VID}_pose_rtmo_raw.json"), "w") as f:
        json.dump({"video": f"v{VID}.mp4", "frames": i, "fps": 30, "w": W, "h": H,
                   "frames_data": raw}, f)
    print("TRACK DONE:", json.dumps(log, indent=1))


if __name__ == "__main__":
    main()
