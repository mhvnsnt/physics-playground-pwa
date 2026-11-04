"""Video pipeline: frames in order -> MediaPipe Pose -> physics-notes/1.
Input here is ONLY a local synthetic test video (ffmpeg testsrc2, 60fps)
plus, separately, one local rendered Astra still, to show the pose path
on a humanoid figure. No gated video is downloaded, no user video used.
Output: physics-notes JSON with, per frame: time, landmark count,
33-landmark pose points when detected (x,y,visibility), and a motion
signal (mean absolute frame difference) so a physics reaction can be
timed even when no person is in frame.
MediaPipe Pose in this run: mediapipe 1.2.0, static_image_mode=True,
model_complexity=0, min_detection_confidence=0.5.
"""
import json, os, sys
import cv2
import mediapipe as mp
from mediapipe.tasks.python import BaseOptions
from mediapipe.tasks.python.vision import PoseLandmarker, PoseLandmarkerOptions, RunningMode

FRAMES = "/home/hatch/workspace/five-other-v2/video/frames"
OUT = "/home/hatch/workspace/five-other-v2/video/physics-notes.json"
MODEL = "/home/hatch/workspace/five-other-v2/video/pose_landmarker_lite.task"
opts = PoseLandmarkerOptions(base_options=BaseOptions(model_asset_path=MODEL),
                             running_mode=RunningMode.IMAGE, num_poses=1,
                             min_pose_detection_confidence=0.5)
files = sorted(f for f in os.listdir(FRAMES) if f.endswith(".png"))
notes = {"schema": "physique-lab.physics-notes/1", "fps": 60,
         "source": "local synthetic testsrc2 video only, 2s, 120 frames",
         "frames": []}
prev = None
with PoseLandmarker.create_from_options(opts) as landmarker:
    for i, name in enumerate(files):
        img = cv2.imread(os.path.join(FRAMES, name))
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        motion = 0.0
        if prev is not None:
            motion = float(cv2.mean(cv2.absdiff(gray, prev))[0])
        prev = gray
        mp_img = mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
        res = landmarker.detect(mp_img)
        landmarks = []
        if res.pose_landmarks:
            landmarks = [{"x": round(l.x, 4), "y": round(l.y, 4),
                          "visibility": round(l.visibility, 3)}
                         for l in res.pose_landmarks[0]]
        notes["frames"].append({"frame": i + 1, "time_s": round(i / 60, 4),
                                "landmark_count": len(landmarks),
                                "landmarks": landmarks, "motion_signal": round(motion, 3)})

# Pose path on a humanoid figure: one local Astra render still.
still = "/home/hatch/workspace/real-model-demo/still_14.png"
still_landmarks = 0
if os.path.exists(still):
    img = cv2.imread(still)
    mp_img = mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
    with PoseLandmarker.create_from_options(opts) as p2:
        r = p2.detect(mp_img)
        still_landmarks = len(r.pose_landmarks[0]) if r.pose_landmarks else 0
notes["still_check"] = {"file": still, "landmark_count": still_landmarks}
json.dump(notes, open(OUT, "w"), indent=2)
detected = sum(1 for f in notes["frames"] if f["landmark_count"] > 0)
print(f"frames={len(notes['frames'])} frames_with_pose={detected} "
      f"still_landmarks={still_landmarks} "
      f"motion_first={notes['frames'][0]['motion_signal']} "
      f"motion_max={max(f['motion_signal'] for f in notes['frames'])}")
print("OUT", OUT)
