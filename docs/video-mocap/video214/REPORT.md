# Video 214 — REPORT

## Source
- Share (verbatim, as sent): https://www.facebook.com/share/r/1d8A2mf3z1/
- Canonical reel / owner / caption: not recorded by the download job, nothing invented.
- Duplicate check: share code `1d8A2mf3z1` was claimed as video 214 by the 9-link batch job.

## Download (pinned route, resumed job — file already on disk, NOT re-downloaded)
- File: `v214.mp4` — 2,126,079 B, AV1, 1080×1920, 30 fps, 11.133 s, 334 frames, SHA-256 `675c71fab31110dd28b65018588eedc95ab1187b22c8d088c4645c46d3d7e0fd`.
- Working copy: `v214-h264.mp4` — 4,010,168 B, H.264, 1080×1920 (tracking source; original AV1 retained untouched).
- The 9-link batch job downloaded the file, made the H.264 copy, extracted 5 check frames and wrote `track214.py`, then errored before tracking. This resume job ran the existing tracker script unchanged — no re-download, no overwrite of the verified mp4.

## Content (frame checks 0 / 83 / 167 / 250 / 333)
Single woman, EXTREME face close-up filling the whole frame, wearing a pink chin/jaw mask that covers the lower face up to the mouth line, with nose piercings visible. Only part of the face is ever in frame (one eye and the mouth area dominate; the rest is cropped out). Across the clip her visible eye opens and closes and her lips move slightly — talking/lip-sync or breathing at this framing, not a posed expression sequence. No second person, no body in frame, no walk, no dance, no poke.
- Scene check: ffmpeg scene detection (`select='gt(scene,0.35)'`) over the full clip returned ZERO scene changes — one continuous take. Under the segment-split rule, no split is needed: one segment, frames 0–333, FEMALE, single subject, extreme masked close-up.
- Segments: 0–333, FEMALE, single-subject, extreme close-up with chin/jaw mask (eye open/close + lip movement visible, NOT tracked — see below).

## Tracks (every frame at 30 fps, 334 rows each — face track EMPTY, a real result)
- Pose, 33 landmarks: **332/334** — pose rows fire on this close-up, but only head/shoulders are in frame; pose below the chest is extrapolation and the pose numbers are NOT a usable body track for this clip.
- Face mesh, 478 landmarks: **0/334** — a REAL result, not a tracker failure: the extreme crop (partial face only) plus the chin/jaw mask means the face landmarker finds no complete face on any frame. Same pattern as video 150 (mask hides landmarks). Face mesh/blendshape/eyes-lips CSVs are written with empty values, nothing filled in.
- Face blendshapes, 52 categories: **0/334** (no rows with a face, and no `tongue*` category in this tracker's output in any case)
- Eyes/lips derived table: **0/334**
- Hands, 2×21: **0/334** — hands out of frame, real result.
- Silhouette + body parameters: **334 rows** (mask rows exist but are a face-crop span, not a body silhouette)

## Face numbers
NONE. There is no face track to quote from: no blendshape medians, no eye-open or gaze numbers, no lip numbers. The eye open/close and lip movement visible in the check frames are described from the pictures only and must NOT be turned into numbers or a retarget layer. Lower-face blendshape values would in any case be estimates over a mask-covered jaw (same caveat as video 157) — here there are not even estimates.

## Body parameters (NOT MEASURABLE — face close-up)
- No body in frame. Thigh gap: NOT MEASURABLE. Buttocks: NOT VISIBLE. Jiggle: NOT MEASURED.
- Do not quote any body number from this clip as a measurement.

## Blender / gameplay lesson (only what is visible)
A negative lesson, stated plainly: an extreme masked close-up like this yields NO usable face track and NO body track — it cannot feed an expression retarget or a body reference. Its only use is as a framing caution (partial-face + mask = untrackable) and as a visual reference for eye/lip motion that would have to be hand-authored, never derived from these CSVs. NOT a body, walk, dance, face-expression, or poke reference. No poke, press, or dent appears — do not use for belly-poke parameters.

## Deliverables (all in this folder)
- `v214.mp4` (original AV1), `v214-h264.mp4` (H.264 working copy, tracking source)
- `vpose.csv`, `vface_mesh.csv`, `vface_blendshapes.csv`, `veyes_lips.csv`, `vhands.csv`, `vbody_params.csv` — 334 rows each (face CSVs empty of detections, honestly so)
- `track214.py` (tracker script, from the 9-link batch job, run unchanged), `frames/check_0.jpg`, `check_83.jpg`, `check_167.jpg`, `check_250.jpg`, `check_333.jpg`
- `video214_motion_notes.json`

## Limits carried forward
No retarget claimed (tracking CSVs are not playable clips; here the face CSVs carry no detections at all). No cm measurements. No ARKit/Rokoko claims. No tongue column invented. Nothing pushed. Does NOT need the FDown browser route.
