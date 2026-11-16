# Video 369 — REPORT (draft, contact-sheet review pending)

## Source
- Share (verbatim): https://www.facebook.com/share/r/1DtpbERPqZ/
- Canonical reel: https://www.facebook.com/reel/1983113892608936/

## Download (pinned route)
- File: `v369.mp4` — 1209025 B, h264, 720x1280, 30.0 fps, 6.133 s, SHA-256 `45e45432536796b3f7b2f8f20e52e71835cd6e8768d9fefd5d3845b4752c7732`.
- Tracking source: `v369.mp4` (original is H.264, tracked directly)
- Tracker: isolated venv (numpy 1.26.4) — system python3 numpy 2.5.4 breaks mediapipe via system matplotlib; system python left untouched.

## Tracks (every frame, 184 rows read, 184 nominal)
- Pose, 33 landmarks: **184/184**
- Face mesh, 478 landmarks: **0/184**
- Face blendshapes, 52 categories: **0/184** — no tongue category in this tracker output, so any visible tongue is NOT in any CSV.
- Eyes/lips derived table: **0/184**
- Hands, 2x21: **0/184** (0 one-hand, 0 two-hand frames)
- Silhouette + body parameters: **184 rows**, selfie mask detected 184 frames.

## Scene cuts (ffmpeg, gt(scene,0.35))
- Cut frames: none — one continuous take under this threshold
- Segments under the segment rule (every cut its own motion; male/female/group split; short openings and non-person cutaways kept and labelled) are assigned after contact-sheet review — not guessed here.

## Face numbers (blendshape maxima, detected frames only, 0.0–1.0)

## Jiggle proxy (labelled proxy only, never true tissue movement)
- Mask-width oscillation (median / IQR / std, normalised units, never cm):
- hip_width_mask_norm: n=184, median 0.5361, IQR 0.1861 (34.71% of median), std 0.0984
- shoulder_width_mask_norm: n=184, median 0.4431, IQR 0.0222 (5.01% of median), std 0.0158
- waist_width_mask_norm: n=184, median 0.2875, IQR 0.0375 (13.04% of median), std 0.0631
- chest_width_mask_norm: n=184, median 0.2306, IQR 0.0417 (18.08% of median), std 0.0292

## Limits
- No retarget claimed (CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims. No tongue column invented. Nothing pushed, nothing landed, no live file touched.
- Content: FEMALE single-subject, back-to-camera squat hold indoors, on-screen text about training 30 minutes 3-5x a week. Face NOT VISIBLE, hands NOT DETECTED.
- Segments: 0-183: one continuous take, no scene cuts. Body pose only; no face or hand numbers are quoted.

## Content (contact-sheet review)
- FEMALE single-subject, back-to-camera squat hold indoors, on-screen text about training 30 minutes 3-5x a week. Face NOT VISIBLE, hands NOT DETECTED.
- Segments: 0-183: one continuous take, no scene cuts. Body pose only; no face or hand numbers are quoted.
