# Video 218 — REPORT

## Source
- Share (verbatim, as sent): https://www.facebook.com/share/r/1CE44KHj5S/
- Canonical reel / owner / caption: not recorded by the download job, nothing invented.
- Duplicate check: share code `1CE44KHj5S` was claimed as video 218 by the 9-link batch job.

## Download (pinned route, resumed job — file already on disk, NOT re-downloaded)
- File: `v218.mp4` — 8,152,389 B, AV1, 720×1280, 30 fps, 52.963 s, 1589 frames nominal, SHA-256 `71f0685458274d0db6b8096fadb4d1244c6cf31499e37b89885afdd66bc03b85`.
- Working copy: `v218-h264.mp4` — 12,827,976 B, H.264, 720×1280, 52.933 s (tracking source; original AV1 retained untouched).
- **Truncation found and fixed by this resume job (twice over):** the 9-link batch job's H.264 copy held only 606 frames / 20.2 s — the last ~33 s of the original were missing. A first track run in this resume job (on that truncated copy) was STOPPED as soon as the truncation was verified (exit 143, logged in `resume211_218.log`; no CSVs were written, since the script writes only at the end). The working copy was then re-encoded in full from the untouched original (an intermediate encode was killed by a service restart mid-write and re-run clean), the truncated copy preserved as `v218-h264-TRUNCATED-606f.mp4`, and the tracker re-run on the full copy. All numbers below are from the FULL 1588-frame track.
- The 9-link batch job downloaded the file, made the (truncated) H.264 copy, extracted 2 check frames and wrote `track218.py`, then errored before tracking. This resume job ran the existing tracker script unchanged on the fixed copy — no re-download, no overwrite of the verified original mp4.

