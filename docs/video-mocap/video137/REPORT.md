# Video 137 — full deeper mocap + study

## Source (Physique Lab Video Downloader route, pinned)

- Share link (verbatim, from Jay 2026-11-04): https://www.facebook.com/share/r/1CYeoNyqAe/
- Canonical reel: https://www.facebook.com/reel/988760227643747
- Owner/caption from yt-dlp metadata: **jaylapage** — title field is "27 reactions | jaylapage on Reels" (no separate caption text was returned; none invented).
- Route: share link → canonical reel URL → `python3 -m yt_dlp` + ffmpeg (Physique Lab Video Downloader, tools/video-downloader/download.py pattern). Downloaded first try from the reel URL; no login, no cookie, no browser, no external downloader site, no FDown code used.
- Duplicate check: share code not in the master index (136 videos) or the tracked/failed lists — new, saved as **video 137**.

## File (verified)

- [v137.mp4](sandbox://workspace/video-mocap/video137/v137.mp4) — 1,359,349 B, VP9, 720×1280, 30 fps, 6.084 s, 182 frames (ffprobe).
- SHA-256: `e7e7ad385ed7827afdefad90b175d65539bdcf7b47e981eaa125dd01cf20800c`
- H.264 working copy: [v137-h264.mp4](sandbox://workspace/video-mocap/video137/v137-h264.mp4) — 1,484,897 B, SHA-256 `40fe992f16682ff78b670f2e8a1e7394ca8b209ba8390722ff2849a91f9f0a`.
- Tracker: [track137.py](sandbox://workspace/video-mocap/video137/track137.py) (adapted from track132.py; MediaPipe Tasks API; video-mocap venv; `LD_LIBRARY_PATH=video-mocap/lib` for libEGL).
- Frame checks: `frames/check_1.jpg` … `frames/check_5.jpg` (frames 0/45/90/135/180).

## Visual content (frame-checked)

Two women facing each other in a hotel hallway, dancing with hip motion, in side profile to the camera: one in a blue romper with white sneakers (left), one in a red romper with black sneakers and a large upper-arm tattoo (right). Standing throughout, hips swaying, hands raised near the chest in loose fists. Clothed throughout. **This is a group video** — MediaPipe Pose/face here run with num_poses=1 / num_faces=1, so pose tracks the **lead subject only** (as with group video 4). There is no second-subject track, and none is claimed.

## Tracks (every frame at 30 fps, 182 rows each incl. header)

- Body pose, MediaPipe PoseLandmarker 33 landmarks: [v137_pose.csv](sandbox://workspace/video-mocap/video137/v137_pose.csv) — **182/182 frames**
- Face mesh, 478 landmarks incl. iris: [v137_face_mesh.csv](sandbox://workspace/video-mocap/video137/v137_face_mesh.csv) — **0/182 frames**
- Face blendshapes, 52 categories: [v137_face_blendshapes.csv](sandbox://workspace/video-mocap/video137/v137_face_blendshapes.csv) — **0/182 frames**
- Eyes/lips derived table: [v137_eyes_lips.csv](sandbox://workspace/video-mocap/video137/v137_eyes_lips.csv) — **0/182 frames**
- Hands, MediaPipe HandLandmarker 2×21: [v137_hands.csv](sandbox://workspace/video-mocap/video137/v137_hands.csv) — **117/182 frames**
- Person silhouette, MediaPipe Selfie Segmenter (confidence >0.5): **182/182 frames**; body parameters: [v137_body_params.csv](sandbox://workspace/video-mocap/video137/v137_body_params.csv)

## Face / eyes / lips — nothing to report, honestly

FaceLandmarker detects 0 faces in 182 frames. The subjects are in side profile and turned toward each other, not toward the camera, and the single-face detector does not lock on. There are no blink, gaze, brow, jaw, or mouth values for this video, and none were filled in from any other video. Face CSVs are kept as `detected=0` rows for audit completeness.

## Reliability filter — adapted, stated plainly

Subjects are standing and upright, so the upright filter applies here (unlike horizontal video 132): visibility ≥0.5 for both shoulders and both hips, coordinates in 0–1, shoulder–hip centre distance ≥0.15 normalised, pose shoulder width ≥0.08 and hip width ≥0.05. **182/182 frames pass.** Weak landmarks: none major — knees ≥0.5 on 180–182/182 frames, ankles and wrists 182/182.

Torso lean (atan2 of shoulder–hip vector) is **NOT INTERPRETABLE** for this side-profile video: it returns ~−173° because the shoulder–hip line is near-vertical in a side view, not because the subject leans that far. Do not use it as a lean measurement here.

## Expanded body parameters (filter frames, n=182; lead subject only for pose)

- Shoulder width (pose, normalised): median 0.1508, range 0.1233–0.1780
- Hip width (pose, normalised): median 0.1094, range 0.0875–0.1221
- Hip centre: cx median 0.2670 (range 0.2146–0.2763), cy median 0.4050 (range 0.3875–0.4192) — small sway, i.e. the dance hip motion, not a large transition
- Silhouette row widths (frame 720 px wide): shoulder median 555 px, hip 595 px, waist 560.5 px, chest 562.5 px, thigh 599.5 px, calf 531.5 px — **WARNING: these are combined-projection spans, NOT single-body widths.** The segmenter masks the foreground as one blob and the two women overlap in x-projection, so a row width spans both subjects where they touch/overlap. Do NOT use these as one person's shoulder/hip/waist widths.
- Thigh gap / thigh L/R / calf from the mask: rows exist in the CSV (thigh_gap median 167 px, L/R 223 px) but are **NOT INTERPRETABLE as a single person's thigh gap** in this two-person side-view video — the intervals are the combined legs of both subjects. Do not report them as a thigh gap. Thigh gap for a single subject is **NOT MEASURABLE** from this video.
- Buttocks region: **visible in side profile, clothed** (both subjects' buttock profiles visible in side view). Buttock lobes / crack separation: **NOT VISIBLE as a separation line in side profile** — no gap line discernible at this angle. **No 3D crack depth claimed or inferred.**
- Circumference: **silhouette-width estimates only, pixels only, ESTIMATE FROM 2D SILHOUETTE** (π × row width, circular cross-section assumption), and subject to the combined-projection warning above: shoulder ≈1,744 px, hip ≈1,869 px, waist ≈1,761 px, chest ≈1,767 px medians. **NOT tape measurements, NOT centimetres** (no calibration object visible).
- Jiggle (**JIGGLE PROXIES only**, 15-frame rolling-median detrend, residual SD + dominant FFT 2–12 Hz; NOT measured tissue displacement, NOT a physics result): pose hip-width SD 0.0023 (dominant ~2.6 Hz), pose shoulder-width SD 0.0049 (~3.0 Hz), hip-centre y SD 0.0008 (~2.5 Hz). These are small, consistent with a controlled hip sway rather than a bounce. Buttocks/thigh jiggle as tissue displacement is **NOT MEASURED**.

## Blender / gameplay lessons (only what is visible)

- **Hip sway in side profile:** the dance is a small, controlled hip sway (hip centre moves only ~0.06 normalised in x across the whole clip) with the upper body fairly still and hands held up near the chest — a good reference for an idle/dance sway layer on a model, not a big weight-shift walk. No poke, press, or contact appears, so this video teaches **no dent or press timing**; do not use it for belly-poke parameters.
- **Two-person limitation:** a retarget from this clip would only carry the lead subject, and any clip built from it must be labelled LEAD-SUBJECT-ONLY / GROUP, never as a two-person interaction. A second-subject track would need a multi-pose pass, which was not run here.
- **Face layer gap:** since face detection is 0/182, any animation built from this video needs its face/blink/gaze layered from another source — it cannot be presented as a full face+body clip from this video alone.

## What is NOT claimed

No retarget to any character (tracking CSVs are not playable clips); no centimetre measurements, no true circumferences, no 3D buttock/thigh geometry, no tissue displacement in mm; no ARKit/Rokoko/face-suit capture — and no face values at all for this video. MediaPipe-derived 2D estimates only.
