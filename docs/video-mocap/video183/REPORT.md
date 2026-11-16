# Video 183 — Miss Anjela page, grid tile 10 (842 views) — TRACKED, GROUP

## Identity
- Page: Miss Anjela (Facebook profile 61574768731891, Entertainment website)
- Reel: https://www.facebook.com/reel/1512386474280182/
- Grid views: 842
- Download: yt-dlp first try, no login/cookie/browser. Owner/caption: none returned, none invented.

## File facts (verified)
- File: `v183.mp4` — 1,596,509 B, VP9, 540×960, 30 fps, 11.733 s, 352 frames
- SHA-256: `fbc3fb904d180fc32aae99f48f2759db79027dd92a69adb0901fe739dbf8db12`
- VP9 reads all 352 frames in OpenCV on this VM, so tracking ran on v183.mp4 directly; no H.264 working copy needed.
- Tracker: MediaPipe Tasks API (pose 33, face 478 + 52 blendshapes, hands 2×21, selfie segmenter), every frame at 30 fps, via `track183.py`.

## Content (frame checks 0/88/176/264/351)
- **GROUP video — three women in a hallway, cleaning a ceiling vent together.**
- Left: teal robe, right arm raised holding a white cloth to the vent. Centre: lavender robe, both arms raised mid-clip holding a teal cloth. Right (closest to camera): grey robe, long braids, right arm raised holding a blue cloth.
- Action: overhead reach + wipe motions at the vent, heads tilted up, small shifts in stance. One continuous take, no cut to a different scene.
- **Lead-subject-only tracking with a warning:** the pose track follows whoever is most prominent per frame, and the hip-centre x range (0.195–0.770) shows it does NOT stay on one woman — with three overlapping bodies, the single-pose tracker switches subjects. Do NOT present this pose track as one consistent person's motion; it is a group overhead-reach layer, not a single-subject clip.
- No male footage, no non-person cutaway. No cut segments by scene.

## Tracks (352 rows each, every frame at 30 fps)
- Pose, 33 landmarks: **348/352** (4 undetected frames; subject-switching caveat above)
- Face mesh, 478 landmarks: **0/352** — faces tilted up / partially out of frame; nothing filled in
- Face blendshapes, 52 categories: **0/352** — verified: no tongue column in this tracker's output in any case
- Eyes/lips derived table: **0/352** (same reason)
- Hands, 2×21: **352/352** frames with a hand (arms raised throughout)
- Silhouette + body parameters: **352 rows**, mask on 352/352

## Body parameters — honesty rules (normalised/pixel units only, NOT cm, no 3D depth)
- Pose widths (mixed subjects, do NOT quote as one person's): shoulder median 0.1212, hip median 0.0643 (normalised).
- Mask row medians, pixels on a 540 px frame: shoulder 402.5, chest 395, waist 387, hip 416 — **these are THREE-PERSON spans, not any one woman's widths; do not quote them as body measurements.** CSV circumference columns are π × row width, pixels only.
- Thigh/calf widths: NOT MEASURABLE (long robes, overlapping bodies). Thigh gap: NOT MEASURABLE.
- Hip-centre x 0.195–0.770, y 0.358–0.699 — subject switching + stance shifts, not a walk path.
- Buttocks: NOT VISIBLE as a measurable rear view. Tissue jiggle: NOT MEASURED (variation is reach/stance movement, motion-dominated).

## Blender/gameplay lesson (only what is visible)
- A group overhead-reach / cleaning reference: three people reaching up together, wiping a ceiling vent, heads up, arms overhead — useful as a group household-task motion and as an overhead arm-raise layer (with the subject-switching caveat).
- NOT a walk, dance, stretch, face, or single-subject reference. NOT a poke/contact reference — **no poke, press, or dent appears; it teaches no dent/press timing and must not be used for belly-poke parameters.**
- Any clip from it must be labelled GROUP + LEAD-SUBJECT-SWITCHING (pose track does not stay on one woman).

## Deliverables in this folder
- `v183.mp4`, `track183.py`, `v183_pose.csv`, `v183_face_mesh.csv`, `v183_face_blendshapes.csv`, `v183_eyes_lips.csv`, `v183_hands.csv`, `v183_body_params.csv`, frame checks in `frames/` (check_1–5 = frames 0/88/176/264/351), `video183_motion_notes.json`.

## Limits carried forward
- No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims. Nothing pushed.
