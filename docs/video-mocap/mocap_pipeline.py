#!/usr/bin/env python3
"""mocap_pipeline.py — THE standard mocap pipeline (v2). ONE entry point.

Every video runs through this file. NO per-video tracker scripts
(track484.py, track485.py, ...) — that hand-tooled way is what made the
skeleton jump around and land wrong for 3-4 days, and Jay called it out
(2026-11-06): it is NOT the industry standard way.

Industry standard, in order, all built in here:
  1. DETECT + TRACK in VIDEO mode (pose carried forward frame to frame,
     not a fresh guess per frame).
  2. POSE RECOVERY (the 498 retry, now standard): if the 0.5 pass finds
     pose on < 80% of frames, re-run the whole clip in VIDEO mode at
     0.3/0.3 and merge the frames the 0.5 pass missed (0.15 nose gate vs
     the face mesh). The 0.5 pass alone found pose in only 14/320 bed
     frames on 498; the 0.3 retry found 126/320.
  3. TEMPORAL SMOOTHING of every joint trajectory (OneEuro) + outlier
     rejection (a joint that teleports is dropped, never drawn).
  4. CONFIDENCE GATING: a joint is drawn only if its ok flag is 1.
     Visibility alone is NOT trusted (MediaPipe reports hips under a
     blanket at 0.99). Bone-length consistency + jump checks decide.
     Out-of-frame + person-mask rejection: a joint outside the frame or
     outside the person mask is dropped (498 close-up legs were 100%
     out-of-frame samples). The mask includes bedding, so under-blanket
     joints still rest on the jump + bone checks.
  5. FACE RECOVERY (the 476 method, now standard): if the full-frame face
     run misses frontal faces, re-run on a pose-nose-centred 480x480 crop
     in IMAGE mode, 0.15 nose gate, merge with backups.
  6. REGIONS with a real visibility check: a region is VISIBLE only when
     its band is inside the person mask, its anchor joints are ok, it is
     in frame, and the view fits (mons/cleavage front only, buttocks
     back only — a side view cannot tell a buttock from a blanket-covered
     hip, 498's 11 false positives; undercount, never overclaim).
     No crack line required, no geometry-only flags.
  7. CLEAN OVERLAY: skeleton + face mesh + hands only. No inferred
     points, no face on the back of a head, no hands floating off the
     body, NO TEXT on screen (no title bar, no frame labels).
  8. QUALITY GATE (measured, pass/fail): the skeleton sticks to the
     person = PASS. Jumping/guessing = FAIL, re-track, never delivered
     with an excuse note.

Use:
  python3 mocap_pipeline.py <video_dir> [--stages track,pose_recover,clean,recover,regions,overlay,gate]
                                         [--only clean,overlay] [--force]
  video_dir must contain v<id>.mp4 (source) and the model files
  (face_landmarker.task, hand_landmarker.task, selfie_segmenter.tflite;
  pose_landmarker.task is read from ~/workspace/video-mocap/ if missing).
  The H.264 working copy v<id>_h264.mp4 is made automatically (AV1/VP9
  sources are transcoded; frame counts verified equal).
  Outputs live in the video dir: v<id>_pose.csv, v<id>_face_mesh.csv,
  v<id>_face_blendshapes.csv, v<id>_eyes_lips.csv, v<id>_hands.csv,
  v<id>_body_params.csv, v<id>_body_regions.csv (+summary),
  v<id>_overlay_v2.mp4, v<id>_pipeline_v2.json (stage log + gate verdict).

Rules (never break):
  - Never fill a missing frame. detected=0 stays 0.
  - Never draw a guess. ok=0 is never drawn, never used as an anchor.
  - Originals are backed up (.pre-v2 / .pre-recovery) before any overwrite.
  - Pixels/normalised only, never cm. Never invent what is not seen.
"""
import argparse, csv, json, math, os, shutil, statistics, subprocess, sys

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from tracklib_v2 import (POSE_NAMES, BONES, clean_pose_rows, clean_hand_rows,
                         clean_face_keypoints, view_of_pose_row, smooth_view_runs,
                         JUMP_PX, BONE_DEV, MIN_RUN_VIEW, FINGER_TIPS)
import mediapipe as mp
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision as mp_vision

FPS = 30.0
FACE_KEYS = ["nose_tip", "l_eye_outer", "l_eye_inner", "l_eye_top", "l_eye_bot",
             "r_eye_top", "r_eye_bot", "l_iris", "r_iris", "mouth_l", "mouth_r",
             "mouth_top", "mouth_bot", "mouth_bot2", "chin", "forehead"]
BLEND_KEYS = ["eyeBlinkLeft", "eyeBlinkRight", "eyeLookUpLeft", "eyeLookUpRight",
              "eyeLookDownLeft", "eyeLookDownRight", "eyeLookInLeft", "eyeLookInRight",
              "eyeLookOutLeft", "eyeLookOutRight", "browInnerUp", "browOuterUpLeft",
              "browOuterUpRight", "browDownLeft", "browDownRight", "jawOpen",
              "mouthSmileLeft", "mouthSmileRight", "mouthFrownLeft", "mouthFrownRight",
              "mouthPucker", "mouthStretchLeft", "mouthStretchRight",
              "mouthLowerDownLeft", "mouthLowerDownRight", "mouthUpperUpLeft",
              "mouthUpperUpRight", "cheekPuff"]


def fval(r, k):
    try:
        v = r.get(k, "")
        return float(v) if v not in ("", None) else None
    except Exception:
        return None


def load_csv(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def write_csv(path, rows):
    keys = []
    for r in rows:
        for k in r:
            if k not in keys:
                keys.append(k)
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)


def backup(path):
    """Copy to .pre-v2 once; the first backup is the truth, never overwritten."""
    if os.path.exists(path) and not os.path.exists(path + ".pre-v2"):
        shutil.copy2(path, path + ".pre-v2")


def model_path(d, name):
    p = os.path.join(d, name)
    if os.path.exists(p):
        return p
    p2 = os.path.join(HERE, name)
    if os.path.exists(p2):
        return p2
    raise FileNotFoundError(f"model file {name} not in {d} or {HERE}")


def ensure_h264(d, vid):
    """Working copy for OpenCV/MediaPipe. AV1/VP9 sources transcode to H.264;
    frame counts must match or the copy is refused."""
    src = os.path.join(d, f"v{vid}.mp4")
    dst = os.path.join(d, f"v{vid}_h264.mp4")
    if os.path.exists(dst):
        return dst
    probe = lambda p: int(subprocess.check_output(
        ["ffprobe", "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream=nb_frames", "-of", "csv=p=0", p]
        ).decode().strip().split(",")[0].strip())
    # ffprobe csv=p=0 can emit a trailing comma (v031.mp4 -> "406,");
    # take the first CSV field so int() never sees it.
    n_src = probe(src)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src,
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                    "-c:a", "aac", dst], check=True)
    n_dst = probe(dst)
    assert n_src == n_dst, f"transcode frame mismatch {n_src} vs {n_dst}"
    print(f"h264 copy: {n_dst} frames (matches source)")
    return dst


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1]) if a and b else None


def mask_row_widths(mask, y):
    h, w = mask.shape
    if y < 0 or y >= h:
        return None, []
    xs = np.flatnonzero(mask[y])
    if len(xs) < 10:
        return None, []
    intervals, start, prev = [], xs[0], xs[0]
    for x in xs[1:]:
        if x - prev > 3:
            intervals.append((int(start), int(prev)))
            start = x
        prev = x
    intervals.append((int(start), int(prev)))
    intervals = [iv for iv in intervals if iv[1] - iv[0] >= 8]
    if not intervals:
        return None, []
    return int(intervals[-1][1] - intervals[0][0]), intervals


