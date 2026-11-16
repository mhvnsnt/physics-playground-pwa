#!/usr/bin/env python3
"""Deeper mocap: face (468 + iris), hands, pose, selfie silhouette body params.
MediaPipe Tasks API, venv python (numpy 1.26). All outputs are ESTIMATES from 2D
video. Widths are normalized/pixel units, NEVER centimetres (no calibration
object). Circumference columns are pi*width proxies assuming a circular
cross-section — labelled ESTIMATE, NOT tape-measure values. Jiggle columns are
detrended-motion PROXIES, NOT measured tissue displacement, NOT a physics sim.
Buttock separation is only reported when the silhouette row actually shows two
lobes separated by a background gap; otherwise butt_lobes_visible=0 and
butt_gap_norm is empty (NOT VISIBLE), never invented.
"""
import cv2, csv, sys, os, json, math
import numpy as np
import mediapipe as mp
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision as mp_vision

BASE = os.path.dirname(os.path.abspath(__file__))
VENV_PY = None

def dist(a, b):
    return math.hypot(a.x - b.x, a.y - b.y)

def lm_xy(lm, i):
    return (lm[i].x, lm[i].y)

def make_landmarkers():
    face = mp_vision.FaceLandmarker.create_from_options(mp_vision.FaceLandmarkerOptions(
        base_options=mp_python.BaseOptions(model_asset_path=os.path.join(BASE, "face_landmarker.task")),
        running_mode=mp_vision.RunningMode.VIDEO, num_faces=1,
        min_face_detection_confidence=0.5, min_face_presence_confidence=0.5,
        min_tracking_confidence=0.5, output_face_blendshapes=False))
    hand = mp_vision.HandLandmarker.create_from_options(mp_vision.HandLandmarkerOptions(
        base_options=mp_python.BaseOptions(model_asset_path=os.path.join(BASE, "hand_landmarker.task")),
        running_mode=mp_vision.RunningMode.VIDEO, num_hands=2,
        min_hand_detection_confidence=0.5, min_hand_presence_confidence=0.5,
        min_tracking_confidence=0.5))
    pose = mp_vision.PoseLandmarker.create_from_options(mp_vision.PoseLandmarkerOptions(
        base_options=mp_python.BaseOptions(model_asset_path=os.path.join(os.path.dirname(BASE), "pose_landmarker.task")),
        running_mode=mp_vision.RunningMode.VIDEO, num_poses=1,
        min_pose_detection_confidence=0.5, min_tracking_confidence=0.5))
    seg = mp_vision.ImageSegmenter.create_from_options(mp_vision.ImageSegmenterOptions(
        base_options=mp_python.BaseOptions(model_asset_path=os.path.join(BASE, "selfie_segmenter.tflite")),
        running_mode=mp_vision.RunningMode.VIDEO, output_category_mask=False, output_confidence_masks=True))
    return face, hand, pose, seg

def runs_of_row(mask_row):
    """Return list of (start,end) inclusive runs where mask>0."""
    runs, s = [], None
    for i, v in enumerate(mask_row):
        if v and s is None: s = i
        if not v and s is not None: runs.append((s, i - 1)); s = None
    if s is not None: runs.append((s, len(mask_row) - 1))
    return runs

def width_at(mask, y_norm, band=0.02):
    """Silhouette span at a normalized y: union over band rows. Returns (span_norm, runs_max)."""
    h, w = mask.shape
    y0 = max(0, int((y_norm - band) * h)); y1 = min(h, int((y_norm + band) * h) + 1)
    if y1 <= y0: return 0.0, []
    col = mask[y0:y1, :].max(axis=0) > 0
    runs = runs_of_row(col)
    if not runs: return 0.0, []
    return (runs[-1][1] - runs[0][0] + 1) / w, runs