## Content (frame checks 0 / 397 + second-half checks 800 / 1200 / 1550 + transition checks 250 / 350 / 450 / 550)
Single woman in a gym, full body, patterned sports top, black leggings, workout gloves, long braids. The camera circles her for the whole clip (side → back → front-side views, continuously moving). She walks in, sits at a lat-pulldown machine, and does seated lat-pulldown reps for most of the clip, with brief standing adjustments at the machine between sets (check frame 450 shows her standing bent over the machine's weight stack). A second person appears only as a background reflection in the mirror at the end (check frame 1550) — lead subject only, background person NOT tracked.
- Scene check: ffmpeg scene detection (`select='gt(scene,0.35)'`) over the full clip returned ZERO scene changes — one continuous take, no cut. Under the segment-split rule the clip is ONE segment with a PER-MOTION split (same person, same gym, same machine throughout):
  - Motion 1, frames ~0–~250: standing / walk-in / sit-down at the machine. Seated position is CONFIRMED at frame 250 (seated pulldown, arms overhead, back view); the exact sit-down frame inside 0–250 was not pinpointed, so the boundary is given as approximate, never as an exact frame.
  - Motion 2, frames ~250–1587: seated lat-pulldown reps (arms overhead → pull to chest → return, repeated), with brief standing machine adjustments inside the set (e.g. frame 450).
- Segments: 0–1587, FEMALE, single-subject (lead only), one continuous gym take; motions: (1) walk-in + sit-down ~0–~250, (2) seated lat-pulldown reps ~250–1587.

## Tracks (every frame at 30 fps, 1588 rows each — FULL track)
- Pose, 33 landmarks: **1537/1588** (51 missing rows are the most occluded/circling frames — nothing filled in)
- Face mesh, 478 landmarks: **22/1588** — a REAL result, not a tracker failure: she is back-to-camera or in side profile for nearly the whole clip. Face frames are 68–73, 1064, 1268–1270, 1283, and 1568–1580 (the end, as the camera circles to her front). Face numbers below are a PARTIAL layer from those 22 frames only, never a clip-level claim.
- Face blendshapes, 52 categories: **22/1588** — verified: NO `tongue*` category in this tracker's blendshape output.
- Eyes/lips derived table: **22/1588**
- Hands, 2×21: **111/1588** frames with a hand (all one-hand, 0 two-hand) — hands are mostly on the pulldown bar, gloved (fingers covered, so hand landmarks are estimates where they fire), or out of frame. Thin hand track, honestly so.
- Silhouette + body parameters: **1588 rows** (selfie mask on 1587/1588)

## Face numbers (PARTIAL layer — 22 frames only)
Blendshape scores, detected frames only (0.0–1.0):
- mouthPucker median 0.0193 / max 0.9712 (frame 1283) — the max is a SINGLE-frame spike in a 22-frame sample, not a held pout; do not quote it as a clip-level pout.
- jawOpen median 0.0002 / max 0.0515 — mouth essentially closed on the few face frames.
- mouthSmile medians L 0.0246 / R 0.0063 (max R 0.5373, frame 1269) — not a smile clip on this evidence.
- browInnerUp median 0.0355 — low; no saturation question on 22 side/front frames.
- eyeBlink medians L 0.1464 / R 0.1835 — NOT a blink rate (22 scattered frames).
- Do not build a face layer for this clip from these 22 frames alone.

## Body parameters (full-body track, but side/back views + circling camera — projections, NOT anatomy)
- Pose is a full-body track through a circling camera: shoulder/hip landmark paths are usable as a MOVEMENT shape (walk-in, sit-down, repeated overhead arm pulls, torso lean into each pull), NOT as frontal body measurements. Mask row widths (720 px frame medians): shoulder 362 px, hip 477.5 px — CLOTHED side/back spans under a moving camera, never anatomical widths and never cm.
- Wrist heights confirm the pulldown cycle: wrist-y block medians swing from ~0.3 (arms down at chest) to negative values (arms overhead, above the frame top, extrapolated) across the seated section — the rep cycle is in the track, even though the camera circles.
- Thigh gap: a gap value exists on only 140 rows, median 0 px — thighs together in leggings, seated or standing; NO thigh-gap figure is quoted beyond that.
- Buttocks: visible clothed in back/side view throughout the seated section; no 3D depth claimed, no separation measurement from clothed views.
- Jiggle: NOT MEASURED as tissue jiggle. Any width variation here is stance, seat position, and camera circling — motion-dominated. Do not use as a tissue-jiggle figure.

## Blender / gameplay lesson (only what is visible)
The batch's only full-body gym reference: walk-in → sit-down → repeated seated lat-pulldown reps, tracked full-body for 1588 frames with a circling camera. Usable as a seated upper-body exercise cycle (overhead arm pull path, torso lean into the pull, seated hip/knee placement) and as a circling-camera case (pose stays 1537/1588 even as the view rotates). NOT a walk cycle (the walk-in is seconds, not a loop), NOT a face reference (22/1588), NOT a dance or pose reference. No poke, press, or dent appears — do not use for belly-poke parameters.

## Deliverables (all in this folder)
- `v218.mp4` (original AV1), `v218-h264.mp4` (full H.264 working copy, tracking source), `v218-h264-TRUNCATED-606f.mp4` (the batch job's truncated copy, preserved)
- `vpose.csv`, `vface_mesh.csv`, `vface_blendshapes.csv`, `veyes_lips.csv`, `vhands.csv`, `vbody_params.csv` — 1588 rows each, FULL track (short names, as produced by this batch's scripts)
- `track218.py` (tracker script, from the 9-link batch job, run unchanged), `frames/check_0.jpg`, `check_397.jpg`, `check2_1.jpg` (f800), `check2_2.jpg` (f1200), `check2_3.jpg` (f1550), `check3_1.jpg` (f250), `check3_2.jpg` (f350), `check3_3.jpg` (f450), `check3_4.jpg` (f550)
- `video218_motion_notes.json`

## Limits carried forward
No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims. No tongue column invented. Face layer is 22 scattered frames only. Sit-down boundary is approximate (~frame 250 confirmed seated, exact frame not pinpointed). Nothing pushed. Does NOT need the FDown browser route.
