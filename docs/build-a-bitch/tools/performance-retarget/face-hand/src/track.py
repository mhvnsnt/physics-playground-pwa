#!/usr/bin/env python3
"""track.py — full performance tracking for the face-hand retarget tool.

Runs MediaPipe Face Landmarker + Hand Landmarker (VIDEO mode) over a source
performance clip and stores EVERYTHING the solve needs, per frame:
  - face: all 478 landmarks (normalised image coords + relative z)
  - face: 52 ARKit blendshapes
  - face: 4x4 facial transformation matrix
  - hands: per detected hand — handedness, 21 image landmarks, 21 WORLD
    landmarks (metric, hand-local frame; required for the palm-plane solve)

No phase templates, no envelopes, no per-frame hand edits are produced here —
this stage is measurement only.

Usage: python3 track.py <video> <out.json> [face_model.task] [hand_model.task]
"""
import json, os, sys
import cv2
import numpy as np
import mediapipe as mp
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision

HERE = os.path.dirname(os.path.abspath(__file__))
DEF_FACE = os.path.join(HERE, 'models', 'face_landmarker.task')
DEF_HAND = os.path.join(HERE, 'models', 'hand_landmarker.task')


def main():
    video = sys.argv[1]
    out_path = sys.argv[2]
    face_model = sys.argv[3] if len(sys.argv) > 3 else DEF_FACE
    hand_model = sys.argv[4] if len(sys.argv) > 4 else DEF_HAND

    cap = cv2.VideoCapture(video)
    fps = cap.get(cv2.CAP_PROP_FPS)
    n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    print(f'video {w}x{h} fps={fps} frames={n}', flush=True)

    face_opts = vision.FaceLandmarkerOptions(
        base_options=mp_python.BaseOptions(model_asset_path=face_model),
        running_mode=vision.RunningMode.VIDEO,
        num_faces=1,
        output_face_blendshapes=True,
        output_facial_transformation_matrixes=True,
        min_face_detection_confidence=0.4,
        min_face_presence_confidence=0.4,
        min_tracking_confidence=0.4)
    hand_opts = vision.HandLandmarkerOptions(
        base_options=mp_python.BaseOptions(model_asset_path=hand_model),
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
                rec['bs'] = {c.category_name: round(float(c.score), 4)
                             for c in fr.face_blendshapes[0]}
            if fr.facial_transformation_matrixes:
                rec['mat'] = [round(float(x), 5) for x in
                              np.asarray(fr.facial_transformation_matrixes[0]).flatten()]
            if fr.face_landmarks:
                rec['flm'] = [[round(float(p.x), 4), round(float(p.y), 4), round(float(p.z), 4)]
                              for p in fr.face_landmarks[0]]
            hands = []
            if hr.hand_landmarks:
                for h_i, hlm in enumerate(hr.hand_landmarks):
                    handed = hr.handedness[h_i][0].category_name if hr.handedness else '?'
                    score = float(hr.handedness[h_i][0].score) if hr.handedness else 0.0
                    wlm = hr.hand_world_landmarks[h_i] if hr.hand_world_landmarks else None
                    hands.append({
                        'handedness': handed,
                        'score': round(score, 3),
                        'lm': [[round(float(p.x), 4), round(float(p.y), 4), round(float(p.z), 4)]
                               for p in hlm],
                        'wlm': [[round(float(p.x), 5), round(float(p.y), 5), round(float(p.z), 5)]
                                for p in wlm] if wlm else None,
                    })
            rec['hands'] = hands
            frames_out.append(rec)
            i += 1
            if i % 100 == 0:
                print(f'  tracked {i}/{n}', flush=True)

    face_ok = sum(1 for f in frames_out if 'flm' in f)
    hand_ok = sum(1 for f in frames_out if f['hands'])
    print(f'done: {len(frames_out)} frames, face {face_ok}, any-hand {hand_ok}')
    json.dump({'fps': fps, 'count': len(frames_out), 'width': w, 'height': h,
               'frames': frames_out}, open(out_path, 'w'))
    print('wrote', out_path)


if __name__ == '__main__':
    main()
