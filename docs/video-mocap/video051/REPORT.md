# Video 51 — full deeper mocap + study (RECOVERED via FDown browser download)

## Source
- Share link (verbatim, from Jay): https://www.facebook.com/share/r/1CanyCCRwn/
- Canonical reel: https://www.facebook.com/reel/1700013287305335
- Owner/caption: not returned by the failed yt-dlp run and not invented; see content note below.
- Route history: yt-dlp FAILED first ("Cannot parse data" on the CLI forms; see RECOVERED.md for the original record). Recovered 2026-11-04 via the FDown browser route (FDown.vn public link box, no login, no private-video tool, no FDown code copied). No re-download by this job — the file below was already on disk and verified.
- Square 720x720 frame. Tracker ran on the original H.264 file (no working copy needed).

## File (verified)
- v51.mp4 — 9568406 B, H.264, 720×720, 30.0 fps, 101.934195 s, 3053 frames tracked (ffprobe duration vs tracked frames may differ by a few frames at the tail).
- SHA-256: `baa61b2f7872a08cfdee3d6737bbb7b112e42b484fcb37795ca7655f563b6455`
- Tracker: track51.py (MediaPipe Tasks API; video-mocap venv; `LD_LIBRARY_PATH=video-mocap/lib` for libEGL). Tracking ran on v51.mp4 itself.
- Frame checks: `frames/check_1.jpg` … `frames/check_5.jpg` plus `frames/contact_sheet.jpg`.

## Content (frame-checked)
A compilation of several short back-view dance clips of different women in swimwear/lingerie-style outfits, indoors (bedroom, hallway, kitchen, plain wall). Outfits change between clips (yellow fishnet-style, black thong-style, black bikini, leopard bodysuit). No single continuous person across the whole clip.

## Tracks (every frame at source fps; counts are detected frames out of 3053)
- Pose, 33 landmarks: v51_pose.csv — **2614/3053**
- Face mesh, 478 landmarks: v51_face_mesh.csv — **10/3053**
- Face blendshapes, 52 categories: v51_face_blendshapes.csv — **10/3053**
- Eyes/lips derived table: v51_eyes_lips.csv — **10/3053**
- Hands, 2×21: v51_hands.csv — **480/3053** frames with at least one hand
- Silhouette + body parameters: v51_body_params.csv — **3053/3053** rows; segmentation present on 2564 rows

## Body parameters (honesty rules)
- Filter: Upright filter: 1777/2614 pose-detected frames have shoulders above hips in image coords; medians below are over all pose-detected frames, not upright-only, so they include back-view/turning frames — projection, NOT anatomical widths.
- Pose medians (normalised, NOT cm): {"shoulder_width_pose_norm_median": 0.2413, "hip_width_pose_norm_median": 0.1277, "hip_cx_median": 0.4857, "hip_cy_median": 0.6796, "hip_cx_range": [-2.21, 2.8738], "hip_cy_range": [-1.3136, 2.707]}
- Silhouette row widths at landmark rows, pixels only (NOT anatomical widths — body diagonal/projection spans): {shoulder_px: 497.0, hip_px: 457.0, waist_px: 400.0, chest_px: 386.0, thigh_px: 416.0, calf_px: 374.0}. Circumference-style figures are pi × row width, pixels only, ESTIMATES FROM 2D SILHOUETTE, NOT tape, NOT cm.
- Jiggle PROXIES only (15-frame rolling-median detrend SD, normalised): {"hip_width_sd": 0.0669, "shoulder_width_sd": 0.1062, "hip_cy_sd": 0.117} — motion-dominated by dance/turns; do NOT use as tissue jiggle. Tissue displacement NOT MEASURED.
- Buttocks: Visible in back view in the clips, clothed; any central line is clothing, NOT a measured anatomical separation; no 3D depth claimed. Figures mix several people and must not be averaged into one body.
- Thigh gap: NO numeric figure is reported — 2D mask-row intervals are projection, not a tape measurement, and the view (back/turning/close) does not give a clean frontal gap. Knee visibility: left knee >=0.5 on 568/2614 pose-detected frames, right knee 197/2614.

## Blender / gameplay lessons (only what is visible)
- COMPILATION WARNING: the single-pose tracker follows whoever is largest/central in each clip, so the pose track is NOT one continuous person's motion — do NOT use it as a single dance clip.
- Variety of back-view hip dance movement across clips — useful only as separate short references, cut by clip, NOT as a continuous motion.
- No poke/press/contact appears — teaches no dent or press timing; do not use for belly-poke parameters.

No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims.
