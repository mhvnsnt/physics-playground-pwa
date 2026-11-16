#!/usr/bin/env python3
"""Video 454 opening lock-on fix: re-track frames 0-60 with three variants.

Variants:
  A: VIDEO mode, low thresholds (0.3/0.3), forward 0->60
  B: VIDEO mode, default thresholds (0.5/0.5), BACKWARD 60->0 (seeded from stable f60)
  C: IMAGE mode, detection 0.3, per-frame (no tracking state)

Writes lockfix/<variant>_pose.csv etc. (pose, face, hands, body_params) for
frames 0-60 only. A separate selection step splices the best per-frame rows
into the canonical CSVs. Face/hands are tracked in all variants to CHECK
whether they lock earlier; only accepted if the mesh lands on her face/hand.
"""
import cv2, csv, os, math, json
import numpy as np
BASE = "/home/hatch/workspace/video-mocap/video454"
OUT = os.path.join(BASE, "lockfix")
os.makedirs(OUT, exist_ok=True)
import mediapipe as mp
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision as mp_vision

VIDEO = os.path.join(BASE, "v454.mp4")
POSE_NAMES = ["nose","l_eye_in","l_eye","l_eye_out","r_eye_in","r_eye","r_eye_out","l_ear","r_ear","l_mouth","r_mouth",
"l_shoulder","r_shoulder","l_elbow","r_elbow","l_wrist","r_wrist","l_pinky","r_pinky","l_index","r_index",
"l_thumb","r_thumb","l_hip","r_hip","l_knee","r_knee","l_ankle","r_ankle","l_heel","r_heel","l_foot","r_foot"]
END = 60

def mask_row_widths(mask, y, x_hints=None):
    h, w = mask.shape
    if y < 0 or y >= h: return None, []
    row = mask[y]
    xs = np.flatnonzero(row)
    if len(xs) < 10: return None, []
    intervals, start, prev = [], xs[0], xs[0]
    for x in xs[1:]:
        if x - prev > 3:
            intervals.append((int(start), int(prev))); start = x
        prev = x
    intervals.append((int(start), int(prev)))
    intervals = [iv for iv in intervals if iv[1]-iv[0] >= 8]
    if not intervals: return None, []
    return int(intervals[-1][1]-intervals[0][0]), intervals

def pose_row(i, t, plm):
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
    return prow

def face_row(i, t, flm):
    frow = {"frame": i, "t": t, "detected": 1 if flm else 0}
    if flm:
        for idx, lm in enumerate(flm):
            frow[f"lm{idx}_x"] = round(lm.x, 4); frow[f"lm{idx}_y"] = round(lm.y, 4); frow[f"lm{idx}_z"] = round(lm.z, 4)
    return frow

def hand_row(i, t, hr):
    hrow = {"frame": i, "t": t, "detected": 1 if hr.hand_landmarks else 0, "n_hands": len(hr.hand_landmarks)}
    for hi, hl in enumerate(hr.hand_landmarks):
        for j, lm in enumerate(hl):
            hrow[f"hand{hi}_lm{j}_x"] = round(lm.x, 4); hrow[f"hand{hi}_lm{j}_y"] = round(lm.y, 4); hrow[f"hand{hi}_lm{j}_z"] = round(lm.z, 4)
        if hr.handedness and hi < len(hr.handedness):
            hrow[f"hand{hi}_label"] = hr.handedness[hi][0].category_name
    return hrow

def param_row(i, t, plm, mask, W, H):
    prow2 = {"frame": i, "t": t, "pose_detected": 1 if plm else 0, "seg_detected": 1 if mask is not None and mask.sum() > 1000 else 0,
             "frame_w_px": W, "frame_h_px": H}
    def vis(idx): return getattr(plm[idx], "visibility", 0) if plm else 0
    def Y(idx): return int(plm[idx].y * H) if plm else None
    def X(idx): return int(plm[idx].x * W) if plm else None
    if plm:
        prow2["shoulder_width_pose_norm"] = round(abs(plm[11].x - plm[12].x), 4)
        prow2["hip_width_pose_norm"] = round(abs(plm[23].x - plm[24].x), 4)
        prow2["hip_cx"] = round((plm[23].x + plm[24].x) / 2, 4); prow2["hip_cy"] = round((plm[23].y + plm[24].y) / 2, 4)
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
                for side, kx in [("L", X(25)), ("R", X(26))]:
                    for iv in intervals:
                        if kx is not None and iv[0] <= kx <= iv[1]:
                            prow2[f"thigh_width_{side}_px"] = iv[1] - iv[0]
    prow2["buttock_lobes_visible"] = "NOT VISIBLE as separation line in side profile"
    prow2["buttock_crack_line_present"] = "NOT VISIBLE as separation line in side profile"
    prow2["buttock_view"] = "to be set from frame checks in REPORT.md (single-pose tracker = lead subject only if group)"
    return prow2

