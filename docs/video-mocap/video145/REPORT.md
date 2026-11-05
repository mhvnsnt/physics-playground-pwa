# Video 145 — full deeper mocap + study

## Source
- Share link (verbatim, from Jay): https://www.facebook.com/share/r/1efxkCsx4e/
- Canonical reel: https://www.facebook.com/reel/1742646736838695
- Owner: jaylapage (title field "40 reactions | jaylapage on Reels", no separate caption returned — none invented).
- No re-download by this job — the files below were already on disk and verified.

## File (verified)
- [v145.mp4](sandbox://workspace/video-mocap/video145/v145.mp4) — 2,892,810 B, VP9, 1080×1920, 30 fps, 6.455 s.
- SHA-256: `4b9a7f3a9f452c1b0f441c3a0b845234015e60d9297312b2cb2cddf20d26dc21`
- Working copy tracked: [v145-h264.mp4](sandbox://workspace/video-mocap/video145/v145-h264.mp4) — 4,421,796 B, H.264, 1080×1920, 30 fps, 193 frames (ffprobe).
- Tracker: [track145.py](sandbox://workspace/video-mocap/video145/track145.py) (copied from track142.py, v142→v145, input switched to v145-h264.mp4; MediaPipe Tasks API; video-mocap venv; `LD_LIBRARY_PATH=video-mocap/lib` for libEGL). Model files copied into this folder from video142 (face_landmarker.task, hand_landmarker.task, selfie_segmenter.tflite); pose_landmarker.task pointed at ~/workspace/video-mocap/pose_landmarker.task as before.
- Frame checks: `frames/check_1.jpg` (frame 0) … `frames/check_5.jpg` (frame 192).

## Content (frame-checked)
Two women, clothed throughout, in a hotel bedroom beside a bed. One woman (long pink hair, grey top, beige leggings) starts seated on the edge of the bed, then stands, turns, and poses with her back to the camera. The other woman (short blonde hair, dark blue top and leggings, white socks) stands in the foreground, talking and gesturing, hand on her own hip/waist at times, and turns to the camera near the end. Both are upright (standing or sitting upright) for the whole clip — nobody is lying down or kneeling.

**Group-video limit, stated plainly:** the pose/face trackers are single-subject (num_poses=1, num_faces=1), so only ONE person is tracked — the lead subject. The second person is NOT tracked separately. The tracked lead subject is the foreground woman on the left: her hip centre stays at x ≈ 0.11–0.29 (left side of frame) for all 193 frames, with no jump to the other woman's position, so the pose track does not switch people mid-clip.

## Tracks (every frame at 30 fps; counts are detected frames out of 193)
- Pose, 33 landmarks: [v145_pose.csv](sandbox://workspace/video-mocap/video145/v145_pose.csv) — **193/193**
- Face mesh, 478 landmarks: [v145_face_mesh.csv](sandbox://workspace/video-mocap/video145/v145_face_mesh.csv) — **3/193** (frames 185, 191, 192 only)
- Face blendshapes, 52 categories: [v145_face_blendshapes.csv](sandbox://workspace/video-mocap/video145/v145_face_blendshapes.csv) — **3/193**
- Eyes/lips derived table: [v145_eyes_lips.csv](sandbox://workspace/video-mocap/video145/v145_eyes_lips.csv) — **3/193**
- Hands, 2×21: [v145_hands.csv](sandbox://workspace/video-mocap/video145/v145_hands.csv) — **186/193** frames with at least one hand (101 with two hands, 85 with one hand, 7 with none)
- Silhouette + body parameters: [v145_body_params.csv](sandbox://workspace/video-mocap/video145/v145_body_params.csv) — **193/193** rows, segmentation detected 193/193 — but see the mask warning below; mask widths are NOT single-person widths in this group video.

## Why the face track is nearly empty
The lead subject spends almost the whole clip in side profile or with her back/side to the camera, so the face tracker cannot lock on. It only finds her face in the last few frames, when she turns toward the camera (frames 185, 191, 192). Those 3 frames show a smile building on frame 192 (mouthSmileLeft 0.49, mouthSmileRight 0.83, jawOpen 0.24), but 3 frames are far too few to build any expression sequence from — the face layer for this clip must come from another source.

## Body parameters (honesty rules)
- Filter: **upright filter, 193/193 pass.** Definition used here: pose detected, both shoulder and both hip landmarks visible at ≥0.5, and the shoulder centre above the hip centre (sh_cy < hip_cy). All 193 frames pass. Note on the tracker's `torso_lean_deg` column: its formula gives about ±180° for a normally upright person, so lean was deliberately NOT used as a filter — a "lean under 60°" filter would wrongly score 0/193 on a fully upright clip.
- No horizontal-adapted filter was needed: nobody is lying, kneeling, or horizontal in this clip, unlike videos 132/135/142.
- Pose medians (normalised units, NOT cm, lead subject only): shoulder width 0.1288 (range 0.0214–0.2649), hip width 0.0611 (range 0.0000–0.1462), hip centre (0.1875, 0.6765), shoulder centre (0.1579, 0.4187).
- **Projection caveat:** the wide ranges are the subject turning side-on to the camera — when she is side-on, her shoulder/hip width as seen by the camera collapses toward zero. These are 2D screen widths, not body measurements, and the medians mix front, side, and back views.
- **Mask warning — read before using the silhouette columns:** the selfie-segmentation mask covers BOTH women as one blob, so the mask row widths (shoulder 899 px, hip 953 px, waist 984 px, chest 856 px, thigh 931 px medians, out of a 1080 px-wide frame) are two-person spans, NOT one person's widths. The pose-landmark widths above (about 139 px shoulder median) are the lead subject only and are the only widths to use. The `thigh_gap_px` column is likewise NOT an anatomical thigh gap in this group video and no thigh-gap figure is reported.
- Jiggle PROXIES only (15-frame rolling-median detrend SD, normalised): hip width 0.0126, shoulder width 0.0214, hip centre-y 0.0041 — motion-dominated by turning and gesturing; do NOT use as tissue jiggle. Tissue displacement NOT MEASURED.
- Buttocks: clothed, seen in side and back views at the end of the clip; lobe separation / crack line NOT MEASURED from 2D video. No 3D depth claimed.
- Knee visibility: left knee ≥0.5 on 143/193 frames, right knee 193/193.

## Blender / gameplay lessons (only what is visible)
- A sit-to-stand plus turn-to-back-pose transition, and upright talking/gesturing (hands on hips, arm gestures, head turns) — a reference for standing conversation poses and a seated-to-standing transition, NOT a walk and NOT a poke reference.
- No poke, press, or dent appears — this clip teaches no dent or press timing; do not use it for belly-poke parameters. A hand near another person's arm mid-clip is gesturing, not a press.
- Face layer must come from another source (only 3 face frames, all at the very end).
- Second person's motion is NOT in these tracks — a two-person scene needs a multi-person tracker before it can be used as a two-character reference.

No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims.
