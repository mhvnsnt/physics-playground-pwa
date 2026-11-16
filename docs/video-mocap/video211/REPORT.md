# Video 211 — REPORT

## Source
- Share (verbatim, as sent): https://www.facebook.com/share/r/1F3uY7URAf/
- Canonical reel: not recorded by the download job (share code claimed by the 9-link batch job 2026-11-04; owner/caption not returned by the download step, nothing invented).
- Duplicate check: share code `1F3uY7URAf` was claimed as video 211 by the 9-link batch job; the same code also appeared as the repeated 10th link in that batch message (duplicate, not a second video).

## Download (pinned route, resumed job — file already on disk, NOT re-downloaded)
- File: `v211.mp4` — 2,621,379 B, AV1, 1440×2560, 30 fps, 5.505 s, 165 frames, SHA-256 `e96296b1393e9bc13a56d7d61b760d214e8f864fe7caf26790d50d95bc9f69d5`.
- Working copy: `v211-h264.mp4` — 4,460,445 B, H.264, 1440×2560, 30 fps (tracking source; original AV1 retained untouched).
- The 9-link batch job downloaded the file, made the H.264 copy, extracted 5 check frames and wrote `track211.py`, then errored before tracking. This resume job ran the existing tracker script unchanged — no re-download, no overwrite of the verified mp4.

## Content (frame checks 0 / 41 / 82 / 123 / 164)
Single woman in a car, head-and-shoulders selfie, camera held TILTED (the whole clip leans sideways — head tilt in the picture is camera tilt, not a head-pose measurement). She holds a pout to camera, sticks her tongue out long (check frame 82), then returns to a pout/smile. She wears a collared work shirt with a name badge. No second person, no body below the chest in frame, no walk, no dance, no poke.
- Scene check: ffmpeg scene detection (`select='gt(scene,0.35)'`) over the full clip returned ZERO scene changes — one continuous take. Under the segment-split rule, no split is needed: one segment, frames 0–164, FEMALE, single subject, face performance.
- Segments: 0–164, FEMALE, single-subject, tilted-camera face close-up (pout → tongue-out → pout/smile).

## Tracks (every frame at 30 fps, 165 rows each)
- Pose, 33 landmarks: **165/165** (pose rows exist on this close-up but only the head/shoulders are in frame — pose below the chest is extrapolation, never quote it)
- Face mesh, 478 landmarks: **165/165**
- Face blendshapes, 52 categories: **165/165** — verified: NO `tongue*` category in this tracker's blendshape output, so the visible tongue-out is NOT in any CSV.
- Eyes/lips derived table: **165/165**
- Hands, 2×21: **0/165** — hands are out of frame (phone held out of shot), a real result, not a tracker failure
- Silhouette + body parameters: **165 rows** (selfie mask on 165/165, but it is a head-and-shoulders crop span, not a body silhouette)

## Face numbers (the usable result)
Blendshape scores, detected frames only (0.0–1.0):
- mouthPucker median 0.1770 / max 0.9544 (frame 131) — held pout with a strong peak, pairs with 147's held closed-mouth pout.
- jawOpen median 0.1045 / max 0.7322 (frame 72) — wide opening for the tongue-out moment (visible at check frame 82); the tongue itself is NOT tracked.
- mouthSmileLeft median 0.0111 / max 0.5936 (frame 102); mouthSmileRight median 0.0127 / max 0.8021 (frame 103) — smile moments at the end, not a sustained smile clip.
- browInnerUp median 0.9421 / max 0.9868 — treat cautiously: in an extreme close-up the tracker saturates brows high (same pattern as video 156); it is a blendshape score, not a measured brow angle.
- browDown medians ~0.0 — not a frowning clip.
- eyeBlink medians L 0.3585 / R 0.1638 — blink scores in a close-up with glances, NOT a verified blink rate.
- Eyes/lips table: jaw_open (landmark distance) median 0.0467 / max 0.1186; mouth_open_ratio median 0.3809 / max 0.9033.
- Tongue: VISIBLE in the video (long tongue-out, check frame 82) but NOT TRACKED — no tongue channel exists in this tracker version. A tongue layer would need a tongueOut-capable tracker or hand-authored motion — never faked from these CSVs.

## Body parameters (NOT MEASURABLE — close-up)
- Body below the chest is NOT in frame. Pose shoulder width median 0.7221 (normalised) and mask shoulder width median 1111 px on the 1440 px frame are CROP SPANS of a tilted close-up, never anatomy. Hip/waist/chest mask widths: no rows (landmarks off-frame). Thigh gap: NOT MEASURABLE. Buttocks: NOT VISIBLE. Jiggle: NOT MEASURED.
- Do not quote any body number from this clip as a measurement.

## Blender / gameplay lesson (only what is visible)
A tilted-camera face-expression reference: held pout → long tongue-out → pout/smile, with eye glances to camera. It joins the face family 143 (wide jaw + pucker), 147 (held closed-mouth pout), 149 (talking/smiling), 168 (sustained tongue-out with eye roll): 211 adds a tilted car-selfie framing of the same pout/tongue-out pair. NOT a body, walk, dance, or poke reference. No poke, press, or dent appears — do not use for belly-poke parameters.

## Deliverables (all in this folder)
- `v211.mp4` (original AV1), `v211-h264.mp4` (H.264 working copy, tracking source)
- `vpose.csv`, `vface_mesh.csv`, `vface_blendshapes.csv`, `veyes_lips.csv`, `vhands.csv`, `vbody_params.csv` — 165 rows each (note: this batch's scripts use the short names, not the `v211_*` names used by some other videos)
- `track211.py` (tracker script, from the 9-link batch job, run unchanged), `frames/check_0.jpg`, `check_41.jpg`, `check_82.jpg`, `check_123.jpg`, `check_164.jpg`
- `video211_motion_notes.json`

## Limits carried forward
No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims. No tongue column invented. Nothing pushed. Does NOT need the FDown browser route.
