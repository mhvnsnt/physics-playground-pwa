#!/usr/bin/env python3
"""Video 462 full tracker: pose(33) + face(478+52 blendshapes) + hands(2x21) + selfie mask,
plus per-frame body parameters. Every frame at 30 fps. 2D video only — no cm, no 3D depth claims."""
import cv2, csv, os, math, json
import numpy as np
BASE = os.path.dirname(os.path.abspath(__file__))
import mediapipe as mp
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision as mp_vision

VIDEO = os.path.join(BASE, "v470_h264.mp4")
import os as _os
START_F = int(_os.environ.get("FIX_START", "0"))
END_F = int(_os.environ.get("FIX_END", "4506"))  # inclusive; outdoor stretch only
FIX_TAG = _os.environ.get("FIX_TAG", "")
POSE_NAMES = ["nose","l_eye_in","l_eye","l_eye_out","r_eye_in","r_eye","r_eye_out","l_ear","r_ear","l_mouth","r_mouth",
"l_shoulder","r_shoulder","l_elbow","r_elbow","l_wrist","r_wrist","l_pinky","r_pinky","l_index","r_index",
"l_thumb","r_thumb","l_hip","r_hip","l_knee","r_knee","l_ankle","r_ankle","l_heel","r_heel","l_foot","r_foot"]
FACE_KEYS = ["nose_tip","l_eye_outer","l_eye_inner","l_eye_top","l_eye_bot","r_eye_top","r_eye_bot","l_iris","r_iris",
"mouth_l","mouth_r","mouth_top","mouth_bot","mouth_bot2","chin","forehead"]

def dist(a, b):
    return math.hypot(a[0]-b[0], a[1]-b[1]) if a and b else None

def mask_row_widths(mask, y, x_hints=None):
    """mask: bool 2D (H,W). Return (total_width_px, intervals list) at row y."""
    h, w = mask.shape
    if y < 0 or y >= h: return None, []
    row = mask[y]
    xs = np.flatnonzero(row)
    if len(xs) < 10: return None, []
    # intervals of consecutive pixels (allow 3px gaps)
    intervals, start, prev = [], xs[0], xs[0]
    for x in xs[1:]:
        if x - prev > 3:
            intervals.append((int(start), int(prev))); start = x
        prev = x
    intervals.append((int(start), int(prev)))
    intervals = [iv for iv in intervals if iv[1]-iv[0] >= 8]
    if not intervals: return None, []
    return int(intervals[-1][1]-intervals[0][0]), intervals

