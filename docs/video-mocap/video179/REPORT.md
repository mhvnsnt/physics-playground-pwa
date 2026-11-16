# Video 179 — Miss Anjela page, grid tile 6 (419 views) — TRACKED, GROUP

## Identity
- Page: Miss Anjela (Facebook profile 61574768731891, Entertainment website)
- Reel: https://www.facebook.com/reel/942600658730855/
- Grid views: 419
- Download: yt-dlp first try, no login/cookie/browser. Owner/caption: none returned, none invented.

## File facts (verified)
- File: `v179.mp4` — 644,977 B, VP9, 540×960, 30 fps, 11.200 s, 336 frames
- SHA-256: `1ab3a3583041cebe96b05871e2324d3743b6d9df2ee5eba0a83108d51356a428`
- VP9 reads all 336 frames in OpenCV on this VM, so tracking ran on v179.mp4 directly; no H.264 working copy needed.
- Tracker: MediaPipe Tasks API (pose 33, face 478 + 52 blendshapes, hands 2×21, selfie segmenter), every frame at 30 fps, via `track179.py`.

## Content (frame checks 0/84/168/252/335)
- **GROUP video — two women in a living room** (light wood floor, beige couch, glass door, ring light visible through the door, studio gear at frame edges).
- Woman A (seated, left): brown robe, seated on the couch with arms spread along the back, legs crossed, mostly still.
- Woman B (standing, right): long pink robe, standing near the door, small steps/weight shifts, turns, holds a dark garment mid-clip, moves toward centre by the end.
- No cut to a different scene in the checks — one continuous room, two subjects throughout. No walk routine, no dance routine, no stretch.
- **Lead-subject-only tracking:** the pose track follows Woman B (standing, right) — hip centre x median 0.86. Woman A (seated) is NOT tracked. Any group clip from this video must be labelled GROUP and must not present the pose track as covering both women.
- **Segments:** none by cut (single continuous take). No male footage, no non-person cutaway in the checks. Do not split by cut; a future group-motion split would be by action (seated pose vs standing movement), not by cut.

## Tracks (336 rows each, every frame at 30 fps)
- Pose, 33 landmarks: **336/336** (Woman B only)
- Face mesh, 478 landmarks: **0/336** — faces are small/distant in frame and turned away; nothing filled in
- Face blendshapes, 52 categories: **0/336** — verified: no tongue column in this tracker's output in any case
- Eyes/lips derived table: **0/336** (same reason)
- Hands, 2×21: **91/336** frames with a hand (edge-of-frame / garment-holding moments)
- Silhouette + body parameters: **336 rows**, mask on 336/336

## Body parameters — honesty rules (normalised/pixel units only, NOT cm, no 3D depth)
- Pose widths, Woman B only (standing subject, distant camera): shoulder median 0.0873, hip median 0.0503 (normalised). These are distant-camera projections of one subject, NOT anatomical widths.
- Mask row medians, pixels on a 540 px frame: shoulder 70, chest 96, waist 286.5, hip 310 — **these mask rows span or merge BOTH women and furniture edges and are NOT single-body measurements; do not quote them as either woman's widths.** CSV circumference columns are π × row width, pixels only.
- Thigh/calf widths: NOT MEASURABLE as clean single-subject rows in this group framing (legs in long robes, distant). Thigh gap: NOT MEASURABLE.
- Hip-centre (Woman B): x 0.772–0.897, y 0.487–0.520 — small steps/weight shift in place, not a walk path.
- Buttocks: NOT VISIBLE as a measurable rear view (robes, distance). Tissue jiggle: NOT MEASURED (variation is steps/camera, motion-dominated).

## Blender/gameplay lesson (only what is visible)
- A group living-room reference: one seated idle pose (arms spread on couch back) + one standing small-step/turn/garment-hold movement. Useful as a two-person room scene reference and as a standing weight-shift layer for Woman B only.
- NOT a walk, dance, stretch, face, or hand reference. NOT a poke/contact reference — **no poke, press, or dent appears; it teaches no dent/press timing and must not be used for belly-poke parameters.**
- Any clip from it must be labelled GROUP + LEAD-SUBJECT-ONLY (standing woman tracked; seated woman untracked).

## Deliverables in this folder
- `v179.mp4`, `track179.py`, `v179_pose.csv`, `v179_face_mesh.csv`, `v179_face_blendshapes.csv`, `v179_eyes_lips.csv`, `v179_hands.csv`, `v179_body_params.csv`, frame checks in `frames/` (check_1–5 = frames 0/84/168/252/335), `video179_motion_notes.json`.

## Limits carried forward
- No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims. Nothing pushed.