def load_frames():
    cap = cv2.VideoCapture(VIDEO)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    W = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)); H = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    frames = []
    i = 0
    while i <= END:
        ok, frame = cap.read()
        if not ok: break
        frames.append(frame)
        i += 1
    cap.release()
    return frames, fps, W, H

def run_variant(name, frames, fps, W, H, mode, pdc, ptc, order):
    pose_opts = mp_vision.PoseLandmarkerOptions(
        base_options=mp_python.BaseOptions(model_asset_path="/home/hatch/workspace/video-mocap/pose_landmarker.task"),
        running_mode=mode, num_poses=1,
        min_pose_detection_confidence=pdc, min_tracking_confidence=ptc)
    face_opts = mp_vision.FaceLandmarkerOptions(
        base_options=mp_python.BaseOptions(model_asset_path=os.path.join(BASE, "face_landmarker.task")),
        running_mode=mode, num_faces=1, output_face_blendshapes=True, output_facial_transformation_matrixes=False)
    hand_opts = mp_vision.HandLandmarkerOptions(
        base_options=mp_python.BaseOptions(model_asset_path=os.path.join(BASE, "hand_landmarker.task")),
        running_mode=mode, num_hands=2)
    seg_opts = mp_vision.ImageSegmenterOptions(
        base_options=mp_python.BaseOptions(model_asset_path=os.path.join(BASE, "selfie_segmenter.tflite")),
        running_mode=mode, output_category_mask=False, output_confidence_masks=True)
    pose_rows, face_rows, hand_rows, param_rows = {}, {}, {}, {}
    with mp_vision.PoseLandmarker.create_from_options(pose_opts) as pose, \
         mp_vision.FaceLandmarker.create_from_options(face_opts) as face, \
         mp_vision.HandLandmarker.create_from_options(hand_opts) as hand, \
         mp_vision.ImageSegmenter.create_from_options(seg_opts) as seg:
        for k, fi in enumerate(order):
            frame = frames[fi]
            mp_img = mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
            t = round(fi / fps, 3)
            if mode == mp_vision.RunningMode.VIDEO:
                ts = int(k / fps * 1000)
                pr = pose.detect_for_video(mp_img, ts)
                fr = face.detect_for_video(mp_img, ts)
                hr = hand.detect_for_video(mp_img, ts)
                sr = seg.segment_for_video(mp_img, ts)
            else:
                pr = pose.detect(mp_img)
                fr = face.detect(mp_img)
                hr = hand.detect(mp_img)
                sr = seg.segment(mp_img)
            plm = pr.pose_landmarks[0] if pr.pose_landmarks else None
            flm = fr.face_landmarks[0] if fr.face_landmarks else None
            mask = None
            if sr.confidence_masks:
                try:
                    m = sr.confidence_masks[0].numpy_view()
                    mask = (np.asarray(m) > 0.5)
                    if mask.shape != (H, W):
                        mask = cv2.resize(mask.astype(np.uint8), (W, H)).astype(bool)
                except Exception:
                    mask = None
            pose_rows[fi] = pose_row(fi, t, plm)
            face_rows[fi] = face_row(fi, t, flm)
            hand_rows[fi] = hand_row(fi, t, hr)
            param_rows[fi] = param_row(fi, t, plm, mask, W, H)
    def write(fname, rows):
        keys = []
        for fi in sorted(rows):
            for k in rows[fi]:
                if k not in keys: keys.append(k)
        with open(os.path.join(OUT, fname), "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=keys); w.writeheader()
            for fi in sorted(rows): w.writerow(rows[fi])
    write(f"{name}_pose.csv", pose_rows)
    write(f"{name}_face.csv", face_rows)
    write(f"{name}_hands.csv", hand_rows)
    write(f"{name}_body_params.csv", param_rows)
    pd = sum(1 for r in pose_rows.values() if r["detected"])
    fd = sum(1 for r in face_rows.values() if r["detected"])
    hd = sum(1 for r in hand_rows.values() if r["detected"])
    print(f"{name}: pose {pd}/61 face {fd}/61 hands {hd}/61")

def main():
    frames, fps, W, H = load_frames()
    print(f"loaded {len(frames)} frames {W}x{H} @{fps}")
    fwd = list(range(0, END + 1))
    bwd = list(range(END, -1, -1))
    run_variant("A_fwd_low", frames, fps, W, H, mp_vision.RunningMode.VIDEO, 0.3, 0.3, fwd)
    run_variant("B_bwd", frames, fps, W, H, mp_vision.RunningMode.VIDEO, 0.5, 0.5, bwd)
    run_variant("C_image", frames, fps, W, H, mp_vision.RunningMode.IMAGE, 0.3, 0.5, fwd)
    print("done")

if __name__ == "__main__":
    main()
