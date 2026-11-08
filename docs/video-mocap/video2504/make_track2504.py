import re
src = open("../video898/track898_two.py").read()
# Extract helper builders: from "def hip_mid" up to (not incl.) "def main():"
start = src.index("def hip_mid")
end = src.index("def main():")
helpers = src[start:end]

header = '''#!/usr/bin/env python3
"""Four-person track for video 2504 (group frog clip, reel 1581365837081942).

The standard v3 pipeline is single-person only (num_poses=1). This clip has
FOUR women squatting outdoors around a frog, heavily occluded/entangled, so
this script tracks ALL FOUR with MediaPipe num_poses=4 / num_faces=4 /
num_hands=8 and stable per-person IDs, then writes per-person raw CSVs in
the EXACT column format of mocap_pipeline.stage_track, so the standard
stages (clean, recover, regions, overlay, gate) can run per person via the
driver run2504_four.py with vid 2504_P1..2504_P4. pose_recover is SKIPPED:
it re-runs single-person MediaPipe pose and would corrupt the other
people's gaps (same reason as 898).

Identity rules (two-shot rule, generalised to four):
- Init: largest vertical landmark span first (P1 largest ... P4 smallest).
  Init frame + spans + left-to-right hip order are logged so each ID can be
  described (red-haired centre, white-top left, blonde black-shorts right,
  blonde white centre-back).
- Continuity: brute-force all permutations of detected anchors vs previous
  anchors, min total anchor cost wins. A swap (best permutation !=
  identity) is logged with the frame number.
- Partial detections: each detection goes to the nearest unassigned previous
  anchor (greedy); a person with no detection this frame keeps detected=0.
- Face -> person only when the face-mesh nose tip (lm1) is within 0.15
  normalised of that person's pose nose. Otherwise unassigned (never a guess).
- Hand -> person only when the hand wrist (lm0) is within 0.15 normalised
  of that person's pose wrist (15/16). Otherwise unassigned.
- detected=0 stays 0. Nothing is filled.
"""
import itertools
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

VID = "2504"
D = HERE
PEOPLE = ("P1", "P2", "P3", "P4")
NOSE_GATE = 0.15   # normalised, face/hand assignment gate (two-shot rule)


'''