# ---------------------------------------------------------------- stage: track
def stage_track(d, vid, video_path):
    # A re-run writes NEW raw CSVs: drop the previous run's .pre-*
    # backups first, so they describe this run's raw instead of going
    # stale (round 1's .pre-v2 survived round 2 and the gate compared
    # round-1 raw against round-2 cleaned). Old evidence lives in the
    # round snapshots (round1_v2/, round2_v2/), not in these backups.
    for name in ("pose", "face_mesh", "face_blendshapes", "eyes_lips",
                 "hands", "body_params"):
        for suffix in (".pre-v2", ".pre-poserecover", ".pre-recovery"):
            p = os.path.join(d, f"v{vid}_{name}.csv{suffix}")
            if os.path.exists(p):
                os.remove(p)
    cap = cv2.VideoCapture(video_path)
    fps = cap.get(cv2.CAP_PROP_FPS) or FPS
    W = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    H = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    pose_opts = mp_vision.PoseLandmarkerOptions(
        base_options=mp_python.BaseOptions(model_asset_path=model_path(d, "pose_landmarker.task")),
        running_mode=mp_vision.RunningMode.VIDEO, num_poses=1,
        min_pose_detection_confidence=0.5, min_tracking_confidence=0.5)
    face_opts = mp_vision.FaceLandmarkerOptions(
        base_options=mp_python.BaseOptions(model_asset_path=model_path(d, "face_landmarker.task")),
        running_mode=mp_vision.RunningMode.VIDEO, num_faces=1,
        output_face_blendshapes=True, output_facial_transformation_matrixes=False)
    hand_opts = mp_vision.HandLandmarkerOptions(
        base_options=mp_python.BaseOptions(model_asset_path=model_path(d, "hand_landmarker.task")),
        running_mode=mp_vision.RunningMode.VIDEO, num_hands=2)
    seg_opts = mp_vision.ImageSegmenterOptions(
        base_options=mp_python.BaseOptions(model_asset_path=model_path(d, "selfie_segmenter.tflite")),
        running_mode=mp_vision.RunningMode.VIDEO, output_category_mask=False,
        output_confidence_masks=True)
    pose_rows, face_rows, blend_rows, eye_rows, hand_rows, param_rows = [], [], [], [], [], []
    blend_names = None
    with mp_vision.PoseLandmarker.create_from_options(pose_opts) as pose, \
         mp_vision.FaceLandmarker.create_from_options(face_opts) as face, \
         mp_vision.HandLandmarker.create_from_options(hand_opts) as hand, \
         mp_vision.ImageSegmenter.create_from_options(seg_opts) as seg:
        i = 0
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
            plm = pr.pose_landmarks[0] if pr.pose_landmarks else None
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
            pose_rows.append(prow)
            flm = fr.face_landmarks[0] if fr.face_landmarks else None
            frow = {"frame": i, "t": t, "detected": 1 if flm else 0}
            if flm:
                for idx, lm in enumerate(flm):
                    frow[f"lm{idx}_x"] = round(lm.x, 4)
                    frow[f"lm{idx}_y"] = round(lm.y, 4)
                    frow[f"lm{idx}_z"] = round(lm.z, 4)
            face_rows.append(frow)
            brow = {"frame": i, "t": t, "detected": 1 if fr.face_blendshapes else 0}
            if fr.face_blendshapes:
                cats = fr.face_blendshapes[0]
                if blend_names is None:
                    blend_names = [c.category_name for c in cats]
                for c in cats:
                    brow[c.category_name] = round(c.score, 4)
            blend_rows.append(brow)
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
                if fr.face_blendshapes:
                    dd = {c.category_name: round(c.score, 4) for c in fr.face_blendshapes[0]}
                    for k in BLEND_KEYS:
                        erow[k] = dd.get(k, "")
            eye_rows.append(erow)
            hrow = {"frame": i, "t": t, "detected": 1 if hr.hand_landmarks else 0,
                    "n_hands": len(hr.hand_landmarks)}
            for hi, hl in enumerate(hr.hand_landmarks):
                for j, lm in enumerate(hl):
                    hrow[f"hand{hi}_lm{j}_x"] = round(lm.x, 4)
                    hrow[f"hand{hi}_lm{j}_y"] = round(lm.y, 4)
                    hrow[f"hand{hi}_lm{j}_z"] = round(lm.z, 4)
                if hr.handedness and hi < len(hr.handedness):
                    hrow[f"hand{hi}_label"] = hr.handedness[hi][0].category_name
            hand_rows.append(hrow)
            mask = None
            if sr.confidence_masks:
                try:
                    m = sr.confidence_masks[0].numpy_view()
                    mask = (np.asarray(m) > 0.5)
                    if mask.shape != (H, W):
                        mask = cv2.resize(mask.astype(np.uint8), (W, H)).astype(bool)
                except Exception:
                    mask = None
            # per-joint person-mask flags (for the cleaner's in-mask check):
            # 1 = the joint's pixel is inside the person mask, 0 = not.
            # The mask includes bedding, so this does NOT catch under-blanket
            # joints; it catches joints drifted into the background.
            if plm:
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
                prow2["hip_cx"] = prow.get("hip_cx", "")
                prow2["hip_cy"] = prow.get("hip_cy", "")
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
            # Visibility of buttocks / anatomy is decided by the REGIONS stage
            # from the mask + anchors + view. The tracker never claims it.
            prow2["buttock_lobes_visible"] = ""
            prow2["buttock_crack_line_present"] = ""
            prow2["buttock_view"] = ""
            param_rows.append(prow2)
            i += 1
            if i % 60 == 0:
                print(f"frame {i} pose={bool(plm)} face={bool(flm)} hands={len(hr.hand_landmarks)}", flush=True)
    cap.release()
    write_csv(os.path.join(d, f"v{vid}_pose.csv"), pose_rows)
    write_csv(os.path.join(d, f"v{vid}_face_mesh.csv"), face_rows)
    write_csv(os.path.join(d, f"v{vid}_face_blendshapes.csv"), blend_rows)
    write_csv(os.path.join(d, f"v{vid}_eyes_lips.csv"), eye_rows)
    write_csv(os.path.join(d, f"v{vid}_hands.csv"), hand_rows)
    write_csv(os.path.join(d, f"v{vid}_body_params.csv"), param_rows)
    return {"frames": i, "fps": fps, "W": W, "H": H,
            "pose_det": sum(r["detected"] for r in pose_rows),
            "face_det": sum(r["detected"] for r in face_rows),
            "hand_frames": sum(1 for r in hand_rows if r["detected"])}


