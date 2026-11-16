#!/usr/bin/env python3
"""Warm-start re-track of a video opening (first-second lock-on fix).

For a video flagged by lockon_check.py: re-track frames 0..first-stable-frame
with a BACKWARD VIDEO-mode pass — feed frames to the landmarker in reverse
order (stable frame first, then stable-1 ... 0) with increasing timestamps,
so the tracker seeds on a frame where it already works and follows the subject
backward into the opening. Proven on video 454 (2026-11-05): backward VIDEO
recovered 61/61 pose frames in 0-60, vs 53/61 forward-with-low-threshold and
46/61 IMAGE mode. IMAGE mode is kept only as a fallback when NO stable frame
exists in the first 120 frames.

Rows are merged ADD-ONLY: a re-tracked row replaces an original row only where
the original was not-detected and the re-track detected. A good VIDEO-mode
detection is never overwritten. Originals are backed up as *.pre-lockon first
(first run only — never overwrite a backup with an already re-tracked file).

Face/hands/blendshapes/eyes-lips are re-tracked in the same pass. If the
re-track finds no face/hands in the opening, those rows stay not-detected:
genuinely-not-visible frames are never filled in.

Usage (venv python + LD_LIBRARY_PATH, same as the tracker):
  LD_LIBRARY_PATH=~/workspace/video-mocap/lib \
  ~/workspace/video-mocap/venv/bin/python retrack_opening.py \
    --video-dir ~/workspace/video-mocap/video454 --video v454.mp4
"""
import argparse, csv, json, math, os, shutil

POSE_NAMES = ["nose","l_eye_in","l_eye","l_eye_out","r_eye_in","r_eye","r_eye_out","l_ear","r_ear","l_mouth","r_mouth",
"l_shoulder","r_shoulder","l_elbow","r_elbow","l_wrist","r_wrist","l_pinky","r_pinky","l_index","r_index",
"l_thumb","r_thumb","l_hip","r_hip","l_knee","r_knee","l_ankle","r_ankle","l_heel","r_heel","l_foot","r_foot"]
EYE_KEYS = ["eyeBlinkLeft", "eyeBlinkRight", "eyeLookUpLeft", "eyeLookUpRight", "eyeLookDownLeft",
            "eyeLookDownRight", "eyeLookInLeft", "eyeLookInRight", "eyeLookOutLeft", "eyeLookOutRight",
            "browInnerUp", "browOuterUpLeft", "browOuterUpRight", "browDownLeft", "browDownRight",
            "jawOpen", "mouthSmileLeft", "mouthSmileRight", "mouthFrownLeft", "mouthFrownRight",
            "mouthPucker", "mouthStretchLeft", "mouthStretchRight", "mouthLowerDownLeft",
            "mouthLowerDownRight", "mouthUpperUpLeft", "mouthUpperUpRight", "cheekPuff"]

def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1]) if a and b else None

def load_csv(path):
    with open(path, newline="") as f:
        r = csv.DictReader(f)
        return list(r), (r.fieldnames or [])

def save_csv(path, rows, fieldnames):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in fieldnames})