main = '''
def assign_identities(detected, anchors, prev):
    """Return {det_idx: who}. detected: list of pose landmark lists;
    anchors: list of (hip_mid, nose) per detection; prev: {who: anchor}."""
    n = len(detected)
    active = [w for w in PEOPLE if prev.get(w) is not None]
    assign = {}
    if not active:
        # init: largest vertical span first
        spans = [vspan(plm) for plm in detected]
        order = sorted(range(n), key=lambda k: -spans[k])
        for rank, di in enumerate(order):
            if rank < len(PEOPLE):
                assign[di] = PEOPLE[rank]
        return assign, {"init_spans": {f"det{k}": round(spans[k], 3) for k in range(n)},
                        "init_order": [PEOPLE[rank] for rank, di in enumerate(order)]}
    if n == len(active):
        # full set: brute-force permutations, min total cost
        best, best_cost = None, None
        for perm in itertools.permutations(range(n)):
            # perm[j] = detection index assigned to active[j]
            cost = sum(anchor_cost(prev[active[j]], anchors[perm[j]]) for j in range(n))
            if best_cost is None or cost < best_cost:
                best, best_cost = perm, cost
        ident = {perm_j: active[j] for j, perm_j in enumerate(best)}
        swapped = [active[j] for j, perm_j in enumerate(best) if perm_j != j]
        return ident, {"swapped": swapped} if swapped else {}
    # partial set: greedy nearest unassigned anchor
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
    return assign, {}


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
        running_mode=mp_vision.RunningMode.VIDEO, num_poses=4,
        min_pose_detection_confidence=0.5, min_tracking_confidence=0.5)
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
    log = {"frames": 0, "init_frame": None, "init_spans": {}, "init_order": [],
           "init_hip_x": {}, "identity_swaps": [], "partial_frames": 0}
    for p in PEOPLE:
        log[f"pose_det_{p}"] = 0
        log[f"face_det_{p}"] = 0
        log[f"hand_det_{p}"] = 0
    log["pose_det_all4"] = 0
    log["pose_det_none"] = 0
    log["face_unassigned"] = 0
    log["hand_unassigned"] = 0

    prev = {p: None for p in PEOPLE}   # anchors
    i = 0
    with mp_vision.PoseLandmarker.create_from_options(pose_opts) as pose, \\
         mp_vision.FaceLandmarker.create_from_options(face_opts) as face, \\
         mp_vision.HandLandmarker.create_from_options(hand_opts) as hand, \\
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

            detected = list(pr.pose_landmarks)  # 0..4 poses
            anchors = [pose_anchor(plm) for plm in detected]
            assign, info = assign_identities(detected, anchors, prev)
            if "init_spans" in info:
                log["init_frame"] = i
                log["init_spans"] = info["init_spans"]
                log["init_order"] = info["init_order"]
                # left-to-right hip order at init, for human description
                hx = {assign[di]: round(anchors[di][0][0], 3) for di in assign}
                log["init_hip_x"] = dict(sorted(hx.items(), key=lambda kv: kv[1]))
            if info.get("swapped"):
                log["identity_swaps"].append({"frame": i, "swapped": info["swapped"]})
            if 0 < len(detected) < 4:
                log["partial_frames"] += 1
            for di, who in assign.items():
                prev[who] = anchors[di]
            plm_by = {p: None for p in PEOPLE}
            for di, who in assign.items():
                plm_by[who] = detected[di]
            for p in PEOPLE:
                if plm_by[p] is not None:
                    log[f"pose_det_{p}"] += 1
            if all(plm_by[p] is not None for p in PEOPLE):
                log["pose_det_all4"] += 1
            if not detected:
                log["pose_det_none"] += 1

            # ---- mask (one segmenter mask, all people merged) ----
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
            face_by = {p: None for p in PEOPLE}
            blend_by = {p: None for p in PEOPLE}
            for fi, flm in enumerate(fr.face_landmarks or []):
                nose_tip = (flm[1].x, flm[1].y)
                best, best_d = None, None
                for who in PEOPLE:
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
            for who in PEOPLE:
                if face_by[who] is not None:
                    log[f"face_det_{who}"] += 1

            # ---- hands: assign by 0.15 wrist gate ----
            hands_by = {p: [] for p in PEOPLE}
            for hi, hl in enumerate(hr.hand_landmarks or []):
                wrist = (hl[0].x, hl[0].y)
                best, best_d = None, None
                for who in PEOPLE:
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
            for who in PEOPLE:
                if hands_by[who]:
                    log[f"hand_det_{who}"] += 1

            # ---- build per-person rows ----
            for who in PEOPLE:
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
            if i % 120 == 0:
                print(f"frame {i} poses={len(detected)} " +
                      " ".join(f"{p}={plm_by[p] is not None}" for p in PEOPLE), flush=True)
    cap.release()

    for who in PEOPLE:
        write_csv(os.path.join(D, f"v{VID}_pose_{who}.csv"), rows[who]["pose"])
        write_csv(os.path.join(D, f"v{VID}_face_mesh_{who}.csv"), rows[who]["face"])
        write_csv(os.path.join(D, f"v{VID}_face_blendshapes_{who}.csv"), rows[who]["blend"])
        write_csv(os.path.join(D, f"v{VID}_eyes_lips_{who}.csv"), rows[who]["eyes"])
        write_csv(os.path.join(D, f"v{VID}_hands_{who}.csv"), rows[who]["hands"])
        write_csv(os.path.join(D, f"v{VID}_body_params_{who}.csv"), rows[who]["params"])
    log["frames"] = i
    with open(os.path.join(D, f"v{VID}_four_track.json"), "w") as f:
        json.dump(log, f, indent=1)
    print("TRACK DONE:", json.dumps(log, indent=1))


if __name__ == "__main__":
    main()
'''

out = header + helpers + main
open("track2504_four.py", "w").write(out)
print("written", len(out), "bytes")
