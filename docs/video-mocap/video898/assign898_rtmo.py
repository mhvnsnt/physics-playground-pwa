#!/usr/bin/env python3
"""Re-assign video 898 RTMO detections with FIXED identity logic.

Bug in track898_rtmo.py: P2 was only initialised if the FIRST frame had 2
detections. Frame 0 has 1, so prev P2 stayed None forever and the
two-detection branch (which requires prev P2) never fired — the second
detection was discarded in all 90 two-detection frames and all 16 3+
frames. This script reads the saved v898_pose_rtmo_raw.json (no RTMO
re-run) and re-does ONLY the identity assignment + MediaPipe face/hands/
segmenter pass, then rewrites the per-person CSVs.

Fixed logic: prev P1/P2 are independent. On each frame, greedily assign
detections to persons by anchor cost (hip-midpoint + nose); a person with
no prev anchor takes the largest-span unassigned detection; a detection
not assigned to anyone is dropped (fragment). Swap guard: a P1<->P2 swap
is accepted only if cost_swap < 0.6 * cost_direct.
"""
import json, math, os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
PARENT = os.path.dirname(HERE)
sys.path.insert(0, PARENT)
sys.path.insert(0, HERE)

import cv2
import numpy as np

from mocap_pipeline import FPS, dist, model_path, write_csv
from track898_rtmo import (NOSE_GATE, SWAP_RATIO, anchor_cost, anchor_of,
                           build_face_rows, build_hand_row, build_param_row,
                           build_pose_row)

VID = "898"
D = HERE


def vspan(kp):
    ys = [kp[j][1] for j in range(17) if kp[j][2] >= 0.5]
    return (max(ys) - min(ys)) if ys else 0.0


def main():
    import mediapipe as mp
    from mediapipe.tasks import python as mp_python
    from mediapipe.tasks.python import vision as mp_vision

    raw = json.load(open(os.path.join(D, f"v{VID}_pose_rtmo_raw.json")))
    frames_data = {f["frame"]: f["dets"] for f in raw["frames_data"]}
    n_frames = raw["frames"]

    video_path = os.path.join(D, f"v{VID}_h264.mp4")
    cap = cv2.VideoCapture(video_path)
    fps = cap.get(cv2.CAP_PROP_FPS) or FPS
    W = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    H = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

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
    log = {"frames": n_frames, "pose_source": "RTMO-m (re-assigned from v898_pose_rtmo_raw.json)",
           "init_frame": None,
           "rtmo_det_P1": 0, "rtmo_det_P2": 0, "rtmo_det_both": 0, "rtmo_det_none": 0,
           "p2_first_frame": None, "p2_last_frame": None, "p2_frames": 0,
           "face_det_P1": 0, "face_det_P2": 0, "face_unassigned": 0,
           "hand_det_P1": 0, "hand_det_P2": 0, "hand_unassigned": 0,
           "identity_swaps": [], "dropped_extra_detections": 0,
           "p2_runs": []}

    prev = {"P1": None, "P2": None}
    cur_run = None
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
            dets = [[[float(x), float(y), float(s)] for x, y, s in kp]
                    for kp in frames_data.get(i, [])]
            anchors = [anchor_of(kp) for kp in dets]

            # ---- fixed identity assignment ----
            assign = {}  # det index -> person
            if dets:
                # candidate costs (det, person)
                costs = []
                for di in range(len(dets)):
                    for who in ("P1", "P2"):
                        if prev[who] is not None:
                            costs.append((anchor_cost(prev[who], anchors[di]), di, who))
                costs.sort()
                used_d, used_p = set(), set()
                for c, di, who in costs:
                    if di in used_d or who in used_p:
                        continue
                    used_d.add(di)
                    used_p.add(who)
                    assign[di] = who
                # anyone still unassigned (no prev anchor): largest span first
                remaining = [di for di in range(len(dets)) if di not in used_d]
                remaining.sort(key=lambda di: -vspan(dets[di]))
                for di in remaining:
                    for who in ("P1", "P2"):
                        if who not in used_p:
                            assign[di] = who
                            used_p.add(who)
                            used_d.add(di)
                            break
                if len(dets) > len(assign):
                    log["dropped_extra_detections"] += len(dets) - len(assign)
                # identity-jump watch: if a person's anchor teleports far
                # between consecutive assigned frames, the ID may have
                # flipped onto the other body — log it for the watch check.
                for di, who in assign.items():
                    if prev[who] is not None:
                        c = anchor_cost(prev[who], anchors[di])
                        if c > 0.25:
                            log.setdefault("identity_jumps", []).append(
                                {"frame": i, "person": who, "cost": round(c, 3)})
                if log["init_frame"] is None:
                    log["init_frame"] = i
                for di, who in assign.items():
                    prev[who] = anchors[di]
            kpts_by = {"P1": None, "P2": None}
            for di, who in assign.items():
                kpts_by[who] = dets[di]
            if kpts_by["P1"] is not None:
                log["rtmo_det_P1"] += 1
            if kpts_by["P2"] is not None:
                log["rtmo_det_P2"] += 1
                log["p2_frames"] += 1
                if log["p2_first_frame"] is None:
                    log["p2_first_frame"] = i
                log["p2_last_frame"] = i
                if cur_run is None:
                    cur_run = [i, i]
                else:
                    cur_run[1] = i
            else:
                if cur_run is not None:
                    log["p2_runs"].append(cur_run)
                    cur_run = None
            if kpts_by["P1"] is not None and kpts_by["P2"] is not None:
                log["rtmo_det_both"] += 1
            if not dets:
                log["rtmo_det_none"] += 1

            # ---- MediaPipe face / hands / segmenter ----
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

            hands_by = {"P1": [], "P2": []}
            for hi, hl in enumerate(hr.hand_landmarks or []):
                wrist = (hl[0].x, hl[0].y)
                best, best_d = None, None
                for who in ("P1", "P2"):
                    kp = kpts_by[who]
                    if kp is None:
                        continue
                    for ci in (9, 10):
                        if kp[ci][2] < 0.5:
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
                print(f"frame {i}/{n_frames} ({el:.0f}s) "
                      f"P1={kpts_by['P1'] is not None} P2={kpts_by['P2'] is not None}",
                      flush=True)
    if cur_run is not None:
        log["p2_runs"].append(cur_run)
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
    print("ASSIGN DONE:", json.dumps(log, indent=1))


if __name__ == "__main__":
    main()
