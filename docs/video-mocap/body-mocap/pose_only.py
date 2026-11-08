#!/usr/bin/env python3
"""Pose-only pass: generate a standard vNNN_pose.csv for videos tracked
face-only (no pose landmarks saved) or early videos whose pose data lives
only as aggregates. VIDEO-mode PoseLandmarker, same columns as track462.py.

Usage (venv python + LD_LIBRARY_PATH):
  LD_LIBRARY_PATH=~/workspace/video-mocap/lib \
  ~/workspace/video-mocap/venv/bin/python pose_only.py \
    --video-dir ~/workspace/video-mocap/video367 --video v367.mp4
"""
import argparse, csv, json, math, os

POSE_NAMES = ["nose","l_eye_in","l_eye","l_eye_out","r_eye_in","r_eye","r_eye_out","l_ear","r_ear","l_mouth","r_mouth",
"l_shoulder","r_shoulder","l_elbow","r_elbow","l_wrist","r_wrist","l_pinky","r_pinky","l_index","r_index",
"l_thumb","r_thumb","l_hip","r_hip","l_knee","r_knee","l_ankle","r_ankle","l_heel","r_heel","l_foot","r_foot"]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--video-dir", required=True)
    ap.add_argument("--video", required=True)
    ap.add_argument("--tag", default=None)
    args = ap.parse_args()
    base = args.video_dir
    tag = args.tag or os.path.basename(os.path.normpath(base)).replace("video", "")
    video_path = os.path.join(base, args.video)
    pose_task = os.path.join(base, "pose_landmarker.task")
    if not os.path.exists(pose_task):
        pose_task = os.path.expanduser("~/workspace/video-mocap/pose_landmarker.task")

    import cv2
    import mediapipe as mp
    from mediapipe.tasks import python as mp_python
    from mediapipe.tasks.python import vision as mp_vision

    cap = cv2.VideoCapture(video_path)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    W = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)); H = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    pose_opts = mp_vision.PoseLandmarkerOptions(
        base_options=mp_python.BaseOptions(model_asset_path=pose_task),
        running_mode=mp_vision.RunningMode.VIDEO, num_poses=1,
        min_pose_detection_confidence=0.5, min_tracking_confidence=0.5)
    rows = []
    with mp_vision.PoseLandmarker.create_from_options(pose_opts) as pose:
        i = 0
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            ts_ms = int(i / fps * 1000)
            mp_img = mp.Image(image_format=mp.ImageFormat.SRGB,
                              data=cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
            pr = pose.detect_for_video(mp_img, ts_ms)
            t = round(i / fps, 3)
            plm = pr.pose_landmarks[0] if pr.pose_landmarks else None
            prow = {"frame": i, "t": t, "detected": 1 if plm else 0}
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
            rows.append(prow)
            i += 1
            if i % 300 == 0:
                print(f"frame {i}", flush=True)
    cap.release()
    out = os.path.join(base, f"v{tag}_pose.csv")
    keys = []
    for r in rows:
        for k in r:
            if k not in keys:
                keys.append(k)
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader(); w.writerows(rows)
    det = sum(1 for r in rows if r["detected"])
    print(json.dumps({"video": tag, "frames": len(rows), "pose_detected": det,
                      "csv": out}))

if __name__ == "__main__":
    main()
