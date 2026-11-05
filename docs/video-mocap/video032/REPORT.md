# Video 032 — full deeper mocap + study (RECOVERED via FDown browser download)

## Source
- Share link (verbatim): https://www.facebook.com/share/r/1Db6nao268/
- Canonical reel: https://www.facebook.com/reel/1577149444079318
- Owner/caption: **unknown (no caption returned — not invented)**
- Route history: yt-dlp FAILED first (remote_end_closed; see RECOVERED.md for the original record). Recovered 2026-11-04 via the FDown browser route (FDown.vn public link box, highest MP4 quality offered, no login, no private-video tool, no FDown code copied). No re-download by this job — the file below was already on disk and verified.

## File (verified)
- v032.mp4 — 5,933,007 B, H.264, 720×1280, 24 fps, 25.59 s (ffprobe), 614 frames tracked (OpenCV read).
- SHA-256: `688508023a159a8860eea4cdaf44c926b27af991f79694d42ef264501d559c53`
- No H.264 working copy needed (source reads fully in OpenCV; the H.264-copy step applies to codecs that read 0 frames, e.g. AV1 originals — not the case here).
- Tracker: track032.py (adapted from track142.py; MediaPipe Tasks API; video-mocap venv; `LD_LIBRARY_PATH=video-mocap/lib` for libEGL).
- Frame checks: `frames/check_1.jpg` … `frames/check_5.jpg`.

## Content (frame-checked)
One woman in a navy short-sleeve top and teal shorts, across two scenes with on-screen text 'It's Monday!' throughout. First, back to camera in a bedroom (mirror, stacked shoe boxes), hands on hips. Then in a gym: standing in side/back profile beside a loaded barbell, then seated on the floor leaning back against a glute bench with the barbell beside her. Other gym-goers appear in the background; the tracker follows the lead subject only. Face is back/side-on or distant, which matches the 0 face frames.

## Tracks (every frame at source fps; counts are detected frames out of 614)
- Pose, 33 landmarks: v032_pose.csv — **609/614**
- Face mesh, 478 landmarks: v032_face_mesh.csv — **0/614**
- Face blendshapes, 52 categories: v032_face_blendshapes.csv — **0/614**
- Eyes/lips derived table: v032_eyes_lips.csv — **0/614**
- Hands, 2×21: v032_hands.csv — **76/614** frames with at least one hand (21 with both hands)
- Silhouette + body parameters: v032_body_params.csv — **614/614** rows (614 with segmentation)

## Body parameters (honesty rules)
- Filter: upright filter 232/614 pass (pose detected AND |shoulder–hip vertical span| ≥ 0.15, i.e. torso upright rather than flat/kneeling); horizontal-adapted medians below use all pose-detected frames
- Pose medians (normalised, NOT cm): shoulder width 0.2321, hip width 0.1577 (upright filter); hip centre median (all pose frames) cx 0.4917, cy 0.6164, cx range [0.3123, 0.8363], cy range [0.4883, 0.957]
- Silhouette row widths at landmark rows, pixels only (NOT anatomical widths — 2D projection spans, arms included where they fall on the row): {shoulder_px: 279.0, hip_px: 303.0, waist_px: 308.0, chest_px: 324.0, thigh_px: 275.0, calf_px: 323.0}. Circumference-style figures are pi × row width, pixels only, ESTIMATES FROM 2D SILHOUETTE, NOT tape, NOT cm.
- Jiggle PROXIES only (15-frame rolling-median detrend SD, normalised): {"hip_width_sd": 0.0169, "shoulder_width_sd": 0.0196, "hip_cy_sd": 0.0067} — motion-dominated; do NOT use as tissue jiggle. Tissue displacement NOT MEASURED.
- Buttocks: Visible from behind in the bedroom scene and in side/back gym profile (clothed); no 3D depth claimed.
- Thigh gap: Thigh-gap rows 243/614, median 0 px (thighs together where measurable); not a standing-only figure, since scenes mix standing and seated floor poses.
- Knees: left knee visibility ≥0.5 on 569/614 frames, right knee 257/614. Hands: 76/614 frames. Segmentation frames 614/614. Mask row widths are silhouette spans at landmark rows, NOT anatomical widths; circumference figures are pi x row width, pixels only, NOT cm, NOT tape.

## Blender / gameplay lessons (only what is visible)
- Multi-scene continuity: the same lead-subject track spans a bedroom cut and gym cuts — a reference for how pose re-acquires across cuts, and a warning that medians mix scenes (do not read them as one pose).
- Gym floor sequence: standing barbell-side profile and a seated floor lean against a glute bench — setup/rest poses around a lift, not a completed lift rep in the checked frames.
- Face layer must come from another source (0 face frames — back/side/distant throughout).
- No poke/press/contact appears — teaches no dent or press timing.

No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims.
