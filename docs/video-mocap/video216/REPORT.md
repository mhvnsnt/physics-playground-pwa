# Video 216 — REPORT

## Source
- Share (verbatim, as sent): https://www.facebook.com/share/r/18o4MnsF48/
- Canonical reel / owner / caption: not recorded by the download job, nothing invented.
- Duplicate check: share code `18o4MnsF48` was claimed as video 216 by the 9-link batch job.

## Download (pinned route, resumed job — file already on disk, NOT re-downloaded)
- File: `v216.mp4` — 1,478,102 B, AV1, 1080×1920, 26.883 fps (26883/1000 — an odd container rate, recorded as read), 5.505 s, 148 frames, SHA-256 `d1588201805b29f772637beb65f4a3d41d5e8c99cf81dc7b32e78ca698e11839`.
- Working copy: `v216-h264.mp4` — 1,809,072 B, H.264, 1080×1920 (tracking source; original AV1 retained untouched). Working-copy frame count verified: 148 = full clip.
- The 9-link batch job downloaded the file, made the H.264 copy, extracted 5 check frames and wrote `track216.py`, then errored before tracking. This resume job ran the existing tracker script unchanged — no re-download, no overwrite of the verified mp4.

## Content (frame checks 0 / 37 / 74 / 111 / 147)
Single woman, head-and-shoulders selfie in BLACK-AND-WHITE filter, checkered teddy-bear top, indoors under a corrugated roof. She smiles broadly and talks to camera throughout, with a hand waving at the lens edge at the start and end (check frames 0 and 147). No second person, no body below the chest in frame, no walk, no dance, no poke.
- Scene check: ffmpeg scene detection (`select='gt(scene,0.35)'`) over the full clip returned ZERO scene changes — one continuous take. Under the segment-split rule, no split is needed: one segment, frames 0–147, FEMALE, single subject, B&W-filtered talking/smiling selfie.
- Segments: 0–147, FEMALE, single-subject, black-and-white filter, talking + sustained smile + hand wave at lens edge.

## Tracks (every frame at 26.883 fps, 148 rows each)
- Pose, 33 landmarks: **148/148** (head/shoulders only in frame — pose below the chest is extrapolation, never quote it)
- Face mesh, 478 landmarks: **148/148**
- Face blendshapes, 52 categories: **148/148** — verified: NO `tongue*` category in this tracker's blendshape output.
- Eyes/lips derived table: **148/148**
- Hands, 2×21: **88/148** frames with a hand (80 one-hand, 8 two-hand) — the waving hand at the lens edge.
- Silhouette + body parameters: **148 rows** (selfie mask on 148/148, but it is a head-and-shoulders crop span, not a body silhouette)

## Face numbers (the usable result)
Blendshape scores, detected frames only (0.0–1.0):
- mouthSmileLeft median 0.7335 / max 0.9038 (frame 13); mouthSmileRight median 0.7863 / max 0.8976 (frame 5) — a SUSTAINED broad smile, the strongest smile medians in this batch.
- jawOpen median 0.3110 / max 0.6811 (frame 74) — mouth open through much of the clip (talking/singing over the smile), not a single jaw beat.
- mouthPucker median 0.0490 / max 0.2035 (frame 49) — not a pout clip.
- browInnerUp median 0.8894 — treat cautiously (close-up saturation pattern); a blendshape score, not a measured brow angle.
- browDown medians ~0.0 — not a frowning clip.
- eyeBlink medians L 0.3835 / R 0.2984 — NOT a blink rate.
- Eyes/lips table: jaw_open (landmark distance) median 0.0403 / max 0.0535; mouth_open_ratio median 0.2748 / max 0.4885.

## Body parameters (NOT MEASURABLE — head-and-shoulders)
- Body below the chest is NOT in frame. Mask widths are crop spans only. Thigh gap: NOT MEASURABLE. Buttocks: NOT VISIBLE. Jiggle: NOT MEASURED.
- Do not quote any body number from this clip as a measurement.

## Blender / gameplay lesson (only what is visible)
A sustained-smile talking reference in a black-and-white filter: broad smile held across the clip with an open talking mouth and a hand wave at the lens edge. It pairs with 213 (sustained smile + wave) and 149 (talking/smiling): 216 adds the highest smile medians and the B&W-filter case (filter does not break the face track — 148/148). NOT a body, walk, dance, or poke reference. No poke, press, or dent appears — do not use for belly-poke parameters.

## Deliverables (all in this folder)
- `v216.mp4` (original AV1), `v216-h264.mp4` (H.264 working copy, tracking source)
- `vpose.csv`, `vface_mesh.csv`, `vface_blendshapes.csv`, `veyes_lips.csv`, `vhands.csv`, `vbody_params.csv` — 148 rows each (short names, as produced by this batch's scripts)
- `track216.py` (tracker script, from the 9-link batch job, run unchanged), `frames/check_0.jpg`, `check_37.jpg`, `check_74.jpg`, `check_111.jpg`, `check_147.jpg`
- `video216_motion_notes.json`

## Limits carried forward
No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims. No tongue column invented. Nothing pushed. Does NOT need the FDown browser route.
