"""Honeybebou face+hand tracking — adapted from _adri-performance-20261108/track/track.py.
Runs MediaPipe Face Landmarker (478 pts + 52 ARKit blendshapes + face matrix)
and Hand Landmarker (2 hands) over the Honeybebou reel, 216 frames.
Output: tracked.json (all 478 landmarks per frame, blendshapes, matrix, hands).
Run with the workdir venv: ./venv-mp/bin/python track_honey.py
"""
import json, os
import cv2
import numpy as np
import mediapipe as mp
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision

BASE = '/home/hatch/workspace/_honeybebou-face-20261117'
TASK_DIR = '/home/hatch/workspace/_adri-performance-20261108/track'
VIDEO = '/tmp/honeybebou-reel/reel_h264.mp4'  # H.264 transcode of the repo-stored AV1 (OpenCV's ffmpeg lacks AV1); same 216 frames, same fps
OUT = BASE + '/tracked.json'

cap = cv2.VideoCapture(VIDEO)
fps = cap.get(cv2.CAP_PROP_FPS)
n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
print('fps', fps, 'frames', n, flush=True)

face_opts = vision.FaceLandmarkerOptions(
    base_options=mp_python.BaseOptions(model_asset_path=TASK_DIR + '/face_landmarker.task'),
    running_mode=vision.RunningMode.VIDEO,
    num_faces=1,
    output_face_blendshapes=True,
    output_facial_transformation_matrixes=True,
    min_face_detection_confidence=0.4,
    min_face_presence_confidence=0.4,
    min_tracking_confidence=0.4)
hand_opts = vision.HandLandmarkerOptions(
    base_options=mp_python.BaseOptions(model_asset_path=TASK_DIR + '/hand_landmarker.task'),
    running_mode=vision.RunningMode.VIDEO,
    num_hands=2,
    min_hand_detection_confidence=0.4,
    min_hand_presence_confidence=0.4,
    min_tracking_confidence=0.4)

frames_out = []
with vision.FaceLandmarker.create_from_options(face_opts) as fl, \
     vision.HandLandmarker.create_from_options(hand_opts) as hl:
    i = 0
    while True:
        ok, bgr = cap.read()
        if not ok:
            break
        rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
        img = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
        ts = int(i * 1000.0 / fps)
        fr = fl.detect_for_video(img, ts)
        hr = hl.detect_for_video(img, ts)
        rec = {'i': i}
        if fr.face_blendshapes:
            rec['bs'] = {c.category_name: round(float(c.score), 4) for c in fr.face_blendshapes[0]}
        if fr.facial_transformation_matrixes:
            rec['mat'] = [round(float(x), 5) for x in np.asarray(fr.facial_transformation_matrixes[0]).flatten()]
        if fr.face_landmarks:
            lm = fr.face_landmarks[0]
            rec['flm'] = [[round(float(p.x), 4), round(float(p.y), 4), round(float(p.z), 4)] for p in lm]
        hands = []
        if hr.hand_landmarks:
            for h_i, hlm in enumerate(hr.hand_landmarks):
                handed = hr.handedness[h_i][0].category_name if hr.handedness else '?'
                pts = [[round(float(p.x), 4), round(float(p.y), 4), round(float(p.z), 4)] for p in hlm]
                wpts = None
                if hr.hand_world_landmarks:
                    wpts = [[round(float(p.x), 4), round(float(p.y), 4), round(float(p.z), 4)] for p in hr.hand_world_landmarks[h_i]]
                hands.append({'handedness': handed, 'lm': pts, 'wlm': wpts})
        rec['hands'] = hands
        frames_out.append(rec)
        if i % 30 == 0:
            print('frame', i, 'bs' if 'bs' in rec else 'NOFACE', 'hands', len(hands), flush=True)
        i += 1

cap.release()
json.dump({'fps': fps, 'count': len(frames_out), 'frames': frames_out}, open(OUT, 'w'))
nface = sum(1 for f in frames_out if 'bs' in f)
nhand = sum(1 for f in frames_out if f['hands'])
nboth = sum(1 for f in frames_out if len(f['hands']) >= 2)
print('DONE frames', len(frames_out), 'face', nface, 'any-hand', nhand, 'two-hands', nboth)
