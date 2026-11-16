#!/usr/bin/env python3
"""Video 437 RE-TRACK (fix): pose(33) + face(478+52 blendshapes) + hands(2x21) + selfie mask,
plus per-frame body parameters. Every 2nd frame (15 fps sampling) at 30 fps source. 2D video only — no cm, no 3D depth claims.
FIX vs track437.py: pose num_poses=2 with LEAD-SUBJECT-ONLY selection (face-nose anchor +
temporal continuity, 0.35 swap guard). The original run swapped to the male subject for
segment frames ~194-232; swapped frames are recorded undetected here, never as the lead."""
import cv2, csv, os, math, json
import numpy as np
BASE = os.path.dirname(os.path.abspath(__file__))
import mediapipe as mp
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision as mp_vision

VIDEO = os.path.join(BASE, "v437_seg.mp4")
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
    W = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)); H = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    pose_opts = mp_vision.PoseLandmarkerOptions(base_options=mp_python.BaseOptions(model_asset_path="/home/hatch/workspace/video-mocap/pose_landmarker.task"), running_mode=mp_vision.RunningMode.VIDEO, num_poses=2, min_pose_detection_confidence=0.5, min_tracking_confidence=0.5)
    face_opts = mp_vision.FaceLandmarkerOptions(base_options=mp_python.BaseOptions(model_asset_path=os.path.join(BASE, "face_landmarker.task")), running_mode=mp_vision.RunningMode.VIDEO, num_faces=1, output_face_blendshapes=True, output_facial_transformation_matrixes=False)
    hand_opts = mp_vision.HandLandmarkerOptions(base_options=mp_python.BaseOptions(model_asset_path=os.path.join(BASE, "hand_landmarker.task")), running_mode=mp_vision.RunningMode.VIDEO, num_hands=2)
    seg_opts = mp_vision.ImageSegmenterOptions(base_options=mp_python.BaseOptions(model_asset_path=os.path.join(BASE, "selfie_segmenter.tflite")), running_mode=mp_vision.RunningMode.VIDEO, output_category_mask=False, output_confidence_masks=True)
    pose_rows, face_rows, blend_rows, eye_rows, hand_rows, param_rows = [], [], [], [], [], []
    sel_log = []  # per-frame lead-subject selection diagnostics
    prev_nose, prev_hip = None, None  # last ACCEPTED lead pose (nose xy, hip-centre xy)
    blend_names = None
    with mp_vision.PoseLandmarker.create_from_options(pose_opts) as pose, \
         mp_vision.FaceLandmarker.create_from_options(face_opts) as face, \
         mp_vision.HandLandmarker.create_from_options(hand_opts) as hand, \
         mp_vision.ImageSegmenter.create_from_options(seg_opts) as seg:
        i = 0
        while True:
            ok, frame = cap.read()
            if not ok: break
            if i % 2 == 1:
                i += 1
                continue
            ts_ms = int(i / fps * 1000)
            mp_img = mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
            pr = pose.detect_for_video(mp_img, ts_ms)
            fr = face.detect_for_video(mp_img, ts_ms)
            hr = hand.detect_for_video(mp_img, ts_ms)
            sr = seg.segment_for_video(mp_img, ts_ms)
            t = round(i / fps, 3)
            # --- pose: LEAD-SUBJECT-ONLY selection ---
            # num_poses=2 returns both bodies when both are visible. The lead
            # (woman) is picked per frame by anchor: face-mesh nose tip when a
            # face is detected this frame, else the last accepted pose nose.
            # A candidate is accepted only if its nose is <0.35 (normalised)
            # from the anchor; hip-centre distance to the previous accepted
            # pose breaks ties when two noses are near the anchor. If no
            # candidate passes, the frame is recorded undetected -- a swapped
            # (male) pose is never written as the lead.
            flm_pre = fr.face_landmarks[0] if fr.face_landmarks else None
            anchor = (flm_pre[1].x, flm_pre[1].y) if flm_pre else prev_nose
            anchor_src = "face" if flm_pre else ("prev" if prev_nose else "none")
            cands = pr.pose_landmarks if pr.pose_landmarks else []
            plm, sel = None, {"frame": i, "n_poses": len(cands), "anchor_src": anchor_src,
                              "chosen": None, "nose_d": None, "hip_d": None, "reason": ""}
            if cands:
                scored = []
                for k, cand in enumerate(cands):
                    nd = math.hypot(cand[0].x - anchor[0], cand[0].y - anchor[1]) if anchor else 0.0
                    hc = ((cand[23].x + cand[24].x) / 2, (cand[23].y + cand[24].y) / 2)
                    hd = math.hypot(hc[0] - prev_hip[0], hc[1] - prev_hip[1]) if prev_hip else 0.0
                    scored.append((nd + 0.5 * hd, nd, hd, k, cand, hc))
                scored.sort(key=lambda s: s[0])
                best = scored[0]
                if anchor is None or best[1] < 0.35:
                    plm = best[4]
                    sel.update({"chosen": best[3], "nose_d": round(best[1], 4),
                                "hip_d": round(best[2], 4),
                                "reason": "anchor" if anchor else "first-frame-default"})
                    prev_nose = (plm[0].x, plm[0].y)
                    prev_hip = ((plm[23].x + plm[24].x) / 2, (plm[23].y + plm[24].y) / 2)
                else:
                    sel["reason"] = f"rejected: nearest nose_d={best[1]:.3f} >= 0.35 (swap guard)"
            else:
                sel["reason"] = "no pose returned"
            sel_log.append(sel)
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
            # --- face ---
            flm = fr.face_landmarks[0] if fr.face_landmarks else None
            frow = {"frame": i, "t": t, "detected": 1 if flm else 0}
            if flm:
                for idx, lm in enumerate(flm):
                    frow[f"lm{idx}_x"] = round(lm.x, 4); frow[f"lm{idx}_y"] = round(lm.y, 4); frow[f"lm{idx}_z"] = round(lm.z, 4)
            face_rows.append(frow)
            brow = {"frame": i, "t": t, "detected": 1 if fr.face_blendshapes else 0}
            if fr.face_blendshapes:
                cats = fr.face_blendshapes[0]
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
                if fr.face_blendshapes:
                    d = {c.category_name: round(c.score, 4) for c in fr.face_blendshapes[0]}
                    for k in ["eyeBlinkLeft", "eyeBlinkRight", "eyeLookUpLeft", "eyeLookUpRight", "eyeLookDownLeft", "eyeLookDownRight",
                              "eyeLookInLeft", "eyeLookInRight", "eyeLookOutLeft", "eyeLookOutRight", "browInnerUp", "browOuterUpLeft",
                              "browOuterUpRight", "browDownLeft", "browDownRight", "jawOpen", "mouthSmileLeft", "mouthSmileRight",
                              "mouthFrownLeft", "mouthFrownRight", "mouthPucker", "mouthStretchLeft", "mouthStretchRight",
                              "mouthLowerDownLeft", "mouthLowerDownRight", "mouthUpperUpLeft", "mouthUpperUpRight", "cheekPuff"]:
                        erow[k] = d.get(k, "")
            eye_rows.append(erow)
            # --- hands ---
            hrow = {"frame": i, "t": t, "detected": 1 if hr.hand_landmarks else 0, "n_hands": len(hr.hand_landmarks)}
            for hi, hl in enumerate(hr.hand_landmarks):
                for j, lm in enumerate(hl):
                    hrow[f"hand{hi}_lm{j}_x"] = round(lm.x, 4); hrow[f"hand{hi}_lm{j}_y"] = round(lm.y, 4); hrow[f"hand{hi}_lm{j}_z"] = round(lm.z, 4)
                if hr.handedness and hi < len(hr.handedness):
                    hrow[f"hand{hi}_label"] = hr.handedness[hi][0].category_name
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
            # Buttock visibility to be set from frame checks in REPORT.md; no 3D depth inferred from 2D. /
            # crack line is discernible in side profile — never inferred as 3D depth.
            prow2["buttock_lobes_visible"] = "to be set from frame checks in REPORT.md"
            prow2["buttock_crack_line_present"] = "to be set from frame checks in REPORT.md"
            prow2["buttock_view"] = "to be set from frame checks in REPORT.md (single-pose tracker = lead subject only if group)"
            param_rows.append(prow2)
            i += 1
            if i % 60 == 0: print(f"frame {i} pose={bool(plm)} face={bool(flm)} hands={len(hr.hand_landmarks)}", flush=True)
    cap.release()
    def write(name, rows):
        keys = []
        for r in rows:
            for k in r:
                if k not in keys: keys.append(k)
        with open(os.path.join(BASE, name), "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=keys); w.writeheader(); w.writerows(rows)
        print(name, len(rows), "rows")
    write("v437_pose_fix.csv", pose_rows)
    write("v437_face_mesh_fix.csv", face_rows)
    write("v437_face_blendshapes_fix.csv", blend_rows)
    write("v437_eyes_lips_fix.csv", eye_rows)
    write("v437_hands_fix.csv", hand_rows)
    write("v437_body_params_fix.csv", param_rows)
    with open(os.path.join(BASE, "selection_log.json"), "w") as f:
        json.dump(sel_log, f, indent=1)
    print("selection_log.json", len(sel_log), "rows; rejected:",
          sum(1 for s in sel_log if s["chosen"] is None))
    print(json.dumps({"frames": i, "fps": fps, "pose_det": sum(r["detected"] for r in pose_rows),
                      "face_det": sum(r["detected"] for r in face_rows),
                      "hand_frames": sum(1 for r in hand_rows if r["detected"])}))
if __name__ == "__main__":
    main()