def main():
    cap = cv2.VideoCapture(VIDEO)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    cap.set(cv2.CAP_PROP_POS_FRAMES, START_F)
    W = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)); H = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    pose_opts = mp_vision.PoseLandmarkerOptions(base_options=mp_python.BaseOptions(model_asset_path="/home/hatch/workspace/video-mocap/pose_landmarker.task"), running_mode=mp_vision.RunningMode.VIDEO, num_poses=2, min_pose_detection_confidence=0.5, min_tracking_confidence=0.5)
    face_opts = mp_vision.FaceLandmarkerOptions(base_options=mp_python.BaseOptions(model_asset_path=os.path.join(BASE, "face_landmarker.task")), running_mode=mp_vision.RunningMode.VIDEO, num_faces=2, output_face_blendshapes=True, output_facial_transformation_matrixes=False)
    hand_opts = mp_vision.HandLandmarkerOptions(base_options=mp_python.BaseOptions(model_asset_path=os.path.join(BASE, "hand_landmarker.task")), running_mode=mp_vision.RunningMode.VIDEO, num_hands=2)
    seg_opts = mp_vision.ImageSegmenterOptions(base_options=mp_python.BaseOptions(model_asset_path=os.path.join(BASE, "selfie_segmenter.tflite")), running_mode=mp_vision.RunningMode.VIDEO, output_category_mask=False, output_confidence_masks=True)
    pose_rows, face_rows, blend_rows, eye_rows, hand_rows, param_rows = [], [], [], [], [], []
    blend_names = None
    with mp_vision.PoseLandmarker.create_from_options(pose_opts) as pose, \
         mp_vision.FaceLandmarker.create_from_options(face_opts) as face, \
         mp_vision.HandLandmarker.create_from_options(hand_opts) as hand, \
         mp_vision.ImageSegmenter.create_from_options(seg_opts) as seg:
        i = START_F
        while True:
            if i > END_F: break
            ok, frame = cap.read()
            if not ok: break
            ts_ms = int(i / fps * 1000)
            mp_img = mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
            pr = pose.detect_for_video(mp_img, ts_ms)
            fr = face.detect_for_video(mp_img, ts_ms)
            hr = hand.detect_for_video(mp_img, ts_ms)
            sr = seg.segment_for_video(mp_img, ts_ms)
            t = round(i / fps, 3)
            # --- pose --- RIGHT-SIDE lead (she stands right of the man in every viewed outdoor two-shot)
            plm = None
            if pr.pose_landmarks:
                cands = []
                for cand in pr.pose_landmarks:
                    tcx = (cand[11].x + cand[12].x) / 2
                    if tcx > 0.5:
                        cands.append((tcx, cand))
                if cands:
                    cands.sort(key=lambda c: -c[0])
                    plm = cands[0][1]
            prow = {"frame": i, "t": t, "detected": 1 if plm else 0}
            if plm:
                for idx, n in enumerate(POSE_NAMES):
                    lm = plm[idx]
                    prow[f"{n}_x"] = round(lm.x, 4); prow[f"{n}_y"] = round(lm.y, 4); prow[f"{n}_z"] = round(lm.z, 4)
                    prow[f"{n}_v"] = round(getattr(lm, "visibility", 1.0), 3)
                hx = (plm[23].x + plm[24].x) / 2; hy = (plm[23].y + plm[24].y) / 2
                sx = (plm[11].x + plm[12].x) / 2; sy = (plm[11].y + plm[12].y) / 2
                prow.update({"hip_cx": round(hx, 4), "hip_cy": round(hy, 4), "sh_cx": round(sx, 4), "sh_cy": round(sy, 4),
                             "torso_lean_deg": round(math.degrees(math.atan2(sx - hx, sy - hy)), 1),
                             "hip_width": round(abs(plm[23].x - plm[24].x), 4),
                             "shoulder_width": round(abs(plm[11].x - plm[12].x), 4),
                             "sh_hip_dy": round(sy - hy, 4)})
            pose_rows.append(prow)
            # --- face --- RIGHT-SIDE lead
            flm = None
            if fr.face_landmarks:
                fcands = []
                for cand in fr.face_landmarks:
                    if cand[1].x > 0.5:
                        fcands.append((cand[1].x, cand))
                if fcands:
                    fcands.sort(key=lambda c: -c[0])
                    flm = fcands[0][1]
            # mutual consistency: pose nose must be near the selected face nose, else pose undetected
            if plm is not None and flm is not None:
                if math.hypot(plm[0].x - flm[1].x, plm[0].y - flm[1].y) > 0.15:
                    plm = None
            frow = {"frame": i, "t": t, "detected": 1 if flm else 0}
            if flm:
                for idx, lm in enumerate(flm):
                    frow[f"lm{idx}_x"] = round(lm.x, 4); frow[f"lm{idx}_y"] = round(lm.y, 4); frow[f"lm{idx}_z"] = round(lm.z, 4)
            face_rows.append(frow)
            fidx = 0
            if flm is not None and fr.face_landmarks:
                for k, cand in enumerate(fr.face_landmarks):
                    if cand is flm:
                        fidx = k; break
            brow = {"frame": i, "t": t, "detected": 1 if (flm is not None and fr.face_blendshapes and fidx < len(fr.face_blendshapes)) else 0}
            if flm is not None and fr.face_blendshapes and fidx < len(fr.face_blendshapes):
                cats = fr.face_blendshapes[fidx]
                if blend_names is None: blend_names = [c.category_name for c in cats]
                for c in cats: brow[c.category_name] = round(c.score, 4)
            blend_rows.append(brow)
            erow = {"frame": i, "t": t, "detected": 1 if flm else 0}
            if flm:
                def P(idx): return (flm[idx].x, flm[idx].y)
                l_eye_w = dist(P(33), P(133)); r_eye_w = dist(P(263), P(362))
                l_c = ((P(33)[0]+P(133)[0])/2, (P(33)[1]+P(133)[1])/2); r_c = ((P(263)[0]+P(362)[0])/2, (P(263)[1]+P(362)[1])/2)
                l_iris = (sum(flm[k].x for k in range(468, 473))/5, sum(flm[k].y for k in range(468, 473))/5)
                r_iris = (sum(flm[k].x for k in range(473, 478))/5, sum(flm[k].y for k in range(473, 478))/5)
                mw = dist(P(61), P(291)); mh = dist(P(13), P(14))
                erow.update({
                    "eye_open_l": round(dist(P(159), P(145)) / l_eye_w, 4) if l_eye_w else "",
                    "eye_open_r": round(dist(P(386), P(374)) / r_eye_w, 4) if r_eye_w else "",
                    "gaze_dx_l": round((l_iris[0]-l_c[0]) / l_eye_w, 4) if l_eye_w else "",
                    "gaze_dy_l": round((l_iris[1]-l_c[1]) / l_eye_w, 4) if l_eye_w else "",
                    "gaze_dx_r": round((r_iris[0]-r_c[0]) / r_eye_w, 4) if r_eye_w else "",
                    "gaze_dy_r": round((r_iris[1]-r_c[1]) / r_eye_w, 4) if r_eye_w else "",
                    "brow_eye_dist_l": round(dist(P(52), P(159)), 4),
                    "brow_eye_dist_r": round(dist(P(282), P(386)), 4),
                    "jaw_open": round(mh, 4), "mouth_width": round(mw, 4),
                    "mouth_open_ratio": round(mh / mw, 4) if mw else "",
                    "smile_l": round(P(61)[1] - (P(13)[1]+P(14)[1])/2, 4),
                    "smile_r": round(P(291)[1] - (P(13)[1]+P(14)[1])/2, 4),
                    "lip_pucker_ratio": round(mw / mh, 3) if mh else "",
                })
                if flm is not None and fr.face_blendshapes and fidx < len(fr.face_blendshapes):
                    d = {c.category_name: round(c.score, 4) for c in fr.face_blendshapes[fidx]}
                    for k in ["eyeBlinkLeft", "eyeBlinkRight", "eyeLookUpLeft", "eyeLookUpRight", "eyeLookDownLeft", "eyeLookDownRight",
                              "eyeLookInLeft", "eyeLookInRight", "eyeLookOutLeft", "eyeLookOutRight", "browInnerUp", "browOuterUpLeft",
                              "browOuterUpRight", "browDownLeft", "browDownRight", "jawOpen", "mouthSmileLeft", "mouthSmileRight",
                              "mouthFrownLeft", "mouthFrownRight", "mouthPucker", "mouthStretchLeft", "mouthStretchRight",
                              "mouthLowerDownLeft", "mouthLowerDownRight", "mouthUpperUpLeft", "mouthUpperUpRight", "cheekPuff"]:
                        erow[k] = d.get(k, "")
            eye_rows.append(erow)
            # --- hands --- RIGHT-SIDE only (her side outdoors)
            _hands = []
            for hl in hr.hand_landmarks:
                if hl and hl[0].x > 0.5:
                    _hands.append(hl)
            hrow = {"frame": i, "t": t, "detected": 1 if _hands else 0, "n_hands": len(_hands)}
            for hi, hl in enumerate(_hands):
                for j, lm in enumerate(hl):
                    hrow[f"hand{hi}_lm{j}_x"] = round(lm.x, 4); hrow[f"hand{hi}_lm{j}_y"] = round(lm.y, 4); hrow[f"hand{hi}_lm{j}_z"] = round(lm.z, 4)
                hrow[f"hand{hi}_label"] = "right-side" 
            hand_rows.append(hrow)
            # --- segmentation + body params ---
            mask = None
            if sr.confidence_masks:
                try:
                    m = sr.confidence_masks[0].numpy_view()
                    mask = (np.asarray(m) > 0.5)
                    if mask.shape != (H, W):
                        mask = cv2.resize(mask.astype(np.uint8), (W, H)).astype(bool)
                except Exception:
                    mask = None
            prow2 = {"frame": i, "t": t, "pose_detected": 1 if plm else 0, "seg_detected": 1 if mask is not None and mask.sum() > 1000 else 0,
                     "frame_w_px": W, "frame_h_px": H}
            def vis(idx): return getattr(plm[idx], "visibility", 0) if plm else 0
            def Y(idx): return int(plm[idx].y * H) if plm else None
            def X(idx): return int(plm[idx].x * W) if plm else None
            if plm:
                prow2["shoulder_width_pose_norm"] = round(abs(plm[11].x - plm[12].x), 4)
                prow2["hip_width_pose_norm"] = round(abs(plm[23].x - plm[24].x), 4)
                prow2["hip_cx"] = prow.get("hip_cx", ""); prow2["hip_cy"] = prow.get("hip_cy", "")
            if mask is not None and prow2["seg_detected"]:
                def row_width(y_px):
                    if y_px is None: return None, []
                    return mask_row_widths(mask, y_px)
                ys = {}
                if plm and vis(11) >= 0.5 and vis(12) >= 0.5: ys["shoulder"] = (Y(11) + Y(12)) // 2
                if plm and vis(23) >= 0.5 and vis(24) >= 0.5: ys["hip"] = (Y(23) + Y(24)) // 2
                if "shoulder" in ys and "hip" in ys:
                    ys["chest"] = (ys["shoulder"] + ys["hip"]) // 2
                    ys["waist"] = ys["shoulder"] + int(0.66 * (ys["hip"] - ys["shoulder"]))
                if "hip" in ys and plm and vis(25) >= 0.5 and vis(26) >= 0.5:
                    ky = (Y(25) + Y(26)) // 2; ys["thigh"] = ys["hip"] + int(0.3 * (ky - ys["hip"]))
                if plm and vis(25) >= 0.5 and vis(26) >= 0.5 and vis(27) >= 0.5 and vis(28) >= 0.5:
                    ky = (Y(25) + Y(26)) // 2; ay = (Y(27) + Y(28)) // 2; ys["calf"] = ky + (ay - ky) // 2
                for name, y_px in ys.items():
                    w_px, intervals = row_width(y_px)
                    if w_px is not None:
                        prow2[f"{name}_width_mask_px"] = w_px
                        prow2[f"{name}_width_mask_norm"] = round(w_px / W, 4)
                        prow2[f"{name}_circ_est_px"] = round(math.pi * w_px, 1)
                if "thigh" in ys:
                    _, intervals = row_width(ys["thigh"])
                    if not intervals:
                        prow2["thigh_gap_px"] = ""
                    elif len(intervals) == 1:
                        prow2["thigh_gap_px"] = 0
                        prow2["thigh_width_combined_px"] = intervals[0][1] - intervals[0][0]
                    else:
                        prow2["thigh_gap_px"] = intervals[1][0] - intervals[0][1]
                        # L/R by knee x
                        for side, kx in [("L", X(25)), ("R", X(26))]:
                            for iv in intervals:
                                if kx is not None and iv[0] <= kx <= iv[1]:
                                    prow2[f"thigh_width_{side}_px"] = iv[1] - iv[0]
            # buttocks: side-profile group video (two subjects facing each other).
            # Buttock profile is visible in side view, but no lobe separation /
            # crack line is discernible in side profile — never inferred as 3D depth.
            prow2["buttock_lobes_visible"] = "NOT VISIBLE as separation line in side profile"
            prow2["buttock_crack_line_present"] = "NOT VISIBLE as separation line in side profile"
            prow2["buttock_view"] = "to be set from frame checks in REPORT.md (single-pose tracker = lead subject only if group)"
            param_rows.append(prow2)
            i += 1
            if i % 60 == 0: print(f"frame {i} pose={bool(plm)} face={bool(flm)} hands={len(_hands)}", flush=True)
    cap.release()
    def write(name, rows):
        keys = []
        for r in rows:
            for k in r:
                if k not in keys: keys.append(k)
        with open(os.path.join(BASE, name), "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=keys); w.writeheader(); w.writerows(rows)
        print(name, len(rows), "rows")
    write(f"v470_pose_fix{FIX_TAG}.csv", pose_rows)
    write(f"v470_face_mesh_fix{FIX_TAG}.csv", face_rows)
    write(f"v470_face_blendshapes_fix{FIX_TAG}.csv", blend_rows)
    write(f"v470_eyes_lips_fix{FIX_TAG}.csv", eye_rows)
    write(f"v470_hands_fix{FIX_TAG}.csv", hand_rows)
    write(f"v470_body_params_fix{FIX_TAG}.csv", param_rows)
    print(json.dumps({"frames": i, "fps": fps, "pose_det": sum(r["detected"] for r in pose_rows),
                      "face_det": sum(r["detected"] for r in face_rows),
                      "hand_frames": sum(1 for r in hand_rows if r["detected"])}))
if __name__ == "__main__":
    main()
