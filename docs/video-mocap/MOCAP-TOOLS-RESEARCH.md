# Mocap tools research — MediaPipe vs OpenPose vs MMPose

Research-only note, 2026-11-06. No pipeline code here. Ground truth: installed
mediapipe 1.2.0 in `~/workspace/video-mocap/venv`, upstream mediapipe 0.10.14 wheel
(last version shipping legacy Solutions), Google AI Edge docs, OpenPose docs/GitHub,
OpenMMLab MMPose docs + RTMPose model zoo.

## Verdict

**Best fit: MediaPipe (Tasks API, already installed).** Single-person vertical
phone video, CPU-only VM, face+body+hands+segmentation in one free stack, VIDEO-mode
temporal tracking built in, `pip install mediapipe` — no build. Runner-up:
MMPose/RTMPose (more accurate, 133-pt whole-body, Apache 2.0, fast on CPU) — worth
an accuracy A/B later, not a replacement today: heavier install, needs a separate
person detector + tracker, no face blendshapes, no segmentation. OpenPose is a
poor fit: non-commercial licence only, Caffe/CMake build, last release Nov 2020,
CPU ~0.2 fps by its own docs.

## 1. MediaPipe

- Licence/cost: **Apache 2.0, free** (confirmed: `License: Apache 2.0` in the
  installed 1.2.0 METADATA; Apache header on every source file). Models
  (pose_landmarker.task etc.) are free downloads from Google storage.
- Installed here: **mediapipe 1.2.0, Tasks API only — `mp.solutions` does NOT
  exist in this install.** The current pipeline (`track.py`, `mocap_pipeline.py`)
  already uses it: `PoseLandmarker` / `FaceLandmarker` / `HandLandmarker` /
  `ImageSegmenter`, all `RunningMode.VIDEO`, `detect_for_video(mp_img, ts_ms)`,
  `num_poses=1`, `num_faces=1`, `num_hands=2`.
- VIDEO mode (Tasks API): detector runs on the first frame and again only when
  tracking is lost; otherwise the ROI is carried forward from the previous
  frame's landmarks and the lightweight tracker predicts the new landmarks.
  Requires monotonically increasing timestamps (ms). Tracks the most prominent
  person; **no person ID is returned** — `num_poses > 1` gives unordered poses
  per frame, so multi-person clips still need our own identity matching.
- Options (verified from the installed signatures, all defaults 0.5):
  `PoseLandmarkerOptions(running_mode, num_poses=1, min_pose_detection_confidence,
  min_pose_presence_confidence, min_tracking_confidence, output_segmentation_masks)`;
  Face: `num_faces`, `min_face_detection/presence_confidence`, `min_tracking_confidence`,
  `output_face_blendshapes` (52 categories), `output_facial_transformation_matrixes`;
  Hands: `num_hands`, detection/presence/tracking confidences, handedness label per hand.
- Outputs: Pose 33 landmarks (x,y normalised 0–1, z depth vs hip midpoint) +
  world landmarks + optional segmentation mask. Face 478 landmarks (468 + 10 iris)
  + 52 blendshapes. Hands 21 landmarks per hand.
- Legacy Solutions API (mediapipe ≤ 0.10.x, NOT in the 1.2.0 install): `mp_pose.Pose(
  static_image_mode=False, model_complexity=0/1/2, smooth_landmarks=True,
  enable_segmentation=False, smooth_segmentation=True, min_detection_confidence=0.5,
  min_tracking_confidence=0.5)`. `smooth_landmarks=True` filters landmarks across
  frames to reduce jitter (ignored when `static_image_mode=True`). Same detector→
  tracker→ROI-carry-forward design as the Tasks API.
- Drawing (legacy): `mp.solutions.drawing_utils.draw_landmarks(image, landmarks,
  connections, landmark_drawing_spec=...)` + `drawing_styles` defaults.
  Tasks API 1.2.0 ships `mediapipe.tasks.python.vision.drawing_utils.draw_landmarks`
  but it takes a **caller-supplied** connections list — there is NO built-in
  `POSE_CONNECTIONS` constant in 1.2.0, so our code must supply the 35-pair list below.

### What MediaPipe does NATIVELY

- Per-frame detection + temporal tracking in VIDEO mode (ROI carried forward,
  re-detect on tracking loss); per-landmark presence/visibility scores;
  confidence thresholds for detection / presence / tracking.
- Legacy only: `smooth_landmarks` temporal filtering (default on).
- Face blendshapes (52), segmentation mask, 3D world landmarks, handedness.

### What it does NOT do (stays as our own measured gate — do not pretend otherwise)

- **No teleport/jump rejection, no bone-length check, no flicker measure, no gap
  filling.** A frame with no detection just returns empty results; a jumped
  landmark is returned as-is if its confidence passes. None of these exist as
  options in either API (verified: full option signatures inspected).
- **No smoothing knob in the Tasks API** (installed version) — smoothing is our
  job (e.g. OneEuro / moving average) if we want it.
