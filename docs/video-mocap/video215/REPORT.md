# Video 215 — REPORT

## Source
- Share (verbatim, as sent): https://www.facebook.com/share/r/1EtVv4MtCn/
- Canonical reel / owner / caption: not recorded by the download job, nothing invented.
- Duplicate check: share code `1EtVv4MtCn` was claimed as video 215 by the 9-link batch job.

## Download (pinned route, resumed job — file already on disk, NOT re-downloaded)
- File: `v215.mp4` — 4,600,460 B, AV1, 1080×1920, 30 fps, 19.457 s, 584 frames nominal, SHA-256 `59a0ded9e35c08f98bbbfde3bbe8e7a2f0714758ca5826cf957f737f66c3b39d`.
- Working copy: `v215-h264.mp4` — 6,253,011 B, H.264, 1080×1920, 583 frames at 30 fps (tracking source; original AV1 retained untouched).
- **Truncation found and fixed by this resume job:** the 9-link batch job's H.264 copy held only 449 frames (its check-frame set also stopped at frame 437) — the last ~4.5 s of the original were missing from the working copy. The first track run in this resume job therefore covered only frames 0–448; those CSVs are preserved in `truncated-449-run/` for the record. The working copy was then re-encoded in full from the untouched original (583 frames read; nominal 584 — one last-frame rounding, same as 213), the truncated copy preserved as `v215-h264-TRUNCATED-449f.mp4`, and the tracker re-run on the full copy. All numbers below are from the FULL 583-frame track.
- The 9-link batch job downloaded the file, made the (truncated) H.264 copy, extracted 4 check frames and wrote `track215.py`, then errored before tracking. This resume job ran the existing tracker script unchanged on the fixed copy — no re-download, no overwrite of the verified original mp4.

## Content (frame checks 0 / 145 / 291 / 437 + full-clip face run)
Single woman, head-and-shoulders selfie indoors, jersey top, reddish shoulder-length hair. She holds a pout to camera (check frame 0), glances sideways with eyes rolled to the side (check frame 145), opens into a wide-eyed smile (check frame 291), and ends smiling with a side glance (check frame 437). No second person, no body below the chest in frame, no walk, no dance, no poke.
- Scene check: ffmpeg scene detection (`select='gt(scene,0.35)'`) over the full clip returned ZERO scene changes — one continuous take. Under the segment-split rule, no split is needed: one segment, frames 0–582, FEMALE, single subject, face performance (pout → side-eye glance → wide-eyed smile).
- Segments: 0–582, FEMALE, single-subject, head-and-shoulders selfie (pout → side-eye glance → wide-eyed smile → smiling side glance).

## Tracks (every frame at 30 fps, 583 rows each — FULL track)
- Pose, 33 landmarks: **583/583** (head/shoulders only in frame — pose below the chest is extrapolation, never quote it)
- Face mesh, 478 landmarks: **583/583**, one continuous run frames 0–582 (no gaps)
- Face blendshapes, 52 categories: **583/583** — verified: NO `tongue*` category in this tracker's blendshape output.
- Eyes/lips derived table: **583/583**
- Hands, 2×21: **0/583** — hands out of frame, real result.
- Silhouette + body parameters: **583 rows** (selfie mask on 583/583, but it is a head-and-shoulders crop span, not a body silhouette)

## Face numbers (the usable result)
Blendshape scores, detected frames only (0.0–1.0):
- mouthPucker median 0.1883 / max 0.9745 (frame 505) — a held pout with a very strong late peak. Note: frame 505 lies in the previously-missing tail (frames 449–582) — the truncation fix recovered the clip's strongest pucker moment.
- mouthSmileLeft median 0.0030 / max 0.7921 (frame 410); mouthSmileRight median 0.0028 / max 0.8429 (frame 375) — smiles are moments, not sustained; the clip is pout-led, smile-punctuated.
- jawOpen median 0.0029 / max 0.2447 (frame 132) — mouth essentially closed throughout; NOT a jaw-open clip.
- browInnerUp median 0.1448 / max 0.8666 — notably LOW versus the close-up selfies in this batch (211/213/216 all read ~0.9 medians); this face sits further from the lens, so no saturation warning applies — the low median is the track, not an artefact flag.
- eyeBlink medians L 0.4023 / R 0.3114 — NOT a blink rate: the side-eye glances (check frame 145, one eye nearly closed while glancing sideways) drive these scores.
- Eyes/lips table: jaw_open (landmark distance) median 0.0087 / max 0.0565; mouth_open_ratio median 0.0418; gaze_dx medians L −0.0237 / R +0.0269 with ranges to ±0.20 — real side-glance travel in 2D iris estimates, the clip's signature eye motion.
- Tongue: not a tongue clip; no tongue column exists in this tracker version in any case.

## Body parameters (NOT MEASURABLE — head-and-shoulders)
- Body below the chest is NOT in frame. Mask widths are crop spans only. Thigh gap: NOT MEASURABLE. Buttocks: NOT VISIBLE. Jiggle: NOT MEASURED.
- Do not quote any body number from this clip as a measurement.

## Blender / gameplay lesson (only what is visible)
A pout-led face performance with the best side-eye glances in this batch: held pout → sideways eye roll/glance → wide-eyed smile → smiling side glance, tracked cleanly for all 583 frames with no gaps. It pairs with 143 (eye rolls), 168 (eye roll + tongue-out), and 211 (pout/tongue-out): 215 adds sustained pout + lateral gaze as a combinable layer. NOT a body, walk, dance, or poke reference. No poke, press, or dent appears — do not use for belly-poke parameters.

## Deliverables (all in this folder)
- `v215.mp4` (original AV1), `v215-h264.mp4` (full H.264 working copy, tracking source), `v215-h264-TRUNCATED-449f.mp4` (the batch job's truncated copy, preserved), `truncated-449-run/` (first, partial track CSVs, superseded)
- `vpose.csv`, `vface_mesh.csv`, `vface_blendshapes.csv`, `veyes_lips.csv`, `vhands.csv`, `vbody_params.csv` — 583 rows each, FULL track (short names, as produced by this batch's scripts)
- `track215.py` (tracker script, from the 9-link batch job, run unchanged), `frames/check_0.jpg`, `check_145.jpg`, `check_291.jpg`, `check_437.jpg`
- `video215_motion_notes.json`

## Limits carried forward
No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims. No tongue column invented. Nothing pushed. Does NOT need the FDown browser route.