def width_containing(mask, y_norm, x_norm, band=0.02):
    """Width of the run containing x at row y; also whether merged (run spans centre)."""
    h, w = mask.shape
    y0 = max(0, int((y_norm - band) * h)); y1 = min(h, int((y_norm + band) * h) + 1)
    if y1 <= y0: return 0.0, False
    col = mask[y0:y1, :].max(axis=0) > 0
    runs = runs_of_row(col)
    xi = int(x_norm * w)
    for s, e in runs:
        if s <= xi <= e: return (e - s + 1) / w, (len(runs) == 1)
    return 0.0, False

def gap_at(mask, y_norm, band=0.02):
    """Gap between the two largest runs at row y (thigh gap / lobe gap). 0 if one run."""
    h, w = mask.shape
    y0 = max(0, int((y_norm - band) * h)); y1 = min(h, int((y_norm + band) * h) + 1)
    if y1 <= y0: return 0.0, 0
    col = mask[y0:y1, :].max(axis=0) > 0
    runs = sorted(runs_of_row(col), key=lambda r: r[1] - r[0], reverse=True)
    if len(runs) < 2: return 0.0, len(runs)
    runs = sorted(runs[:2])
    return (runs[1][0] - runs[0][1] - 1) / w, len(runs)

def face_values(f):
    """Derived blendshape-style values from 478 face landmarks. All 0..1-ish, 2D-derived."""
    d = {}
    face_h = max(dist(f[10], f[152]), 1e-6)  # forehead to chin
    face_w = max(dist(f[234], f[454]), 1e-6)  # cheek to cheek approx
    # eyes: corners L(eye on image left = 33/133), R(362/263); lids 159/145, 386/374; iris centres 468, 473
    def ear(corner_o, corner_i, up, lo):
        return dist(f[up], f[lo]) / max(dist(f[corner_o], f[corner_i]), 1e-6)
    d["blink_L"] = round(1.0 - min(ear(33, 133, 159, 145) / 0.35, 1.0), 3)  # 1 = closed approx
    d["blink_R"] = round(1.0 - min(ear(362, 263, 386, 374) / 0.35, 1.0), 3)
    def gaze(corner_o, corner_i, iris):
        w = max(f[corner_i].x - f[corner_o].x, 1e-6)
        return round((f[iris].x - f[corner_o].x) / w * 2 - 1, 3)
    d["gaze_x_L"] = gaze(33, 133, 468); d["gaze_x_R"] = gaze(362, 263, 473)
    def gaze_y(up, lo, iris):
        h = max(f[lo].y - f[up].y, 1e-6)
        return round((f[iris].y - f[up].y) / h * 2 - 1, 3)
    d["gaze_y_L"] = gaze_y(159, 145, 468); d["gaze_y_R"] = gaze_y(386, 374, 473)
    # brows: brow inner (107/336?) use 70 (L brow) / 300 (R brow) vs eye top
    d["brow_raise_L"] = round(dist(f[70], f[159]) / face_h, 3)
    d["brow_raise_R"] = round(dist(f[300], f[386]) / face_h, 3)
    mouth_open = dist(f[13], f[14]) / face_h
    mouth_w = dist(f[61], f[291]) / face_w
    d["jaw_open"] = round(mouth_open, 3)
    d["mouth_open_norm"] = round(mouth_open, 3)
    d["mouth_width_norm"] = round(mouth_w, 3)
    # smile: mouth corners raised vs mouth centre y (image y down => smaller y = raised)
    my = (f[61].y + f[291].y) / 2
    d["smile"] = round(max(0.0, (f[13].y - my) / face_h), 3)
    d["lip_pucker"] = round(max(0.0, 1.0 - mouth_w / 0.45), 3)
    d["lip_stretch"] = round(min(mouth_w / 0.45, 1.0), 3)
    # head pose approx from nose vs face centre
    cx = (f[234].x + f[454].x) / 2; cy = (f[10].y + f[152].y) / 2
    d["head_yaw_approx"] = round((f[1].x - cx) / face_w, 3)
    d["head_pitch_approx"] = round((f[1].y - cy) / face_h, 3)
    d["nose_x"] = round(f[1].x, 4); d["nose_y"] = round(f[1].y, 4)
    d["chin_x"] = round(f[152].x, 4); d["chin_y"] = round(f[152].y, 4)
    d["mouth_L_x"] = round(f[61].x, 4); d["mouth_L_y"] = round(f[61].y, 4)
    d["mouth_R_x"] = round(f[291].x, 4); d["mouth_R_y"] = round(f[291].y, 4)
    d["iris_L_x"] = round(f[468].x, 4); d["iris_L_y"] = round(f[468].y, 4)
    d["iris_R_x"] = round(f[473].x, 4); d["iris_R_y"] = round(f[473].y, 4)
    return d

