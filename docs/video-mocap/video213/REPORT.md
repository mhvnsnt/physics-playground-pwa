# Video 213 — REPORT

## Source
- Share (verbatim, as sent): https://www.facebook.com/share/r/1K4J7iGBMu/
- Canonical reel / owner / caption: not recorded by the download job, nothing invented.
- Duplicate check: share code `1K4J7iGBMu` was claimed as video 213 by the 9-link batch job.

## Download (pinned route, resumed job — file already on disk, NOT re-downloaded)
- File: `v213.mp4` — 1,544,655 B, AV1, 1080×1920, 25.435 fps (5087/200 — an odd container rate, recorded as read, not rounded to 30), 5.062 s, 128 frames, SHA-256 `9bb5da0bb325e6b047803ae66ee781b79ed20d634dda7cbc370b2c98a7646f20`.
- Working copy: `v213-h264.mp4` — 2,831,054 B, H.264, 1080×1920 (tracking source; original AV1 retained untouched).
- The 9-link batch job downloaded the file, made the H.264 copy, extracted 5 check frames and wrote `track213.py`, then errored before tracking. This resume job ran the existing tracker script unchanged — no re-download, no overwrite of the verified mp4.

## Content (frame checks 0 / 32 / 64 / 96 / 127)
Single woman indoors, head-and-shoulders selfie, floral daisy top. She sticks her tongue out at the camera early (check frame 0), waves a hand at the lens, smiles with eyes closed/squinting through the middle (check frame 64), and ends with a finger pointed at her chin (check frame 127). No second person, no body below the chest in frame, no walk, no dance, no poke.
- Scene check: ffmpeg scene detection (`select='gt(scene,0.35)'`) over the full clip returned ZERO scene changes — one continuous take. Under the segment-split rule, no split is needed: one segment, frames 0–127, FEMALE, single subject, face + hand-gesture performance.
- Segments: 0–127, FEMALE, single-subject, head-and-shoulders selfie (tongue-out → hand wave → closed-eye smile → finger-to-chin).

## Tracks (every frame at 25.435 fps, 128 rows each)
- Pose, 33 landmarks: **128/128** (head/shoulders only in frame — pose below the chest is extrapolation, never quote it)
- Face mesh, 478 landmarks: **128/128**
- Face blendshapes, 52 categories: **128/128** — verified: NO `tongue*` category in this tracker's blendshape output, so the visible tongue-out is NOT in any CSV.
- Eyes/lips derived table: **128/128**
- Hands, 2×21: **119/128** frames with a hand (118 one-hand, 1 two-hand) — the waving hand at the lens.
- Silhouette + body parameters: **128 rows** (selfie mask on 128/128, but it is a head-and-shoulders crop span, not a body silhouette)

## Face numbers (the usable result)
Blendshape scores, detected frames only (0.0–1.0):
- mouthSmileLeft median 0.6744 / max 0.8751 (frame 2); mouthSmileRight median 0.6337 / max 0.8606 (frame 3) — a SUSTAINED smile clip, not just smile moments.
- mouthPucker median 0.0985 / max 0.8981 (frame 59) — a strong pucker moment inside the smile.
- jawOpen median 0.0008 / max 0.6576 (frame 10) — mouth mostly closed, one wide opening for the early tongue-out; the tongue itself is NOT tracked.
- browInnerUp median 0.9320 — treat cautiously: close-up saturation pattern (same as 211/156); a blendshape score, not a measured brow angle.
- eyeBlink medians L 0.5960 / R 0.5228 — these read HIGH because she smiles with eyes closed/squinting through much of the clip (check frames 0/64/127 all show closed or near-closed eyes). NOT a blink rate.
- Eyes/lips table: jaw_open (landmark distance) median 0.0029 / max 0.0598; mouth_open_ratio median 0.0158 — mouth essentially closed except the tongue-out opening.
- Tongue: VISIBLE in the video (early tongue-out, check frame 0) but NOT TRACKED — no tongue channel exists in this tracker version. A tongue layer would need a tongueOut-capable tracker or hand-authored motion — never faked from these CSVs.

## Body parameters (NOT MEASURABLE — head-and-shoulders)
- Body below the chest is NOT in frame. Mask widths are crop spans only. Thigh gap: NOT MEASURABLE. Buttocks: NOT VISIBLE. Jiggle: NOT MEASURED.
- Do not quote any body number from this clip as a measurement.

## Blender / gameplay lesson (only what is visible)
A friendly face + hand-gesture reference: sustained smile with closed-eye squint, one tongue-out beat, a hand wave at the lens, and a finger-to-chin pose. It pairs with 149 (talking/smiling) and 211 (pout/tongue-out): 213 adds the sustained-smile + hand-wave combination. NOT a body, walk, dance, or poke reference. No poke, press, or dent appears — do not use for belly-poke parameters.

## Deliverables (all in this folder)
- `v213.mp4` (original AV1), `v213-h264.mp4` (H.264 working copy, tracking source)
- `vpose.csv`, `vface_mesh.csv`, `vface_blendshapes.csv`, `veyes_lips.csv`, `vhands.csv`, `vbody_params.csv` — 128 rows each (short names, as produced by this batch's scripts)
- `track213.py` (tracker script, from the 9-link batch job, run unchanged), `frames/check_0.jpg`, `check_32.jpg`, `check_64.jpg`, `check_96.jpg`, `check_127.jpg`
- `video213_motion_notes.json`

## Limits carried forward
No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims. No tongue column invented. Nothing pushed. Does NOT need the FDown browser route.