- **No identity persistence** (no person/hand/face IDs across frames).
- **No canonical connection list in the Tasks API** — the drawing connections are
  ours to supply; a wrong custom list is how a chest line / face zigzag happens.

### Canonical POSE_CONNECTIONS — 35 pairs (upstream mediapipe 0.10.14, `pose_connections.py`, verified by execution)

Landmarks 0–32: 0 nose, 1 L eye inner, 2 L eye, 3 L eye outer, 4 R eye inner,
5 R eye, 6 R eye outer, 7 L ear, 8 R ear, 9 mouth L, 10 mouth R, 11 L shoulder,
12 R shoulder, 13 L elbow, 14 R elbow, 15 L wrist, 16 R wrist, 17 L pinky,
18 R pinky, 19 L index, 20 R index, 21 L thumb, 22 R thumb, 23 L hip, 24 R hip,
25 L knee, 26 R knee, 27 L ankle, 28 R ankle, 29 L heel, 30 R heel,
31 L foot index, 32 R foot index.

```
(0,1), (1,2), (2,3), (3,7), (0,4), (4,5), (5,6), (6,8), (9,10),
(11,12), (11,13), (13,15), (15,17), (15,19), (15,21), (17,19),
(12,14), (14,16), (16,18), (16,20), (16,22), (18,20),
(11,23), (12,24), (23,24), (23,25), (24,26), (25,27), (26,28),
(27,29), (28,30), (29,31), (30,32), (27,31), (28,32)
```

Every pair joins anatomically adjacent joints. There is NO shoulder→opposite-hand
pair, NO cross-body pair, and NO face→body pair. The face part is only the two
eye→ear chains plus the single mouth line (9,10) — it cannot draw a zigzag across
the face. **Conclusion: the 498 chest line and face zigzag cannot come from
MediaPipe's canonical connections; they came from custom overlay code drawing its
own connections. Fix = use exactly this list, nothing added.**

WARNING — circulating 31-pair copies (blogs/notebooks) silently drop 4 pairs:
(17,19), (18,20) pinky–index and (29,31), (30,32) heel–foot-index. Use the 35 above.

### HAND_CONNECTIONS — 21 pairs (upstream `hands_connections.py`, verified)

Palm: (0,1), (0,5), (5,9), (9,13), (13,17), (0,17). Thumb: (1,2), (2,3), (3,4).
Index: (5,6), (6,7), (7,8). Middle: (9,10), (10,11), (11,12).
Ring: (13,14), (14,15), (15,16). Pinky: (17,18), (18,19), (19,20).
Hand landmarks 0–20: 0 wrist, 1–4 thumb CMC→tip, 5–8 index, 9–12 middle,
13–16 ring, 17–20 pinky. All adjacent.

### Face mesh connections (upstream `face_mesh_connections.py`, verified by execution)

- `FACEMESH_TESSELATION`: 2556 pairs — dense triangulation, NOT a contour; drawing
  it gives a mesh, never use it as a skeleton outline.
- `FACEMESH_CONTOURS`: 124 pairs = lips 40 + L eye 16 + R eye 16 + L brow 8 +
  R brow 8 + face oval 36. This is the face outline set.
- `FACEMESH_IRISES`: 8 pairs (2 iris rings, 4 pairs each). Face Mesh legacy =
  468 landmarks; Tasks FaceLandmarker = 478 (468 + 10 iris).

## 2. OpenPose (CMU Perceptual Computing Lab)

- Licence/cost: **custom non-commercial research licence — free for academic /
  non-profit non-commercial research only; commercial use needs a separate paid
  licence from CMU.** That alone rules it out for anything beyond private research.
- Models: BODY_25 (25 kpt, default, incl. 6 foot points), COCO (18 kpt), MPI (15 kpt).
  Whole-body with face+hands = up to 135 kpt/person (25 body + 21×2 hands + 70 face).
  Bottom-up (all people at once) via Part Affinity Fields; per-keypoint confidence.
- BODY_25 keypoints: 0 nose, 1 neck, 2 R shoulder, 3 R elbow, 4 R wrist, 5 L shoulder,
  6 L elbow, 7 L wrist, 8 mid-hip, 9 R hip, 10 R knee, 11 R ankle, 12 L hip, 13 L knee,
  14 L ankle, 15 R eye, 16 L eye, 17 R ear, 18 L ear, 19 L big toe, 20 L small toe,
  21 L heel, 22 R big toe, 23 R small toe, 24 R heel.