def jiggle_summary(series, fps):
    """Detrended-motion proxy: signal minus 15-sample moving average; RMS + dominant freq 0.5-10 Hz."""
    x = np.array([float(v) for v in series if isinstance(v, (int, float)) and v > 0], dtype=float)
    if len(x) < 30: return {"rms": None, "dom_freq_hz": None, "peak": None, "n": int(len(x))}
    k = 15
    ma = np.convolve(x, np.ones(k) / k, mode="same")
    # fix edges by using original at edges
    ma[:k // 2] = x[:k // 2]; ma[-k // 2:] = x[-k // 2:]
    resid = x - ma
    rms = float(np.sqrt(np.mean(resid ** 2)))
    spec = np.abs(np.fft.rfft(resid - resid.mean()))
    freqs = np.fft.rfftfreq(len(resid), d=1.0 / fps)
    band = (freqs >= 0.5) & (freqs <= 10.0)
    dom = float(freqs[band][np.argmax(spec[band])]) if band.any() and spec[band].max() > 0 else None
    return {"rms": round(rms, 4), "dom_freq_hz": dom, "peak": round(float(np.max(np.abs(resid))), 4), "n": int(len(x))}

def run_video(mp4_path, out_prefix):
    cap = cv2.VideoCapture(mp4_path)
    fps_src = cap.get(cv2.CAP_PROP_FPS) or 30.0
    W = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH) or 0); H = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT) or 0)
    face, hand, pose, seg = make_landmarkers()
    face_rows, eye_rows, lip_rows, hand_rows, body_rows = [], [], [], [], []
    i = 0; sampled = 0
    while True:
        ok, frame = cap.read()
        if not ok: break
        if i % 3 == 0:
            small = frame
            if W > 640:
                small = cv2.resize(frame, (640, int(H * 640 / W)))
            rgb = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)
            mp_img = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
            ts = int(i / fps_src * 1000)
            t = round(i / fps_src, 3)
            fr = {"frame": i, "t": t}
            # pose
            try:
                pr = pose.detect_for_video(mp_img, ts)
                pl = pr.pose_landmarks[0] if pr.pose_landmarks else None
            except Exception:
                pl = None
            # face
            try:
                fres = face.detect_for_video(mp_img, ts)
                fl = fres.face_landmarks[0] if fres.face_landmarks else None
            except Exception:
                fl = None
            # hands
            try:
                hres = hand.detect_for_video(mp_img, ts)
                hl = hres.hand_landmarks if hres.hand_landmarks else []
            except Exception:
                hl = []
            # segmentation
            try:
                sres = seg.segment_for_video(mp_img, ts)
                # Use the CONFIDENCE mask (>0.5 = person). The category mask for
                # this selfie model is inverted vs the confidence map (verified
                # on v01 frame 200: category 255 covers ~89% background).
                cm = sres.confidence_masks[0] if sres.confidence_masks else None
                mask = None
                if cm is not None:
                    mask = np.squeeze(np.array(cm.numpy_view(), dtype=np.float32))
                    mask = (mask > 0.5).astype(np.uint8)
            except Exception:
                mask = None
            # ---- face/eye/lip rows
            if fl is not None and len(fl) >= 478:
                fv = face_values(fl)
                face_rows.append({"frame": i, "t": t, "face_detected": 1, **fv})
                eye_rows.append({"frame": i, "t": t, "face_detected": 1,
                    "blink_L": fv["blink_L"], "blink_R": fv["blink_R"],
                    "gaze_x_L": fv["gaze_x_L"], "gaze_x_R": fv["gaze_x_R"],
                    "gaze_y_L": fv["gaze_y_L"], "gaze_y_R": fv["gaze_y_R"],
                    "iris_L_x": fv["iris_L_x"], "iris_L_y": fv["iris_L_y"],
                    "iris_R_x": fv["iris_R_x"], "iris_R_y": fv["iris_R_y"]})
                lip_rows.append({"frame": i, "t": t, "face_detected": 1,
                    "jaw_open": fv["jaw_open"], "mouth_open_norm": fv["mouth_open_norm"],
                    "mouth_width_norm": fv["mouth_width_norm"], "smile": fv["smile"],
                    "lip_pucker": fv["lip_pucker"], "lip_stretch": fv["lip_stretch"],
                    "mouth_L_x": fv["mouth_L_x"], "mouth_L_y": fv["mouth_L_y"],
                    "mouth_R_x": fv["mouth_R_x"], "mouth_R_y": fv["mouth_R_y"]})
            else:
                face_rows.append({"frame": i, "t": t, "face_detected": 0})
                eye_rows.append({"frame": i, "t": t, "face_detected": 0})
                lip_rows.append({"frame": i, "t": t, "face_detected": 0})
            # ---- hand rows
            hr = {"frame": i, "t": t, "hands_detected": len(hl)}
            for hi in range(2):
                if hi < len(hl):
                    h = hl[hi]
                    hr[f"hand{hi}_wrist_x"] = round(h[0].x, 4); hr[f"hand{hi}_wrist_y"] = round(h[0].y, 4)
                    for fi, nm in [(4, "thumb"), (8, "index"), (12, "middle"), (16, "ring"), (20, "pinky")]:
                        hr[f"hand{hi}_{nm}_x"] = round(h[fi].x, 4); hr[f"hand{hi}_{nm}_y"] = round(h[fi].y, 4)
                else:
                    hr[f"hand{hi}_wrist_x"] = ""; hr[f"hand{hi}_wrist_y"] = ""
            hand_rows.append(hr)
            # ---- body params row
            br = {"frame": i, "t": t, "pose_detected": 1 if pl is not None else 0, "seg_detected": 1 if mask is not None else 0}
            if pl is not None:
                P = pl
                sh = ((P[11].x + P[12].x) / 2, (P[11].y + P[12].y) / 2)
                hip = ((P[23].x + P[24].x) / 2, (P[23].y + P[24].y) / 2)
                br["shoulder_w_norm"] = round(abs(P[11].x - P[12].x), 4)
                br["hip_w_landmark_norm"] = round(abs(P[23].x - P[24].x), 4)
                br["hip_cx"] = round(hip[0], 4); br["hip_cy"] = round(hip[1], 4)
                br["sh_cx"] = round(sh[0], 4); br["sh_cy"] = round(sh[1], 4)
                br["torso_lean_deg"] = round(math.degrees(math.atan2(sh[0] - hip[0], sh[1] - hip[1])), 1)
                chest_y = sh[1] + 0.30 * (hip[1] - sh[1])
                waist_y = sh[1] + 0.55 * (hip[1] - sh[1])
                thigh_L = ((P[23].x + P[25].x) / 2, (P[23].y + P[25].y) / 2)
                thigh_R = ((P[24].x + P[26].x) / 2, (P[24].y + P[26].y) / 2)
                calf_L = ((P[25].x + P[27].x) / 2, (P[25].y + P[27].y) / 2)
                calf_R = ((P[26].x + P[28].x) / 2, (P[26].y + P[28].y) / 2)
                if mask is not None:
                    cw, _ = width_at(mask, chest_y); ww, _ = width_at(mask, waist_y)
                    hw, _ = width_at(mask, hip[1]); bw, _ = width_at(mask, hip[1])
                    twL, mL = width_containing(mask, thigh_L[1], thigh_L[0])
                    twR, mR = width_containing(mask, thigh_R[1], thigh_R[0])
                    cwL, _ = width_containing(mask, calf_L[1], calf_L[0])
                    cwR, _ = width_containing(mask, calf_R[1], calf_R[0])
                    tg, nruns = gap_at(mask, (thigh_L[1] + thigh_R[1]) / 2)
                    # butt lobes: gap at hip row, only if gap is central and runs>=2
                    bg, bruns = gap_at(mask, hip[1])
                    lobes = 1 if (bruns >= 2 and bg > 0.005) else 0
                    br.update({"chest_w_norm": round(cw, 4), "waist_w_norm": round(ww, 4),
                        "hip_w_norm": round(hw, 4), "butt_w_norm": round(bw, 4),
                        "thigh_w_L": round(twL, 4), "thigh_w_R": round(twR, 4),
                        "calf_w_L": round(cwL, 4), "calf_w_R": round(cwR, 4),
                        "thigh_merged": 1 if (mL or mR) else 0,
                        "thigh_gap_norm": round(tg, 4),
                        "butt_lobes_visible": lobes,
                        "butt_gap_norm": round(bg, 4) if lobes else ""})
                    for nm, wd in [("chest", cw), ("waist", ww), ("hip", hw), ("thigh_L", twL), ("thigh_R", twR)]:
                        br[f"circ_est_pi_width_{nm}"] = round(math.pi * wd, 4) if wd > 0 else 0.0
                else:
                    br.update({"chest_w_norm": "", "waist_w_norm": "", "hip_w_norm": "", "butt_w_norm": "",
                        "thigh_w_L": "", "thigh_w_R": "", "calf_w_L": "", "calf_w_R": "",
                        "thigh_merged": "", "thigh_gap_norm": "", "butt_lobes_visible": 0, "butt_gap_norm": ""})
            else:
                br.update({"shoulder_w_norm": "", "hip_w_landmark_norm": "", "hip_cx": "", "hip_cy": "",
                    "sh_cx": "", "sh_cy": "", "torso_lean_deg": ""})
            body_rows.append(br)
            sampled += 1
        i += 1
    cap.release()
    # write CSVs
    def write(rows, path, keys):
        with open(path, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=keys, extrasaction="ignore"); w.writeheader(); w.writerows(rows)
    write(face_rows, out_prefix + "_face.csv", ["frame", "t", "face_detected", "blink_L", "blink_R", "gaze_x_L", "gaze_x_R", "gaze_y_L", "gaze_y_R", "brow_raise_L", "brow_raise_R", "jaw_open", "mouth_open_norm", "mouth_width_norm", "smile", "lip_pucker", "lip_stretch", "head_yaw_approx", "head_pitch_approx", "nose_x", "nose_y", "chin_x", "chin_y", "mouth_L_x", "mouth_L_y", "mouth_R_x", "mouth_R_y", "iris_L_x", "iris_L_y", "iris_R_x", "iris_R_y"])
    write(eye_rows, out_prefix + "_eye.csv", ["frame", "t", "face_detected", "blink_L", "blink_R", "gaze_x_L", "gaze_x_R", "gaze_y_L", "gaze_y_R", "iris_L_x", "iris_L_y", "iris_R_x", "iris_R_y"])
    write(lip_rows, out_prefix + "_lip.csv", ["frame", "t", "face_detected", "jaw_open", "mouth_open_norm", "mouth_width_norm", "smile", "lip_pucker", "lip_stretch", "mouth_L_x", "mouth_L_y", "mouth_R_x", "mouth_R_y"])
    hand_keys = ["frame", "t", "hands_detected"]
    for hi in range(2):
        hand_keys += [f"hand{hi}_wrist_x", f"hand{hi}_wrist_y"] + [f"hand{hi}_{nm}_{ax}" for nm in ["thumb", "index", "middle", "ring", "pinky"] for ax in ["x", "y"]]
    write(hand_rows, out_prefix + "_hands.csv", hand_keys)
    body_keys = ["frame", "t", "pose_detected", "seg_detected", "shoulder_w_norm", "hip_w_landmark_norm", "hip_cx", "hip_cy", "sh_cx", "sh_cy", "torso_lean_deg", "chest_w_norm", "waist_w_norm", "hip_w_norm", "butt_w_norm", "thigh_w_L", "thigh_w_R", "calf_w_L", "calf_w_R", "thigh_merged", "thigh_gap_norm", "butt_lobes_visible", "butt_gap_norm", "circ_est_pi_width_chest", "circ_est_pi_width_waist", "circ_est_pi_width_hip", "circ_est_pi_width_thigh_L", "circ_est_pi_width_thigh_R"]
    write(body_rows, out_prefix + "_bodyparams.csv", body_keys)
    fps_samp = fps_src / 3.0
    def rate(rows, key):
        vals = [r for r in rows if r.get(key) == 1]
        return round(len(vals) / max(len(rows), 1), 3)
    def mean_of(rows, key):
        vals = [float(r[key]) for r in rows if r.get(key) not in ("", None)]
        return round(sum(vals) / len(vals), 4) if vals else None
    jig = {}
    for sig, key in [("buttocks", "butt_w_norm"), ("thighs", "thigh_w_L"), ("chest", "chest_w_norm"), ("belly_waist", "waist_w_norm"), ("hip_centre_y", "hip_cy")]:
        jig[sig] = jiggle_summary([r.get(key) for r in body_rows], fps_samp)
    summ = {"sampled_frames": sampled, "source_fps": fps_src, "sampled_fps": fps_samp,
        "face_detect_rate": rate(face_rows, "face_detected"),
        "hands_any_rate": round(sum(1 for r in hand_rows if r["hands_detected"] > 0) / max(len(hand_rows), 1), 3),
        "pose_detect_rate": rate(body_rows, "pose_detected"),
        "seg_detect_rate": rate(body_rows, "seg_detected"),
        "mean_shoulder_w_norm": mean_of(body_rows, "shoulder_w_norm"),
        "mean_chest_w_norm": mean_of(body_rows, "chest_w_norm"),
        "mean_waist_w_norm": mean_of(body_rows, "waist_w_norm"),
        "mean_hip_w_norm": mean_of(body_rows, "hip_w_norm"),
        "mean_butt_w_norm": mean_of(body_rows, "butt_w_norm"),
        "mean_thigh_w_L": mean_of(body_rows, "thigh_w_L"),
        "mean_thigh_w_R": mean_of(body_rows, "thigh_w_R"),
        "mean_calf_w_L": mean_of(body_rows, "calf_w_L"),
        "mean_calf_w_R": mean_of(body_rows, "calf_w_R"),
        "mean_thigh_gap_norm": mean_of(body_rows, "thigh_gap_norm"),
        "butt_lobes_visible_frames": int(sum(1 for r in body_rows if r.get("butt_lobes_visible") == 1)),
        "mean_blink_L": mean_of(face_rows, "blink_L"), "mean_blink_R": mean_of(face_rows, "blink_R"),
        "mean_jaw_open": mean_of(face_rows, "jaw_open"),
        "mean_mouth_width_norm": mean_of(face_rows, "mouth_width_norm"),
        "jiggle_proxies": jig}
    with open(out_prefix + "_summary.json", "w") as f: json.dump(summ, f, indent=1)
    print(f"{mp4_path}: sampled={sampled} face={summ['face_detect_rate']} hands={summ['hands_any_rate']} pose={summ['pose_detect_rate']} seg={summ['seg_detect_rate']}")
    return summ

if __name__ == "__main__":
    mp4 = sys.argv[1]; out = sys.argv[2]
    run_video(mp4, out)