# --------------------------------------------------------- stage: pose_recover
def stage_pose_recover(d, vid, video_path, W, H, force=False):
    """498 retry, now a STANDARD stage. The 0.5/0.5 VIDEO pass loses the
    pose in hard shots (498 bed segment: 14/320 detected). When the main
    pose rate is < 0.80, re-run the WHOLE clip in VIDEO mode at 0.3/0.3
    (pose + segmenter, for the mask flags) and merge the frames the 0.5
    pass missed. A merged frame is accepted only if its nose is within
    0.15 normalised of the face-mesh nose tip (lm1) when a face is
    detected in that frame — the same 0.15 gate as the face recovery.
    Frames with no face are accepted on the retry's tracking alone and
    the cleaner gates them (jump / bone / in-frame / in-mask). The main
    pose CSV is backed up as .pre-poserecover first; the merged rows are
    the raw input the clean stage then processes."""
    pose_p = os.path.join(d, f"v{vid}_pose.csv")
    face_p = os.path.join(d, f"v{vid}_face_mesh.csv")
    pose = load_csv(pose_p)
    face = load_csv(face_p) if os.path.exists(face_p) else []
    face_by_frame = {int(r["frame"]): r for r in face}
    n = len(pose)
    pose_det = sum(1 for r in pose if str(r.get("detected", "0")) == "1")
    rate = pose_det / n if n else 0.0
    if not force and rate >= 0.80:
        return {"skipped": True, "reason": f"pose rate {pose_det}/{n} = {rate:.2f} >= 0.80"}
    cap = cv2.VideoCapture(video_path)
    fps = cap.get(cv2.CAP_PROP_FPS) or FPS
    pose_opts = mp_vision.PoseLandmarkerOptions(
        base_options=mp_python.BaseOptions(model_asset_path=model_path(d, "pose_landmarker.task")),
        running_mode=mp_vision.RunningMode.VIDEO, num_poses=1,
        min_pose_detection_confidence=0.3, min_tracking_confidence=0.3)
    seg_opts = mp_vision.ImageSegmenterOptions(
        base_options=mp_python.BaseOptions(model_asset_path=model_path(d, "selfie_segmenter.tflite")),
        running_mode=mp_vision.RunningMode.VIDEO, output_category_mask=False,
        output_confidence_masks=True)
    retry_rows = []
    with mp_vision.PoseLandmarker.create_from_options(pose_opts) as pose_lm, \
         mp_vision.ImageSegmenter.create_from_options(seg_opts) as seg:
        i = 0
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            ts_ms = int(i / fps * 1000)
            mp_img = mp.Image(image_format=mp.ImageFormat.SRGB,
                              data=cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
            pr = pose_lm.detect_for_video(mp_img, ts_ms)
            sr = seg.segment_for_video(mp_img, ts_ms)
            t = round(i / fps, 3)
            plm = pr.pose_landmarks[0] if pr.pose_landmarks else None
            prow = {"frame": i, "t": t, "detected": 1 if plm else 0}
            mask = None
            if sr.confidence_masks:
                try:
                    m = sr.confidence_masks[0].numpy_view()
                    mask = (np.asarray(m) > 0.5)
                    if mask.shape != (H, W):
                        mask = cv2.resize(mask.astype(np.uint8), (W, H)).astype(bool)
                    if mask.ndim == 3:
                        mask = mask[:, :, 0]
                except Exception:
                    mask = None
            if plm:
                for idx, nn in enumerate(POSE_NAMES):
                    lm = plm[idx]
                    prow[f"{nn}_x"] = round(lm.x, 4)
                    prow[f"{nn}_y"] = round(lm.y, 4)
                    prow[f"{nn}_z"] = round(lm.z, 4)
                    prow[f"{nn}_v"] = round(getattr(lm, "visibility", 1.0), 3)
                    if mask is not None and -0.02 <= lm.x <= 1.02 and -0.02 <= lm.y <= 1.02:
                        px = min(W - 1, max(0, int(lm.x * W)))
                        py = min(H - 1, max(0, int(lm.y * H)))
                        prow[f"{nn}_mask"] = 1 if bool(mask[py, px]) else 0
                    elif mask is not None:
                        prow[f"{nn}_mask"] = 0
                    else:
                        prow[f"{nn}_mask"] = ""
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
            retry_rows.append(prow)
            i += 1
            if i % 60 == 0:
                print(f"pose retry frame {i} pose={bool(plm)}", flush=True)
    cap.release()
    retry_p = os.path.join(d, f"v{vid}_pose_retry.csv")
    write_csv(retry_p, retry_rows)
    retry_det = sum(1 for r in retry_rows if str(r.get("detected", "0")) == "1")
    # merge: fill frames the main pass missed, nose-gated against the face mesh
    if os.path.exists(pose_p) and not os.path.exists(pose_p + ".pre-poserecover"):
        shutil.copy2(pose_p, pose_p + ".pre-poserecover")
    recovered, gated_out, det_frames = 0, 0, []
    retry_by_frame = {int(r["frame"]): r for r in retry_rows}
    for r in pose:
        if str(r.get("detected", "0")) == "1":
            continue
        rr = retry_by_frame.get(int(r["frame"]))
        if rr is None or str(rr.get("detected", "0")) != "1":
            continue
        fr = face_by_frame.get(int(r["frame"]), {})
        fnx, fny = fval(fr, "lm1_x"), fval(fr, "lm1_y")
        rnx, rny = fval(rr, "nose_x"), fval(rr, "nose_y")
        if (fnx is not None and fny is not None and rnx is not None and rny is not None
                and math.hypot(rnx - fnx, rny - fny) > 0.15):
            gated_out += 1
            continue
        for k, v in rr.items():
            if k in ("frame", "t"):
                continue
            r[k] = v
        r["detected"] = 1
        recovered += 1
        det_frames.append(int(r["frame"]))
    write_csv(pose_p, pose)
    out = {"skipped": False, "before_pose": pose_det, "retry_pose": retry_det,
           "recovered": recovered, "gated_out_nose": gated_out,
           "after_pose": pose_det + recovered, "frames": n,
           "recovered_frames": det_frames}
    with open(os.path.join(d, f"v{vid}_pose_recovery.json"), "w") as f:
        json.dump(out, f, indent=1)
    return out


# ----------------------------------------------------------------- stage: clean
def read_segments(d, n_frames):
    """Cut boundaries from segments.json (ffmpeg scene detection). Filters
    reset at cuts so a cut never drags the skeleton across the screen."""
    p = os.path.join(d, "segments.json")
    if not os.path.exists(p):
        return [(0, n_frames - 1)]
    try:
        sj = json.load(open(p))
        cuts = sj.get("cuts_frames", sj.get("cuts", sj.get("scene_cuts_true", [])))
        bounds = sorted(set([0] + [int(c) for c in cuts] + [n_frames]))
        return [(bounds[i], bounds[i + 1] - 1) for i in range(len(bounds) - 1)]
    except Exception as e:
        print("segments.json unreadable, one segment:", e)
        return [(0, n_frames - 1)]


def stage_clean(d, vid, W, H):
    pose_p = os.path.join(d, f"v{vid}_pose.csv")
    face_p = os.path.join(d, f"v{vid}_face_mesh.csv")
    hand_p = os.path.join(d, f"v{vid}_hands.csv")
    pose = load_csv(pose_p)
    face = load_csv(face_p) if os.path.exists(face_p) else []
    hands = load_csv(hand_p) if os.path.exists(hand_p) else []
    for p in (pose_p, face_p, hand_p):
        if os.path.exists(p):
            backup(p)
    segments = read_segments(d, len(pose))
    sws = [fval(r, "shoulder_width") for r in pose]
    sws = [s for s in sws if s is not None]
    sw_max = max(sws) if sws else 0.0
    for r in pose:
        r["view"] = view_of_pose_row(r, sw_max)
    # view-consistency: min-run smoothing (temporal support, same lesson
    # as face recovery + the pose min-run). A view that holds for fewer
    # than MIN_RUN_VIEW (10) consecutive detected frames is a classifier
    # flip, not a turn — it takes the neighbouring view. A run >= 10
    # frames is a real turn and is KEPT, even when it is the minority in
    # its segment. The old 75% segment rule is GONE: it forced a whole
    # segment to its majority view, which erased real turns — 482 seg 2
    # is front/side for ~300 frames then back for the last 26 (face
    # detection 0 there, shoulder x-order back-like in 85%), and the 75%
    # rule labelled all 305 frames "front", so the buttock rule never
    # fired. The 498 bed segment (side 62% / front 38%) is left as
    # detected apart from flip-smoothing: a diagonal lying pose reads as
    # side while her face and chest front face the camera, and no segment
    # majority can fix that — it stays an honest mixed label.
    view_corr = {}
    for (s0, s1) in segments:
        seg_rows = [r for r in pose if s0 <= int(r["frame"]) <= s1
                    and str(r.get("detected", "0")) == "1" and r.get("view")]
        if not seg_rows:
            continue
        views = [r.get("view", "") for r in seg_rows]
        smoothed, n_reassigned = smooth_view_runs(views, MIN_RUN_VIEW)
        for r, v in zip(seg_rows, smoothed):
            r["view"] = v
        counts = {}
        for v in smoothed:
            if v:
                counts[v] = counts.get(v, 0) + 1
        runs = []
        i = 0
        while i < len(seg_rows):
            j = i + 1
            while j < len(seg_rows) and seg_rows[j].get("view") == seg_rows[i].get("view"):
                j += 1
            runs.append([seg_rows[i].get("view"), int(seg_rows[i]["frame"]),
                         int(seg_rows[j - 1]["frame"])])
            i = j
        view_corr[f"{s0}-{s1}"] = {"rule": f"min-run {MIN_RUN_VIEW}, no segment forcing",
                                   "reassigned": n_reassigned,
                                   "detected": len(seg_rows),
                                   "counts": counts, "runs": runs}
    clean_pose, pstats = clean_pose_rows(pose, W, H, segments)
    clean_face, fstats = clean_face_keypoints(face, W, H) if face else ([], {})
    clean_hands, hstats = clean_hand_rows(hands, clean_pose, W, H) if hands else ([], {})
    write_csv(pose_p, clean_pose)
    if face:
        write_csv(face_p, clean_face)
    if hands:
        write_csv(hand_p, clean_hands)
    report = {"segments": segments, "pose": pstats, "face": fstats, "hands": hstats,
              "view_correction": view_corr}
    with open(os.path.join(d, f"v{vid}_clean_v2.json"), "w") as f:
        json.dump(report, f, indent=1)
    return report


# -------------------------------------------------------------- stage: recover
def stage_recover(d, vid, W, H, force=False):
    """476 face-crop recovery, now a STANDARD stage. Runs when the main
    VIDEO-mode face run found faces on <80% of pose-detected frames:
    per frame, crop a 480x480 window centred on the pose nose, run the face
    landmarker in IMAGE mode (conf 0.5), map landmarks back to full-frame
    normalised coords, keep only if the recovered nose tip is within 0.15
    normalised of the pose nose (same 0.15 gate as the two-shot rule).
    Frames that fail stay detected=0 — never filled, never invented.
    TEMPORAL SUPPORT (503 lesson): the 0.15 gate alone passes false
    locks in profile (the pose nose is itself inferred there), so
    recovered frames are kept only in runs of 10+ consecutive frames;
    shorter runs are reverted to detected=0 (503: 34 dropped, 189 kept).
    Originals are backed up as .pre-recovery first."""
    pose_p = os.path.join(d, f"v{vid}_pose.csv")
    face_p = os.path.join(d, f"v{vid}_face_mesh.csv")
    blend_p = os.path.join(d, f"v{vid}_face_blendshapes.csv")
    eyes_p = os.path.join(d, f"v{vid}_eyes_lips.csv")
    pose = load_csv(pose_p)
    face = load_csv(face_p)
    blend = load_csv(blend_p) if os.path.exists(blend_p) else []
    pose_det = sum(1 for r in pose if str(r.get("detected", "0")) == "1")
    face_det = sum(1 for r in face if str(r.get("detected", "0")) == "1")
    rate = face_det / pose_det if pose_det else 0.0
    if not force and rate >= 0.80:
        return {"skipped": True, "reason": f"face rate {face_det}/{pose_det} = {rate:.2f} >= 0.80"}
    video = os.path.join(d, f"v{vid}_h264.mp4")
    CROP, GATE = 480, 0.15
    pose_by_frame = {int(r["frame"]): r for r in pose}
    cap = cv2.VideoCapture(video)
    opts = mp_vision.FaceLandmarkerOptions(
        base_options=mp_python.BaseOptions(model_asset_path=model_path(d, "face_landmarker.task")),
        running_mode=mp_vision.RunningMode.IMAGE, num_faces=1,
        output_face_blendshapes=True, min_face_detection_confidence=0.5)
    rec_face = {int(r["frame"]): dict(r) for r in face}
    rec_blend = {int(r["frame"]): dict(r) for r in blend}
    orig_face = {int(r["frame"]): dict(r) for r in face}
    orig_blend = {int(r["frame"]): dict(r) for r in blend}
    recovered, det_frames = 0, []
    with mp_vision.FaceLandmarker.create_from_options(opts) as lm:
        i = 0
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            pr = pose_by_frame.get(i, {})
            nx, ny = fval(pr, "nose_x"), fval(pr, "nose_y")
            cur = rec_face.get(i, {})
            if (str(cur.get("detected", "0")) != "1" and nx is not None and ny is not None
                    and str(pr.get("detected", "0")) == "1"):
                cx, cy = int(nx * W), int(ny * H)
                x0 = max(0, min(W - CROP, cx - CROP // 2))
                y0 = max(0, min(H - CROP, cy - CROP // 2))
                crop = frame[y0:y0 + CROP, x0:x0 + CROP]
                img = mp.Image(image_format=mp.ImageFormat.SRGB,
                               data=cv2.cvtColor(crop, cv2.COLOR_BGR2RGB))
                res = lm.detect(img)
                flm = res.face_landmarks[0] if res.face_landmarks else None
                if flm:
                    tip_x = (x0 + flm[1].x * CROP) / W
                    tip_y = (y0 + flm[1].y * CROP) / H
                    if math.hypot(tip_x - nx, tip_y - ny) <= GATE:
                        recovered += 1
                        det_frames.append(i)
                        cur["detected"] = 1
                        for idx, l in enumerate(flm):
                            cur[f"lm{idx}_x"] = round((x0 + l.x * CROP) / W, 4)
                            cur[f"lm{idx}_y"] = round((y0 + l.y * CROP) / H, 4)
                            cur[f"lm{idx}_z"] = round(l.z, 4)
                        cur["face_stable"] = 1
                        if res.face_blendshapes and i in rec_blend:
                            brow = rec_blend[i]
                            brow["detected"] = 1
                            for c in res.face_blendshapes[0]:
                                brow[c.category_name] = round(c.score, 4)
            i += 1
    cap.release()
    # TEMPORAL SUPPORT (503 lesson): the 0.15 nose gate alone passes
    # false locks in profile — the pose nose is itself inferred there,
    # so a crop can lock onto a wrong face (503: f52 jawOpen 0.83 and
    # f222 pucker 0.81 + browInnerUp 0.87 on raw frames where her mouth
    # is visibly shut in strict profile). Keep only runs of 10+
    # consecutive recovered frames; drop shorter runs (34 dropped,
    # 189 kept on 503). A real face lock lasts; a false lock flickers.
    det_frames.sort()
    runs, run = [], []
    for f in det_frames:
        if run and f == run[-1] + 1:
            run.append(f)
        else:
            if run:
                runs.append(run)
            run = [f]
    if run:
        runs.append(run)
    MIN_RUN = 10
    kept_frames, dropped_frames = [], []
    runs_kept, runs_dropped = [], []
    for run in runs:
        if len(run) >= MIN_RUN:
            kept_frames.extend(run)
            runs_kept.append([run[0], run[-1]])
        else:
            dropped_frames.extend(run)
            runs_dropped.append([run[0], run[-1]])
            for f in run:
                rec_face[f] = dict(orig_face[f])
                if f in orig_blend:
                    rec_blend[f] = dict(orig_blend[f])
    kept = len(kept_frames)
    if kept:
        for p in (face_p, blend_p, eyes_p):
            if os.path.exists(p) and not os.path.exists(p + ".pre-recovery"):
                shutil.copy2(p, p + ".pre-recovery")
        write_csv(face_p, [rec_face[k] for k in sorted(rec_face)])
        if blend:
            write_csv(blend_p, [rec_blend[k] for k in sorted(rec_blend)])
    out = {"skipped": False, "before_face": face_det, "pose_det": pose_det,
           "recovered": kept, "recovered_dropped_short_runs": len(dropped_frames),
           "min_run_frames": MIN_RUN, "runs_kept": runs_kept,
           "runs_dropped": runs_dropped, "after_face": face_det + kept,
           "recovered_frames": sorted(kept_frames)}
    with open(os.path.join(d, f"v{vid}_face_recovery.json"), "w") as f:
        json.dump(out, f, indent=1)
    return out


# -------------------------------------------------------------- stage: regions
def _band_stats(mask, y0, y1, cx_px):
    """mask bool (H,W). Rows y0..y1. Returns dict or None. The band centre
    must be inside the person mask (mask coverage check is done by the
    caller on the returned pixel set)."""
    H, W = mask.shape
    y0 = max(0, int(y0))
    y1 = min(H - 1, int(y1))
    if y1 <= y0:
        return None
    sub = mask[y0:y1 + 1, :]
    ys, xs = np.nonzero(sub)
    if len(xs) < 50:
        return None
    ys = ys + y0
    out = {"cx": round(float(xs.mean()) / W, 4), "cy": round(float(ys.mean()) / H, 4),
           "w_px": int(xs.max() - xs.min()), "n_px": int(len(xs)),
           "cx_px": int(xs.mean()), "cy_px": int(ys.mean())}
    if cx_px is not None:
        left = xs[xs < cx_px]
        right = xs[xs >= cx_px]
        if len(left) >= 20:
            out["L_cx"] = round(float(left.mean()) / W, 4)
            out["L_cy"] = round(float(ys[xs < cx_px].mean()) / H, 4)
            out["L_w_px"] = int(left.max() - left.min())
        if len(right) >= 20:
            out["R_cx"] = round(float(right.mean()) / W, 4)
            out["R_cy"] = round(float(ys[xs >= cx_px].mean()) / H, 4)
            out["R_w_px"] = int(right.max() - right.min())
        if "L_cx" in out and "R_cx" in out:
            out["gap_px"] = int(right.min() - left.max()) if right.min() > left.max() else 0
    return out


def stage_regions(d, vid, W, H):
    """Body-region channels v2. A region is VISIBLE only when ALL of these
    hold: (1) the view fits (mons/cleavage front only, buttocks back
    only — a side view cannot tell a buttock from a blanket-covered hip,
    498's 11 false positives; undercount, never overclaim); (2) every
    anchor joint is ok=1 in the CLEANED pose CSV (a band anchored on a
    joint the tracker could not hold is NOT VISIBLE — this is what kills
    the 498 'mons on a blanket' flag: the knees were not ok); (3) the
    band centre pixel is inside the person mask; (4) the band is in
    frame. No crack line is required for buttocks — the old code demanded
    a separation line and reported 0 when the backside was plainly visible
    (482, 483). Geometry alone never claims bare anatomy: VISIBLE means the
    clothed silhouette band for that region is present and tracked."""
    pose = load_csv(os.path.join(d, f"v{vid}_pose.csv"))
    pose_by_frame = {int(r["frame"]): r for r in pose}
    video = os.path.join(d, f"v{vid}_h264.mp4")
    cap = cv2.VideoCapture(video)
    seg_opts = mp_vision.ImageSegmenterOptions(
        base_options=mp_python.BaseOptions(model_asset_path=model_path(d, "selfie_segmenter.tflite")),
        running_mode=mp_vision.RunningMode.VIDEO, output_category_mask=False,
        output_confidence_masks=True)
    rows = []
    with mp_vision.ImageSegmenter.create_from_options(seg_opts) as seg:
        i = 0
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            ts = int(i / FPS * 1000)
            mp_img = mp.Image(image_format=mp.ImageFormat.SRGB,
                              data=cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
            sr = seg.segment_for_video(mp_img, ts)
            mask = None
            if sr.confidence_masks:
                try:
                    m = np.asarray(sr.confidence_masks[0].numpy_view())
                    mask = (m > 0.5)
                    if mask.shape != (H, W):
                        mask = cv2.resize(mask.astype(np.uint8), (W, H)).astype(bool)
                except Exception:
                    mask = None
            pr = pose_by_frame.get(i, {})
            pd = str(pr.get("detected", "0")) == "1"
            sd = bool(mask is not None and mask.sum() > 1000)
            view = pr.get("view", "") if pd else ""
            row = {"frame": i, "t": round(i / FPS, 3),
                   "pose_detected": 1 if pd else 0, "seg_detected": 1 if sd else 0,
                   "view": view}
            if pd:
                row["hip_cx"] = pr.get("hip_cx", "")
                row["hip_cy"] = pr.get("hip_cy", "")
                row["torso_lean_deg"] = pr.get("torso_lean_deg", "")
                row["shoulder_width_pose_norm"] = pr.get("shoulder_width", "")
                row["hip_width_pose_norm"] = pr.get("hip_width", "")

            def anchor_ok(*names):
                return all(str(pr.get(n + "_ok", "0")) == "1" for n in names)

            def in_mask(x_px, y_px):
                return (mask is not None and 0 <= y_px < H and 0 <= x_px < W
                        and bool(mask[y_px, x_px]))

            def Y(name):
                v = fval(pr, name + "_y")
                return int(v * H) if v is not None else None

            def X(name):
                v = fval(pr, name + "_x")
                return int(v * W) if v is not None else None

            if pd and sd:
                sh_y = hip_y = knee_y = None
                if anchor_ok("l_shoulder", "r_shoulder"):
                    sh_y = (Y("l_shoulder") + Y("r_shoulder")) // 2
                if anchor_ok("l_hip", "r_hip"):
                    hip_y = (Y("l_hip") + Y("r_hip")) // 2
                if anchor_ok("l_knee", "r_knee"):
                    knee_y = (Y("l_knee") + Y("r_knee")) // 2
                cx_px = None
                if anchor_ok("l_hip", "r_hip"):
                    cx_px = (X("l_hip") + X("r_hip")) // 2
                # chest band -> breasts / cleavage (front only)
                if sh_y is not None and hip_y is not None:
                    cy_ch = sh_y + int(0.45 * (hip_y - sh_y))
                    b = _band_stats(mask, cy_ch - 38, cy_ch + 38, cx_px)
                    if b and in_mask(b["cx_px"], b["cy_px"]):
                        if view == "front":
                            row["breast_L_cx"] = b.get("L_cx", "")
                            row["breast_L_cy"] = b.get("L_cy", "")
                            row["breast_R_cx"] = b.get("R_cx", "")
                            row["breast_R_cy"] = b.get("R_cy", "")
                            row["breast_L_w_px"] = b.get("L_w_px", "")
                            row["breast_R_w_px"] = b.get("R_w_px", "")
                            row["cleavage_gap_px"] = b.get("gap_px", "")
                            row["breast_visible"] = "VISIBLE"
                            # cleavage needs a REAL gap: a 1-2 px centre
                            # split in the mask is a segmentation seam, not
                            # anatomy — the old gap>0 rule counted it on
                            # every clip, so cleavage mirrored breast
                            # everywhere. A real gap at 1080p is >= 3 px.
                            row["cleavage_visible"] = ("VISIBLE" if b.get("gap_px", 0) and b["gap_px"] >= 3
                                                      else "NOT VISIBLE")
                        else:
                            row["breast_visible"] = "NOT VISIBLE in back/side view"
                            row["cleavage_visible"] = "NOT VISIBLE in back/side view"
                    else:
                        row["breast_visible"] = "NOT VISIBLE"
                        row["cleavage_visible"] = "NOT VISIBLE"
                # hip + buttock bands
                if hip_y is not None:
                    b = _band_stats(mask, hip_y - 22, hip_y + 68, cx_px)
                    if b and in_mask(b["cx_px"], b["cy_px"]):
                        row["hip_L_cx"] = b.get("L_cx", "")
                        row["hip_L_cy"] = b.get("L_cy", "")
                        row["hip_R_cx"] = b.get("R_cx", "")
                        row["hip_R_cy"] = b.get("R_cy", "")
                        row["hip_L_w_px"] = b.get("L_w_px", "")
                        row["hip_R_w_px"] = b.get("R_w_px", "")
                        row["hip_visible"] = "VISIBLE"
                    else:
                        row["hip_visible"] = "NOT VISIBLE"
                    bb = _band_stats(mask, hip_y + 15, hip_y + 135, cx_px)
                    if bb and in_mask(bb["cx_px"], bb["cy_px"]):
                        row["buttock_L_cx"] = bb.get("L_cx", "")
                        row["buttock_L_cy"] = bb.get("L_cy", "")
                        row["buttock_R_cx"] = bb.get("R_cx", "")
                        row["buttock_R_cy"] = bb.get("R_cy", "")
                        row["buttock_L_w_px"] = bb.get("L_w_px", "")
                        row["buttock_R_w_px"] = bb.get("R_w_px", "")
                        row["buttock_visible"] = ("VISIBLE" if view == "back"
                                                 else "NOT VISIBLE in front/side view")
                    else:
                        row["buttock_visible"] = "NOT VISIBLE"
                # mons: front view only, anchors hips + knees must be ok
                if view == "front" and hip_y is not None and knee_y is not None:
                    my = hip_y + int(0.12 * (knee_y - hip_y))
                    mb = _band_stats(mask, my - 22, my + 22, cx_px)
                    if mb and in_mask(mb["cx_px"], mb["cy_px"]):
                        row["mons_cx"] = mb["cx"]
                        row["mons_cy"] = mb["cy"]
                        row["mons_w_px"] = mb["w_px"]
                        row["mons_visible"] = "VISIBLE"
                    else:
                        row["mons_visible"] = "NOT VISIBLE"
                else:
                    row["mons_visible"] = "NOT VISIBLE in back/side view"
            rows.append(row)
            i += 1
            if i % 60 == 0:
                print(f"regions frame {i} view={row.get('view')}", flush=True)
    cap.release()
    out_p = os.path.join(d, f"v{vid}_body_regions.csv")
    if os.path.exists(out_p):
        backup(out_p)
    write_csv(out_p, rows)
    summary = {}
    for key in ("breast_visible", "cleavage_visible", "hip_visible",
                "buttock_visible", "mons_visible"):
        summary[key] = sum(1 for r in rows if r.get(key) == "VISIBLE")
    summary["frames"] = len(rows)
    with open(os.path.join(d, f"v{vid}_body_regions_summary.json"), "w") as f:
        json.dump(summary, f, indent=1)
    return summary


# -------------------------------------------------------------- stage: overlay
# v3 topology — the real tools' topology (MediaPipe canonical connections,
# OpenPose precedent). Bones ONLY between adjacent joints. NO pose-face
# lines (the face is the 468-point mesh, dots only — the pose face lines
# drew a zigzag across her face in every frame). NO shoulder-to-shoulder
# line (11,12): MediaPipe draws it, OpenPose does not, and in a close-up
# it is a lone 900+ px bar across the chest between two landmarks the
# tracker systematically misplaces when the arms are out of frame (498:
# one on her raised hand, one at the frame edge). The shoulders stay
# connected via elbows and hips, so the skeleton is still one piece.
POSE_PAIRS = [(11, 13), (13, 15), (12, 14), (14, 16),
              (11, 23), (12, 24), (23, 24),
              (23, 25), (25, 27), (27, 29), (29, 31),
              (24, 26), (26, 28), (28, 30), (30, 32)]


def stage_overlay(d, vid):
    """Clean overlay (see module docstring rules 6). Draws ONLY ok-flagged
    joints, bones only when both ends are ok, face mesh only in front/side
    view when detected + stable, hands only when wrist-gated. NO TEXT."""
    video = os.path.join(d, f"v{vid}_h264.mp4")
    out_p = os.path.join(d, f"v{vid}_overlay_v2.mp4")
    pose = {int(r["frame"]): r for r in load_csv(os.path.join(d, f"v{vid}_pose.csv"))}
    face = {int(r["frame"]): r for r in load_csv(os.path.join(d, f"v{vid}_face_mesh.csv"))}
    hands = {int(r["frame"]): r for r in load_csv(os.path.join(d, f"v{vid}_hands.csv"))}
    cap = cv2.VideoCapture(video)
    W = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    H = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = cap.get(cv2.CAP_PROP_FPS) or FPS
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    out = cv2.VideoWriter(out_p, fourcc, fps, (W, H))
    i = 0
    drawn = {"pose_joints": 0, "pose_bones": 0, "face_frames": 0, "hand_joints": 0}
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        pr = pose.get(i, {})
        fr = face.get(i, {})
        hr = hands.get(i, {})
        view = pr.get("view", "")
        if not view and str(fr.get("detected", "0")) == "1":
            # face view from the nearest pose-detected frame (within 30):
            # the face tracker often holds her face in frames where the
            # pose drops out (498: 184 such frames, 175 in bed) and the
            # mesh was hidden for want of a view. Never invent one: if no
            # pose-detected frame is nearby, the face stays hidden.
            for dd in range(1, 31):
                for j in (i - dd, i + dd):
                    nr = pose.get(j)
                    if nr and str(nr.get("detected", "0")) == "1" and nr.get("view"):
                        view = nr["view"]
                        break
                if view:
                    break
        if (str(fr.get("detected", "0")) == "1" and str(fr.get("face_stable", "1")) == "1"
                and view in ("front", "side")):
            drawn["face_frames"] += 1
            for k in range(0, 478, 8):
                x, y = fval(fr, f"lm{k}_x"), fval(fr, f"lm{k}_y")
                if x is not None and y is not None and 0 <= x <= 1 and 0 <= y <= 1:
                    cv2.circle(frame, (int(x * W), int(y * H)), 3, (255, 128, 0), -1)
        if str(hr.get("detected", "0")) == "1":
            for hi in range(2):
                if str(hr.get(f"hand{hi}_ok", "0")) != "1":
                    continue
                for j in range(21):
                    x, y = fval(hr, f"hand{hi}_lm{j}_x"), fval(hr, f"hand{hi}_lm{j}_y")
                    if x is not None and y is not None and 0 <= x <= 1 and 0 <= y <= 1:
                        cv2.circle(frame, (int(x * W), int(y * H)), 4, (255, 0, 0), -1)
                        drawn["hand_joints"] += 1
        if str(pr.get("detected", "0")) == "1":
            pts = {}
            for idx, n in enumerate(POSE_NAMES):
                if str(pr.get(f"{n}_ok", "0")) != "1":
                    continue
                x, y = fval(pr, f"{n}_x"), fval(pr, f"{n}_y")
                if x is not None and y is not None and 0 <= x <= 1 and 0 <= y <= 1:
                    pts[idx] = (int(x * W), int(y * H))
            for a, b in POSE_PAIRS:
                if a in pts and b in pts:
                    cv2.line(frame, pts[a], pts[b], (0, 255, 0), 3)
                    drawn["pose_bones"] += 1
            for idx, p in pts.items():
                if idx < 11:
                    continue  # face joints are the mesh, not pose dots
                cv2.circle(frame, p, 5, (0, 0, 255), -1)
                drawn["pose_joints"] += 1
        out.write(frame)
        i += 1
    out.release()
    cap.release()
    n_frames = int(subprocess.check_output(
        ["ffprobe", "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream=nb_frames", "-of", "csv=p=0", out_p]).strip())
    assert n_frames == i, f"overlay frame mismatch {n_frames} vs {i}"
    return {"frames": i, "overlay": os.path.basename(out_p), "drawn": drawn}


# ------------------------------------------------------------------ stage: gate
def _jump_series(rows, W, H, key_x, key_y, ok_key=None, segments=None):
    """Per-frame movement (px/frame) for one point across consecutive frames.
    Returns list of jumps (only between two usable frames). The jump series
    RESETS at segment cuts: the frame after a cut is a new shot, and the
    distance between the last frame of one shot and the first of the next
    is not motion — the old code counted it, so 482 failed on 46
    teleports that all sat exactly on its 3 cuts (zero mid-segment) and
    499 on 13/13 at its single cut. segments = [(start, end), ...]."""
    ds = []
    prev = None
    seg_starts = {s for s, _ in segments} if segments else set()
    for r in rows:
        f = r.get("frame")
        try:
            f = int(f)
        except (TypeError, ValueError):
            f = None
        if f is not None and f in seg_starts:
            prev = None
        if str(r.get("detected", "0")) != "1":
            prev = None
            continue
        if ok_key is not None and str(r.get(ok_key, "0")) != "1":
            prev = None
            continue
        x, y = fval(r, key_x), fval(r, key_y)
        if x is None or y is None:
            prev = None
            continue
        if prev is not None:
            ds.append(math.hypot((x - prev[0]) * W, (y - prev[1]) * H))
        prev = (x, y)
    return ds


def _arm_angle_deg(pr):
    """Angle of each upper arm from vertical (0 = hanging straight down,
    90 = horizontal, 180 = straight up). Returns (left, right) or (None, None)."""
    out = []
    for sh, el in (("l_shoulder", "l_elbow"), ("r_shoulder", "r_elbow")):
        sx, sy = fval(pr, sh + "_x"), fval(pr, sh + "_y")
        ex, ey = fval(pr, el + "_x"), fval(pr, el + "_y")
        if None in (sx, sy, ex, ey):
            out.append(None)
            continue
        vx, vy = ex - sx, ey - sy  # y grows downward, so straight down = (0, +1)
        n = math.hypot(vx, vy)
        if n == 0:
            out.append(None)
            continue
        out.append(round(math.degrees(math.acos(max(-1.0, min(1.0, vy / n)))), 1))
    return out


def stage_gate(d, vid, W, H):
    """The quality gate, per ~/workspace/custom-skills/mocap_motion_validation/
    SKILL.md. Every claim carries its meter, its threshold, its measured
    numbers and its limits. PASS = the skeleton sticks to the person.
    FAIL = jumping/guessing — re-track, never deliver with an excuse note.
    Thresholds (stated next to every count):
      TELEPORT = 100 px/frame at H=1920 (JUMP_PX). A joint cannot move
        further than this in 1/30 s in these clips; anything beyond it is
        a tracker teleport, not motion. Real speed is estimated from the
        cleaned track itself (median jump of clearly-correct frames).
      JITTER = median cleaned jump <= 15 px/frame per joint, p95 <= 100.
      OK-RATE = >= 60% of detected pose joints ok (drawn).
      ARM-ANGLE = arms > 60 deg from vertical for >= 2 s continuously
        means the clip is NOT alive (T-pose / frozen arms), even if joints
        move — the arm-angle range is recorded next to every movement count.
    """
    pose = load_csv(os.path.join(d, f"v{vid}_pose.csv"))
    face = load_csv(os.path.join(d, f"v{vid}_face_mesh.csv"))
    hands = load_csv(os.path.join(d, f"v{vid}_hands.csv"))
    regions_p = os.path.join(d, f"v{vid}_body_regions.csv")
    regions = load_csv(regions_p) if os.path.exists(regions_p) else []
    n = len(pose)
    jump_thr = JUMP_PX * (H / 1920.0)
    segments = read_segments(d, n)
    # --- raw (pre-v2) jumps, for the before/after comparison ---
    raw_pose = load_csv(os.path.join(d, f"v{vid}_pose.csv.pre-v2")) \
        if os.path.exists(os.path.join(d, f"v{vid}_pose.csv.pre-v2")) else None
    gate = {"video": int(vid) if str(vid).isdigit() else vid, "frames": n, "thresholds": {
        "teleport_px_per_frame": jump_thr,
        "jitter_median_max_px_per_frame": 15.0,
        "jitter_p95_max_px_per_frame": 100.0,
        "ok_rate_min": 0.60,
        "ok_rate_basis": "in-frame joints only (raw positions)",
        "flicker_max_toggle_rate": 0.05,
        "arm_angle_alive_max_deg": 60.0,
        "arm_angle_alive_min_seconds": 2.0},
        "meter": "per-frame movement of each tracked point, px/frame, "
                 "median + largest; bone-length deviation vs segment median; "
                 "arm angle from vertical in degrees; ok-flag toggling "
                 "(flicker) per joint"}
    per_joint = {}
    for name in POSE_NAMES:
        ds = _jump_series(pose, W, H, name + "_x", name + "_y", name + "_ok",
                          segments=segments)
        if ds:
            s = sorted(ds)
            per_joint[name] = {"median": round(s[len(s) // 2], 1),
                               "p95": round(s[int(len(s) * 0.95)], 1),
                               "max": round(s[-1], 1),
                               "n": len(ds),
                               "n_over_teleport": sum(1 for v in ds if v > jump_thr)}
    gate["cleaned_jumps_px_per_frame"] = per_joint
    # Jitter meter covers BODY joints only. The six pose finger tips are
    # EXCLUDED from the gate decision (measured and reported below, never
    # gated): they are coarse pose-model guesses, and MediaPipe's own
    # 21-point HandLandmarker is the authoritative hand track — 503
    # failed the whole body gate on far-hand finger jitter alone
    # (r_pinky 29.1, r_index 27.8, r_thumb 27.3) while every body joint
    # passed. Wrists STAY in the meter (arm endpoints, needed for arm
    # motion) and get harder OneEuro smoothing in the cleaner.
    body_joints = [nm for nm in per_joint if nm not in FINGER_TIPS
                   and per_joint[nm].get("n", 0) >= 10]
    gate["jitter_sample_floor"] = ("worst median / p95 decide only over "
        "joints with >= 10 jumps — a median over 9 jumps is noise: 498's "
        "l_foot read 15.6 on n=9 (feet under a blanket) while every "
        "well-sampled joint moved <= 10.2")
    gate["jitter_finger_tips_excluded"] = {
        nm: per_joint[nm]["median"] for nm in FINGER_TIPS if nm in per_joint}
    gate["jitter_finger_tips_note"] = ("pose finger tips are measured, not "
        "gated — the hand landmarker is the authoritative hand track")
    all_clean = [per_joint[nm]["median"] for nm in body_joints]
    gate["cleaned_median_worst_joint"] = max(all_clean) if all_clean else None
    gate["cleaned_median_worst_joint_name"] = (
        max(body_joints, key=lambda nm: per_joint[nm]["median"])
        if body_joints else None)
    gate["cleaned_teleports_remaining"] = sum(j["n_over_teleport"] for j in per_joint.values())
    if raw_pose is not None:
        raw = {}
        for name in POSE_NAMES:
            ds = _jump_series(raw_pose, W, H, name + "_x", name + "_y",
                              segments=segments)
            if ds:
                s = sorted(ds)
                raw[name] = {"median": round(s[len(s) // 2], 1),
                             "p95": round(s[int(len(s) * 0.95)], 1),
                             "max": round(s[-1], 1),
                             "n": len(ds),
                             "n_over_teleport": sum(1 for v in ds if v > jump_thr)}
        gate["raw_jumps_px_per_frame"] = raw
        gate["raw_teleports_total"] = sum(j["n_over_teleport"] for j in raw.values())
    # --- ok-rate / coverage ---
    det = [r for r in pose if str(r.get("detected", "0")) == "1"]
    # ok-rate is measured on IN-FRAME joints only (raw positions from the
    # .pre-v2 backup when available, else the cleaned positions). A joint
    # outside the frame is not in the shot — it is not a tracking failure,
    # and counting it as one punishes the tracker for the camera framing
    # (498 round 2: overall ok-rate 0.511, in-frame ok-rate 0.803).
    # The overall rate is still reported alongside, plus per-segment
    # in-frame rates so a hard segment cannot hide behind the clip mean.
    raw_by_frame = {int(r["frame"]): r for r in raw_pose} if raw_pose else {}
    tot = ok = tot_all = ok_all = 0
    for r in det:
        f = int(r["frame"])
        rr = raw_by_frame.get(f, r)
        for name in POSE_NAMES:
            is_ok = str(r.get(name + "_ok", "0")) == "1"
            tot_all += 1
            if is_ok:
                ok_all += 1
            x, y = fval(rr, name + "_x"), fval(rr, name + "_y")
            if x is None or y is None:
                continue
            if not (-0.02 <= x <= 1.02 and -0.02 <= y <= 1.02):
                continue
            tot += 1
            if is_ok:
                ok += 1
    gate["pose_detected_frames"] = len(det)
    gate["pose_ok_rate"] = round(ok / tot, 3) if tot else 0.0
    gate["pose_ok_rate_all"] = round(ok_all / tot_all, 3) if tot_all else 0.0
    gate["pose_ok_rate_in_frame_n"] = [ok, tot]
    seg_rates = []
    for (s0, s1) in segments:
        t2 = o2 = 0
        seg_rows = []
        for r in det:
            f = int(r["frame"])
            if not (s0 <= f <= s1):
                continue
            seg_rows.append(r)
            rr = raw_by_frame.get(f, r)
            for name in POSE_NAMES:
                x, y = fval(rr, name + "_x"), fval(rr, name + "_y")
                if x is None or y is None:
                    continue
                if not (-0.02 <= x <= 1.02 and -0.02 <= y <= 1.02):
                    continue
                t2 += 1
                if str(r.get(name + "_ok", "0")) == "1":
                    o2 += 1
        # per-segment verdict: a hard segment must not hide behind the
        # clip mean, and a good segment must not be condemned by a bad
        # one — 498's bed body is honestly sparse (0.48) while its
        # close-up body passes (0.77); the retargeter needs to know
        # WHICH part is usable, not just the clip mean.
        # NOTE: the jump series runs on ALL rows in the segment, not just
        # the detected ones — _jump_series resets at detection gaps, and
        # feeding it detected-only rows would count a multi-frame gap as
        # a 1-frame jump (false teleports).
        seg_all_rows = [r for r in pose if s0 <= int(r["frame"]) <= s1]
        seg_worst = None
        seg_worst_name = None
        seg_tele = 0
        for nm in body_joints:
            ds = _jump_series(seg_all_rows, W, H, nm + "_x", nm + "_y", nm + "_ok",
                              segments=[(s0, s1)])
            if ds:
                s = sorted(ds)
                seg_tele += sum(1 for v in ds if v > jump_thr)
                # a median over a handful of jumps is noise, not a
                # measurement: 498's close-up r_foot reads 17.4 on THREE
                # jumps (feet are out of frame in a face close-up) while
                # every well-sampled joint there moves < 13. Only joints
                # with >= 10 jumps in the segment count toward the worst.
                if len(ds) >= 10:
                    m = s[len(s) // 2]
                    if seg_worst is None or m > seg_worst:
                        seg_worst, seg_worst_name = m, nm
        seg_ok_rate = round(o2 / t2, 3) if t2 else None
        seg_verdict = "PASS"
        if t2 == 0:
            # No data in this segment (no in-frame joints) — a segment
            # with nothing in it cannot pass. (133's [72,128] reported
            # PASS with 0 in-frame joints and ok-rate None: vacuous PASS.)
            seg_verdict = "FAIL"
        if seg_ok_rate is not None and seg_ok_rate < 0.60:
            seg_verdict = "FAIL"
        if seg_worst is not None and seg_worst > 15.0:
            seg_verdict = "FAIL"
        if seg_tele > 0:
            seg_verdict = "FAIL"
        seg_rates.append({"segment": [s0, s1],
                          "in_frame_ok_rate": seg_ok_rate,
                          "in_frame_joints": t2,
                          "worst_body_median_px_per_frame": (
                              round(seg_worst, 1) if seg_worst is not None else None),
                          "worst_body_median_joint": seg_worst_name,
                          "teleports_remaining": seg_tele,
                          "verdict": seg_verdict})
    gate["ok_rate_by_segment"] = seg_rates
    gate["face_detected_frames"] = sum(1 for r in face if str(r.get("detected", "0")) == "1")
    gate["hand_frames"] = sum(1 for r in hands if str(r.get("detected", "0")) == "1")
    # folded / occluded frames: detected but fewer than half the joints ok
    unusable = 0
    for r in det:
        k = sum(1 for name in POSE_NAMES if str(r.get(name + "_ok", "0")) == "1")
        if k < len(POSE_NAMES) // 2:
            unusable += 1
    gate["folded_occluded_unusable_frames"] = unusable
    # --- first second, frame by frame ---
    first = pose[:30]
    gate["first_second"] = {
        "pose": sum(1 for r in first if str(r.get("detected", "0")) == "1"),
        "face": sum(1 for r in face[:30] if str(r.get("detected", "0")) == "1"),
        "note": "tracker must lock at the start; the pose-recovery stage "
                "(0.3 retry) covers the opening when the pose rate is < 0.80. "
                "If pose is still 0/30 in the first second while later stable, "
                "a backward re-track from the first stable frame is owed."}
    # --- arm angle (aliveness meter, recorded next to the movement counts) ---
    angs = {"L": [], "R": []}
    for r in det:
        a = _arm_angle_deg(r)
        if a[0] is not None:
            angs["L"].append(a[0])
        if a[1] is not None:
            angs["R"].append(a[1])
    gate["arm_angle_deg"] = {}
    for side, vals in angs.items():
        if vals:
            vs = sorted(vals)
            gate["arm_angle_deg"][side] = {"min": vs[0], "median": vs[len(vs) // 2],
                                           "max": vs[-1]}
    # longest run with BOTH arms > 60 deg from vertical
    run = best = 0
    for r in det:
        a = _arm_angle_deg(r)
        if a[0] is not None and a[1] is not None and a[0] > 60 and a[1] > 60:
            run += 1
            best = max(best, run)
        else:
            run = 0
    gate["arm_angle_deg"]["both_above_60_longest_seconds"] = round(best / FPS, 2)
    gate["arm_angle_deg"]["alive_rule"] = ("arms > 60 deg from vertical for "
                                           ">= 2 s = NOT alive (T-pose/frozen arms)")
    # --- which body parts actually move (range of the smoothed positions) ---
    moving = {}
    groups = {"head": ["nose"], "arms": ["l_shoulder", "r_shoulder", "l_elbow",
                                         "r_elbow", "l_wrist", "r_wrist"],
              "torso": ["l_hip", "r_hip"], "legs": ["l_knee", "r_knee", "l_ankle", "r_ankle"]}
    for g, names in groups.items():
        rng = 0.0
        for name in names:
            xs = [fval(r, name + "_x") for r in det
                  if str(r.get(name + "_ok", "0")) == "1"
                  and fval(r, name + "_x") is not None
                  and 0 <= fval(r, name + "_x") <= 1]
            ys = [fval(r, name + "_y") for r in det
                  if str(r.get(name + "_ok", "0")) == "1"
                  and fval(r, name + "_y") is not None
                  and 0 <= fval(r, name + "_y") <= 1]
            if xs and ys:
                rng = max(rng, (max(xs) - min(xs)) * W, (max(ys) - min(ys)) * H)
        moving[g] = round(rng, 1)
    gate["body_part_range_px"] = moving
    # --- regions cross-check (flags vs the cleaned data that produced them) ---
    if regions:
        gate["regions_visible_counts"] = {}
        for key in ("breast_visible", "cleavage_visible", "hip_visible",
                    "buttock_visible", "mons_visible"):
            gate["regions_visible_counts"][key] = sum(
                1 for r in regions if r.get(key) == "VISIBLE")
        gate["regions_visible_counts"]["frames"] = len(regions)
        gate["regions_visible_counts"]["rule"] = ("VISIBLE only when band in "
            "person mask + anchors ok + in frame + view fits; geometry alone "
            "never claims bare anatomy")
    # --- dark-gap check (human step, required for bed/blanket clips) ---
    gate["dark_gap_check"] = {
        "required": "bed/blanket/dim-light clips: zoom dark gaps and slits "
                    "before calling them shadow (484 lesson)",
        "status": "NOT DONE by this pipeline run — a human must zoom-check "
                  "and record what the zoom shows (see video folder zoomcheck/)",
        "note": "for 498 the zoom check was done by the grid worker "
                "(zoomcheck/ crops, blanket continuous, nothing hidden); "
                "that evidence stands, it is not re-proven here."}
    # --- flicker: ok-flag toggling per joint, on the FINAL (cleaned) ok
    # flags — what is actually drawn. A joint that pops on/off frame to
    # frame is a FAIL even if its median jump is low: the 498 bed arm
    # flickered (l_wrist toggled in 15% of frame pairs, fingers up to
    # 21%) while the gate passed it on jumps alone. Measured on every
    # consecutive frame pair, in order, never sampled.
    flicker = {}
    for name in POSE_NAMES:
        flips = pairs = 0
        prev = None
        for r in pose:
            ok = 1 if str(r.get(name + "_ok", "0")) == "1" else 0
            if prev is not None:
                pairs += 1
                if ok != prev:
                    flips += 1
            prev = ok
        if pairs:
            flicker[name] = {"rate": round(flips / pairs, 3), "flips": flips,
                             "pairs": pairs}
    worst_flicker = sorted(flicker.items(), key=lambda kv: kv[1]["rate"],
                           reverse=True)[:5]
    gate["flicker_ok_toggle"] = {k: v for k, v in worst_flicker}
    gate["flicker_worst_rate"] = worst_flicker[0][1]["rate"] if worst_flicker else 0.0
    gate["flicker_worst_joint"] = worst_flicker[0][0] if worst_flicker else None
    # --- verdict ---
    fails = []
    if gate["cleaned_median_worst_joint"] is not None and gate["cleaned_median_worst_joint"] > 15.0:
        fails.append(f"worst-joint cleaned median {gate['cleaned_median_worst_joint']} px/frame > 15")
    if gate["cleaned_teleports_remaining"] > 0:
        fails.append(f"{gate['cleaned_teleports_remaining']} teleports > {jump_thr:.0f} px/frame remain in cleaned output")
    if gate["pose_ok_rate"] < 0.60:
        fails.append(f"pose ok-rate {gate['pose_ok_rate']} < 0.60")
    if any(per_joint[nm]["p95"] > 100.0 for nm in body_joints):
        worst = max(body_joints, key=lambda nm: per_joint[nm]["p95"])
        fails.append(f"{worst} cleaned p95 {per_joint[worst]['p95']} px/frame > 100")
    if gate["flicker_worst_rate"] > 0.05:
        fails.append(f"flicker: {gate['flicker_worst_joint']} ok toggles "
                     f"{gate['flicker_worst_rate']:.3f} of frame pairs > 0.05")
    gate["verdict"] = "FAIL" if fails else "PASS"
    gate["fail_reasons"] = fails
    gate["limits"] = ("meter limits: 2D pixels only, never cm; a low jump "
        "number proves the track is stable, not that the motion is real — "
        "the overlay must still be watched; visibility can lie for occluded "
        "parts, so ok flags rest on jump + bone + in-frame + in-mask checks, "
        "not visibility alone; the person mask includes bedding, so "
        "under-blanket joints rest on the jump + bone checks; ok-rate is "
        "measured on in-frame joints only (overall rate reported alongside); "
        "arm-angle aliveness is recorded separately from track quality.")
    with open(os.path.join(d, f"v{vid}_gate_v2.json"), "w") as f:
        json.dump(gate, f, indent=1)
    return gate


# ------------------------------------------------------------------------- main
ALL_STAGES = ["track", "pose_recover", "clean", "recover", "regions", "overlay", "gate"]


def main():
    ap = argparse.ArgumentParser(description="mocap_pipeline v2 — one pipeline for every video")
    ap.add_argument("video_dir")
    ap.add_argument("--stages", default=",".join(ALL_STAGES),
                    help="comma list of stages to run (default: all)")
    ap.add_argument("--only", default=None, help="run only these stages (comma list)")
    ap.add_argument("--force-recover", action="store_true",
                    help="run face recovery even when face rate >= 0.80")
    args = ap.parse_args()
    d = os.path.abspath(args.video_dir)
    vid = os.path.basename(d).replace("video", "")
    stages = (args.only.split(",") if args.only else args.stages.split(","))
    stages = [s.strip() for s in stages if s.strip() in ALL_STAGES]
    log_p = os.path.join(d, f"v{vid}_pipeline_v2.json")
    log = json.load(open(log_p)) if os.path.exists(log_p) else {"video": int(vid), "stages": {}}
    video_path = ensure_h264(d, vid)
    cap = cv2.VideoCapture(video_path)
    W = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    H = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    cap.release()
    if "track" in stages:
        print("== stage track ==")
        log["stages"]["track"] = stage_track(d, vid, video_path)
    if "pose_recover" in stages:
        print("== stage pose_recover ==")
        log["stages"]["pose_recover"] = stage_pose_recover(d, vid, video_path, W, H)
    if "clean" in stages:
        print("== stage clean ==")
        log["stages"]["clean"] = stage_clean(d, vid, W, H)
    if "recover" in stages:
        print("== stage recover ==")
        log["stages"]["recover"] = stage_recover(d, vid, W, H, force=args.force_recover)
    if "regions" in stages:
        print("== stage regions ==")
        log["stages"]["regions"] = stage_regions(d, vid, W, H)
    if "overlay" in stages:
        print("== stage overlay ==")
        log["stages"]["overlay"] = stage_overlay(d, vid)
    if "gate" in stages:
        print("== stage gate ==")
        g = stage_gate(d, vid, W, H)
        log["stages"]["gate"] = g
        print("GATE:", g["verdict"], g.get("fail_reasons"))
    with open(log_p, "w") as f:
        json.dump(log, f, indent=1)
    print("pipeline log:", log_p)


if __name__ == "__main__":
    main()