def first_stable(pose_rows, cap=120):
    det = [str(r.get("detected", "")).strip() == "1" for r in pose_rows]
    for i in range(min(cap, len(det))):
        if det[i] and all(det[i:i + 11]):
            return i
    return None

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--video-dir", required=True)
    ap.add_argument("--video", required=True)
    ap.add_argument("--window", type=int, default=30)
    ap.add_argument("--seed-pad", type=int, default=30,
                    help="extra stable frames past the window to seed from (default 30)")
    args = ap.parse_args()
    base = args.video_dir
    tag = os.path.basename(os.path.normpath(base)).replace("video", "")
    files = {
        "pose": f"v{tag}_pose.csv",
        "face": f"v{tag}_face_mesh.csv",
        "blend": f"v{tag}_face_blendshapes.csv",
        "eyes": f"v{tag}_eyes_lips.csv",
        "hands": f"v{tag}_hands.csv",
    }
    data = {}
    for k, fn in files.items():
        p = os.path.join(base, fn)
        data[k] = load_csv(p) if os.path.exists(p) else ([], [])
    pose_rows, pose_fields = data["pose"]
    stable = first_stable(pose_rows)
    # Seed frame: a stable frame past the window when one exists, so the
    # backward pass has a solid run-up. Re-track window = 0..window-1 always
    # (the check measures the whole opening).
    if stable is not None:
        seed = max(stable, args.window) + args.seed_pad
        seed = min(seed, len(pose_rows) - 1)
        method = "backward-video"
    else:
        seed = None
        method = "image-fallback"
    end = args.window
    print(f"video {tag}: method={method} first_stable={stable} seed={seed} "
          f"re-tracking frames 0..{end - 1}")

    import cv2
    import mediapipe as mp
    from mediapipe.tasks import python as mp_python
    from mediapipe.tasks.python import vision as mp_vision

    video_path = os.path.join(base, args.video)
    pose_task = os.path.join(base, "pose_landmarker.task")
    if not os.path.exists(pose_task):
        pose_task = os.path.expanduser("~/workspace/video-mocap/pose_landmarker.task")
    face_task = os.path.join(base, "face_landmarker.task")
    hand_task = os.path.join(base, "hand_landmarker.task")

    cap = cv2.VideoCapture(video_path)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    # read frames 0..seed into memory (seed <= 150 frames by construction)
    frames = {}
    i = 0
    while i <= (seed if seed is not None else end - 1):
        ok, frame = cap.read()
        if not ok:
            break
        frames[i] = frame
        i += 1
    cap.release()
    order = list(range(seed, -1, -1)) if seed is not None else list(range(end))
    order = [f for f in order if f in frames]

    report = {"video": tag, "method": method, "first_stable_frame": stable,
              "seed_frame": seed, "retracked_frames": sorted(f for f in order if f < end),
              "pose_before": 0, "pose_after": 0, "face_before": 0, "face_after": 0,
              "hands_before": 0, "hands_after": 0}
    for j, r in enumerate(pose_rows[:end]):
        if str(r.get("detected", "")).strip() == "1":
            report["pose_before"] += 1
    face_rows0 = data["face"][0]
    for j, r in enumerate(face_rows0[:end]):
        if str(r.get("detected", "")).strip() == "1":
            report["face_before"] += 1
    hands_rows0 = data["hands"][0]
    for j, r in enumerate(hands_rows0[:end]):
        if str(r.get("detected", "")).strip() == "1":
            report["hands_before"] += 1

    new_pose, new_face, new_blend, new_eyes, new_hands = {}, {}, {}, {}, {}
    if method == "backward-video":
        pose_opts = mp_vision.PoseLandmarkerOptions(
            base_options=mp_python.BaseOptions(model_asset_path=pose_task),
            running_mode=mp_vision.RunningMode.VIDEO, num_poses=1,
            min_pose_detection_confidence=0.5, min_tracking_confidence=0.5)
        face_opts = mp_vision.FaceLandmarkerOptions(
            base_options=mp_python.BaseOptions(model_asset_path=face_task),
            running_mode=mp_vision.RunningMode.VIDEO, num_faces=1,
            output_face_blendshapes=True, output_facial_transformation_matrixes=False)
        hand_opts = mp_vision.HandLandmarkerOptions(
            base_options=mp_python.BaseOptions(model_asset_path=hand_task),
            running_mode=mp_vision.RunningMode.VIDEO, num_hands=2)
        detect = lambda lm, img, ts: (lm.detect_for_video(img, ts), )
    else:
        pose_opts = mp_vision.PoseLandmarkerOptions(
            base_options=mp_python.BaseOptions(model_asset_path=pose_task),
            running_mode=mp_vision.RunningMode.IMAGE, num_poses=1,
            min_pose_detection_confidence=0.5)
        face_opts = mp_vision.FaceLandmarkerOptions(
            base_options=mp_python.BaseOptions(model_asset_path=face_task),
            running_mode=mp_vision.RunningMode.IMAGE, num_faces=1,
            output_face_blendshapes=True, output_facial_transformation_matrixes=False)
        hand_opts = mp_vision.HandLandmarkerOptions(
            base_options=mp_python.BaseOptions(model_asset_path=hand_task),
            running_mode=mp_vision.RunningMode.IMAGE, num_hands=2)
        detect = None

    with mp_vision.PoseLandmarker.create_from_options(pose_opts) as pose, \
         mp_vision.FaceLandmarker.create_from_options(face_opts) as face, \
         mp_vision.HandLandmarker.create_from_options(hand_opts) as hand:
        for k, fi in enumerate(order):
            frame = frames[fi]
            mp_img = mp.Image(image_format=mp.ImageFormat.SRGB,
                              data=cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
            if method == "backward-video":
                ts = int(k / fps * 1000)
                pr = pose.detect_for_video(mp_img, ts)
                fr = face.detect_for_video(mp_img, ts)
                hr = hand.detect_for_video(mp_img, ts)
            else:
                pr = pose.detect(mp_img)
                fr = face.detect(mp_img)
                hr = hand.detect(mp_img)
            if fi >= end:
                continue  # seed run-up frames: tracking state only, not recorded
            t = round(fi / fps, 3)
            plm = pr.pose_landmarks[0] if pr.pose_landmarks else None
            prow = {"frame": fi, "t": t, "detected": 1 if plm else 0}
            if plm:
                for idx, n in enumerate(POSE_NAMES):
                    lm = plm[idx]
                    prow[f"{n}_x"] = round(lm.x, 4); prow[f"{n}_y"] = round(lm.y, 4)
                    prow[f"{n}_z"] = round(lm.z, 4)
                    prow[f"{n}_v"] = round(getattr(lm, "visibility", 1.0), 3)
                hx = (plm[23].x + plm[24].x) / 2; hy = (plm[23].y + plm[24].y) / 2
                sx = (plm[11].x + plm[12].x) / 2; sy = (plm[11].y + plm[12].y) / 2
                prow.update({"hip_cx": round(hx, 4), "hip_cy": round(hy, 4),
                             "sh_cx": round(sx, 4), "sh_cy": round(sy, 4),
                             "torso_lean_deg": round(math.degrees(math.atan2(sx - hx, sy - hy)), 1),
                             "hip_width": round(abs(plm[23].x - plm[24].x), 4),
                             "shoulder_width": round(abs(plm[11].x - plm[12].x), 4),
                             "sh_hip_dy": round(sy - hy, 4)})
            new_pose[fi] = prow
            flm = fr.face_landmarks[0] if fr.face_landmarks else None
            frow = {"frame": fi, "t": t, "detected": 1 if flm else 0}
            if flm:
                for idx, lm in enumerate(flm):
                    frow[f"lm{idx}_x"] = round(lm.x, 4); frow[f"lm{idx}_y"] = round(lm.y, 4)
                    frow[f"lm{idx}_z"] = round(lm.z, 4)
            new_face[fi] = frow
            brow = {"frame": fi, "t": t, "detected": 1 if fr.face_blendshapes else 0}
            if fr.face_blendshapes:
                for c in fr.face_blendshapes[0]:
                    brow[c.category_name] = round(c.score, 4)
            new_blend[fi] = brow
            erow = {"frame": fi, "t": t, "detected": 1 if flm else 0}
            if flm:
                def P(idx): return (flm[idx].x, flm[idx].y)
                l_eye_w = dist(P(33), P(133)); r_eye_w = dist(P(263), P(362))
                l_c = ((P(33)[0] + P(133)[0]) / 2, (P(33)[1] + P(133)[1]) / 2)
                r_c = ((P(263)[0] + P(362)[0]) / 2, (P(263)[1] + P(362)[1]) / 2)
                l_iris = (sum(flm[k].x for k in range(468, 473)) / 5, sum(flm[k].y for k in range(468, 473)) / 5)
                r_iris = (sum(flm[k].x for k in range(473, 478)) / 5, sum(flm[k].y for k in range(473, 478)) / 5)
                mw = dist(P(61), P(291)); mh = dist(P(13), P(14))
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
                    d = {c.category_name: round(c.score, 4) for c in fr.face_blendshapes[0]}
                    for kk in EYE_KEYS:
                        erow[kk] = d.get(kk, "")
            new_eyes[fi] = erow
            hrow = {"frame": fi, "t": t, "detected": 1 if hr.hand_landmarks else 0,
                    "n_hands": len(hr.hand_landmarks)}
            for hi, hl in enumerate(hr.hand_landmarks):
                for j, lm in enumerate(hl):
                    hrow[f"hand{hi}_lm{j}_x"] = round(lm.x, 4)
                    hrow[f"hand{hi}_lm{j}_y"] = round(lm.y, 4)
                    hrow[f"hand{hi}_lm{j}_z"] = round(lm.z, 4)
                if hr.handedness and hi < len(hr.handedness):
                    hrow[f"hand{hi}_label"] = hr.handedness[hi][0].category_name
            new_hands[fi] = hrow

    # back up originals (first run only), then merge add-only
    for k, fn in files.items():
        p = os.path.join(base, fn)
        if os.path.exists(p) and not os.path.exists(p + ".pre-lockon"):
            shutil.copy2(p, p + ".pre-lockon")

    def merge_add_only(rows, new, fields):
        for i, r in new.items():
            if i < len(rows):
                old_det = str(rows[i].get("detected", "")).strip() == "1"
                new_det = str(r.get("detected", "")).strip() == "1"
                if not old_det and new_det:
                    rows[i] = {f: r.get(f, rows[i].get(f, "")) for f in fields}
        return rows

    save_csv(os.path.join(base, files["pose"]),
             merge_add_only(data["pose"][0], new_pose, pose_fields), pose_fields)
    for k, new in (("face", new_face), ("blend", new_blend), ("eyes", new_eyes),
                   ("hands", new_hands)):
        rows, fields = data[k]
        if rows and fields:
            save_csv(os.path.join(base, files[k]),
                     merge_add_only(rows, new, fields), fields)

    def count_det(path, upto):
        if not os.path.exists(path):
            # FIX 2026-11-05 batch1 (video331): a channel with no standard-named
            # csv (e.g. hands tracked only as vhands.csv) must count as 0
            # detected, not crash the report after the merge already saved.
            return 0, list(range(upto))
        rr, _ = load_csv(path)
        return sum(1 for r in rr[:upto]
                   if str(r.get("detected", "")).strip() == "1"), \
               [j for j, r in enumerate(rr[:upto])
                if str(r.get("detected", "")).strip() != "1"]
    report["pose_after"], report["still_not_visible_pose"] = count_det(
        os.path.join(base, files["pose"]), end)
    report["face_after"], report["still_not_visible_face"] = count_det(
        os.path.join(base, files["face"]), end)
    report["hands_after"], report["still_not_visible_hands"] = count_det(
        os.path.join(base, files["hands"]), end)
    report["backups"] = [fn + ".pre-lockon" for fn in files.values()]
    json.dump(report, open(os.path.join(base, f"v{tag}_lockon_report.json"), "w"), indent=1)
    print(json.dumps(report, indent=1))

if __name__ == "__main__":
    main()