- BODY_25 pairs — 24, all adjacent (from `poseParameters.cpp`, count cross-checked
  against DPoser-X's 24-edge OpenPose skeleton):
  `(1,8), (1,2), (1,5), (2,3), (3,4), (5,6), (6,7), (8,9), (9,10), (10,11),
  (8,12), (12,13), (13,14), (1,0), (0,15), (15,17), (0,16), (16,18),
  (14,19), (19,20), (14,21), (11,22), (22,23), (11,24)`
  Note: a widely-copied redraw map adds (2,17) and (5,18) shoulder→ear links that
  are NOT in OpenPose's own pair list.
- COCO pairs — 17: `(1,8), (1,2), (1,5), (2,3), (3,4), (5,6), (6,7), (8,9),
  (9,10), (8,11), (11,12), (12,13), (1,0), (0,14), (14,16), (0,15), (15,17)`
  (COCO indices: 8 R hip, 9 R knee, 10 R ankle, 11 L hip, 12 L knee, 13 L ankle,
  14 R eye, 15 L eye, 16 R ear, 17 L ear).
- CPU fit: **poor.** Runs CPU-only (`GPU_MODE=CPU_ONLY`, ~8 GB RAM, 8+ cores
  recommended) but its own docs put the default CPU build at **~0.2 images/s**
  (~50× slower than GPU), ~0.4/s with the MKL build. At 30 fps that is ~150 s of
  compute per 1 s of video. For a 500-video library this is weeks, not hours.
  No GPU on this VM, so no way around it.
- Install/build: **heavy.** C++ CMake build from source on Linux, Caffe v1.0 as a
  git submodule, plus OpenCV/CUDA-or-CPU deps; no pip package. Last tagged release
  v1.7.0, Nov 2020 — unmaintained for current toolchains.
- Tracking: none built in — per-frame detection; identity across frames needs an
  external tracker. Smoothing/jump/bone checks: none — same as MediaPipe, our gate.
- Verdict: **not a realistic fit here.** Licence, build weight, dead upstream, and
  0.2 fps CPU all point the same way. Its only real edge (multi-person bottom-up)
  does not matter for single-person clips.

## 3. MMPose / RTMPose (OpenMMLab)

- Licence/cost: **Apache 2.0, free** (code and released checkpoints; training
  datasets keep their own terms). No commercial restriction.
- What it is: a toolbox, not one model. Flagship for this job is **RTMPose**
  (CSPNeXt backbone + SimCC head), plus RTMO (one-stage multi-person) and RTMW
  (whole-body). Also ships ViTPose, HRNet, etc. for accuracy-first GPU work.
- Models/skeletons: RTMPose native **COCO 17**; also Halpe 26, **COCO-WholeBody 133**
  (17 body + 6 foot + 68 face + 42 hands), face 106, hand 21. COCO-17 pairs (16):
  `(0,1), (0,2), (1,3), (2,4), (5,6), (5,7), (6,8), (7,9), (8,10), (5,11),
  (6,12), (11,12), (11,13), (12,14), (13,15), (14,16)` (COCO order: 0 nose,
  1 L eye, 2 R eye, 3 L ear, 4 R ear, 5 L shoulder, 6 R shoulder, 7 L elbow,
  8 R elbow, 9 L wrist, 10 R wrist, 11 L hip, 12 R hip, 13 L knee, 14 R knee,
  15 L ankle, 16 R ankle). All adjacent.
- CPU fit: **good — the best CPU pose model of the three.** Official model zoo
  (ONNX Runtime, i7-11700 CPU, per person crop): RTMPose-t 68.5 AP / 3.2 ms,
  RTMPose-s 72.2 AP, RTMPose-m **75.8 AP / 11.1 ms** (~90 fps), RTMPose-l 76.5 AP.
  Real-time on CPU is realistic — but note those numbers are per person crop,
  before detector + decode + Python overhead.
- Install/build: **heavy via MMPose itself** — `pip install -U openmim; mim install
  mmengine mmcv mmdet mmpose` pulls PyTorch + mmcv (+CUDA or CPU wheel), several GB
  and a real build risk on a plain VM. **Light path exists:** `pip install rtmlib
  onnxruntime` (~50 MB, pure Python + ONNX, no torch/mmcv at runtime) gives RTMPose /
  RTMW inference directly; model files auto-download (~48 MB for RTMPose-m).
- Tracking: **none built in.** RTMPose is top-down per-frame: a person detector
  (RTMDet/YOLOX) finds the box each frame, the pose net runs on the crop. Identity
  across frames, smoothing, jump/bone checks all need a separate tracker
  (e.g. ByteTrack) + our own gate — same honest split as MediaPipe.
- What it lacks vs MediaPipe for this library: no face blendshapes, no
  segmentation mask, no 3D world landmarks, no single pip-install stack that also
  does face+hands; whole-body 133-pt needs the heavier RTMW model.
- Verdict: **realistic, and the right A/B candidate** — if a clip's MediaPipe
  track is weak, re-running that clip through RTMPose-m/RTMW (via rtmlib) is the
  cheapest accuracy check. Not the default: it would replace a working, installed,
  all-in-one stack with a detector+pose+tracker assembly that still needs the same
  gates we already built.

## Bottom line for the rebuild

Rebuild on the MediaPipe Tasks API already installed (VIDEO mode, the 35-pair
pose list above, 21-pair hand list, FACEMESH_CONTOURS 124 for the face outline,
never TESSELATION as an outline, never custom cross-body connections). Keep the
measured gates — jump/teleport, flicker (on/off toggling), bone-length stability,
out-of-frame, person-mask — because **none of the three tools does any of them
natively**. Keep RTMPose (rtmlib) as the second opinion for weak clips; drop
OpenPose.
