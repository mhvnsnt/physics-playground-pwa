# Retarget batch 361–375 — STATUS

Resumed job (previous job 5bbc7e42 ended with no final report; its driver was
still running and finished chunk 1, then this resume ran chunk 2). All counts
below were verified on disk 2026-11-05: every GLB parsed for its RETARGETED
action (frame range = keyed frames / 15 fps), every demo mp4 ffprobe-checked
(H.264, 480x480, 12 frames, 2.0 s at 6 fps), every demo's 12 frames
pixel-compared (min consecutive-frame difference > 0 in all 35 demos — no
frozen demo; mean consecutive diff is the motion column below).

Pipeline: `video-mocap/retarget.py`, 2D-plane proxy `RETARGETED_2D_PROXY`,
Blender 5.2.0. Adri base: `hold-none-work/phone-glbs/adri_phone.glb`
(Adri Rig, 727 joints, 2181 keyed channels). Kiriko base:
`kiriko-phone-local/kiriko_phone_textured.glb` (Genesis 246, 738 keyed
channels). Keys only detected pose rows, sequentially at scene fps 15:
frames_keyed = detected rows in the segment, NOT source frames. Gaps are
dropped, so motion is time-compressed where detection gaps exist. That is the
pipeline's behaviour, recorded here, never presented as frame-matched to source.

## Per-clip per-model status

| video | segment | model | status | frames keyed | GLB size | demo mp4 | mean consec. frame diff | notes |
|---|---|---|---|---|---|---|---|---|
| 361 | whole | adri | NOT_APPLICABLE | — | — | — | — | hips outside frame in all 188 detected rows (hip_cy 0.65-1.41): head-and-shoulders selfie, body retarget not applicable; face retarget is a separate pipeline |
| 361 | whole | kiriko | NOT_APPLICABLE | — | — | — | — | hips outside frame in all 188 detected rows (hip_cy 0.65-1.41): head-and-shoulders selfie, body retarget not applicable; face retarget is a separate pipeline |
| 362 | whole | adri | RETARGETED | 397 | 95.5 MB | demos/v362_whole-adri-demo.mp4 (16833 B) | 1.14 | |
| 362 | whole | kiriko | RETARGETED | 397 | 42.3 MB | demos/v362_whole-kiriko-demo.mp4 (18554 B) | 2.04 | |
| 363 | segA | adri | RETARGETED | 180 | 90.9 MB | demos/v363_segA-adri-demo.mp4 (14963 B) | 0.91 | |
| 363 | segA | kiriko | RETARGETED | 180 | 40.8 MB | demos/v363_segA-kiriko-demo.mp4 (17108 B) | 2.32 | |
| 364 | whole | adri | NOT_APPLICABLE | — | — | — | — | hips outside frame in all 468 detected rows (hip_cy 1.17-1.62): upper-body eating close-up, body retarget not applicable; face/jaw retarget is a separate pipeline |
| 364 | whole | kiriko | NOT_APPLICABLE | — | — | — | — | hips outside frame in all 468 detected rows (hip_cy 1.17-1.62): upper-body eating close-up, body retarget not applicable; face/jaw retarget is a separate pipeline |
| 365 | whole | adri | RETARGETED | 535 | 98.4 MB | demos/v365_whole-adri-demo.mp4 (16944 B) | 0.91 | |
| 365 | whole | kiriko | RETARGETED | 535 | 43.3 MB | demos/v365_whole-kiriko-demo.mp4 (18331 B) | 2.54 | |
| 366 | whole | adri | RETARGETED | 448 | 96.6 MB | demos/v366_whole-adri-demo.mp4 (16905 B) | 1.11 | |
| 366 | whole | kiriko | RETARGETED | 448 | 42.7 MB | demos/v366_whole-kiriko-demo.mp4 (20178 B) | 2.44 | |
| 367 | whole | adri | RETARGETED | 578 | 99.3 MB | demos/v367_whole-adri-demo.mp4 (13977 B) | 0.47 | |
| 367 | whole | kiriko | RETARGETED | 578 | 43.6 MB | demos/v367_whole-kiriko-demo.mp4 (15928 B) | 1.66 | |
| 368 | whole | adri | RETARGETED | 661 | 101.1 MB | demos/v368_whole-adri-demo.mp4 (17243 B) | 0.83 | |
| 368 | whole | kiriko | RETARGETED | 661 | 44.2 MB | demos/v368_whole-kiriko-demo.mp4 (18971 B) | 2.16 | |
| 369 | whole | adri | RETARGETED | 184 | 91.0 MB | demos/v369_whole-adri-demo.mp4 (17155 B) | 0.99 | |
| 369 | whole | kiriko | RETARGETED | 184 | 40.8 MB | demos/v369_whole-kiriko-demo.mp4 (18286 B) | 2.64 | |
| 370 | s01 | adri | RETARGETED | 36 | 87.2 MB | demos/v370_s01-adri-demo.mp4 (10035 B) | 0.04 | |
| 370 | s01 | kiriko | RETARGETED | 36 | 39.7 MB | demos/v370_s01-kiriko-demo.mp4 (9778 B) | 0.18 | |
| 370 | s02 | adri | RETARGETED | 28 | 86.9 MB | demos/v370_s02-adri-demo.mp4 (11022 B) | 0.07 | |
| 370 | s02 | kiriko | RETARGETED | 28 | 39.7 MB | demos/v370_s02-kiriko-demo.mp4 (12488 B) | 0.49 | |
| 370 | s03 | adri | RETARGETED | 18 | 86.5 MB | demos/v370_s03-adri-demo.mp4 (10413 B) | 0.06 | |
| 370 | s03 | kiriko | RETARGETED | 18 | 39.6 MB | demos/v370_s03-kiriko-demo.mp4 (10490 B) | 0.34 | |
| 370 | s04 | adri | RETARGETED | 26 | 86.8 MB | demos/v370_s04-adri-demo.mp4 (16033 B) | 0.63 | |
| 370 | s04 | kiriko | RETARGETED | 26 | 39.7 MB | demos/v370_s04-kiriko-demo.mp4 (17625 B) | 0.96 | |
| 370 | s05 | adri | NOT_APPLICABLE | — | — | — | — | non-person food cutaway, 0 pose rows |
| 370 | s05 | kiriko | NOT_APPLICABLE | — | — | — | — | non-person food cutaway, 0 pose rows |
| 370 | s06 | adri | NOT_APPLICABLE | — | — | — | — | tracker false-positive pose rows (4) on food containers, no person in shot |
| 370 | s06 | kiriko | NOT_APPLICABLE | — | — | — | — | tracker false-positive pose rows (4) on food containers, no person in shot |
| 370 | s07 | adri | NOT_APPLICABLE | — | — | — | — | tracker false-positive pose rows (5) on food containers, no person in shot |
| 370 | s07 | kiriko | NOT_APPLICABLE | — | — | — | — | tracker false-positive pose rows (5) on food containers, no person in shot |
| 370 | s08 | adri | RETARGETED | 21 | 86.6 MB | demos/v370_s08-adri-demo.mp4 (14799 B) | 0.69 | |
| 370 | s08 | kiriko | RETARGETED | 21 | 39.6 MB | demos/v370_s08-kiriko-demo.mp4 (19103 B) | 1.45 | |
| 370 | s09 | adri | NOT_APPLICABLE | — | — | — | — | hand-only close-up, 1 spurious pose row |
| 370 | s09 | kiriko | NOT_APPLICABLE | — | — | — | — | hand-only close-up, 1 spurious pose row |
| 370 | s10 | adri | RETARGETED | 39 | 87.4 MB | demos/v370_s10-adri-demo.mp4 (14207 B) | 0.42 | |
| 370 | s10 | kiriko | RETARGETED | 39 | 39.8 MB | demos/v370_s10-kiriko-demo.mp4 (14011 B) | 0.56 | |
| 371 | whole | adri | RETARGETED | 363 | 94.8 MB | demos/v371-adri-demo.mp4 (16088 B) | 0.83 | |
| 371 | whole | kiriko | RETARGETED | 363 | 42.1 MB | demos/v371-kiriko-demo.mp4 (21139 B) | 2.06 | |
| 372 | whole | adri | RETARGETED | 451 | 96.6 MB | demos/v372_whole-adri-demo.mp4 (16151 B) | 0.66 | |
| 372 | whole | kiriko | RETARGETED | 451 | 42.7 MB | demos/v372_whole-kiriko-demo.mp4 (17014 B) | 2.19 | |
| 373 | whole | adri | NOT_APPLICABLE | — | — | — | — | hips outside frame in all 536 detected rows (hip_cy 1.47-2.33): face close-up, body retarget not applicable; face retarget is a separate pipeline |
| 373 | whole | kiriko | NOT_APPLICABLE | — | — | — | — | hips outside frame in all 536 detected rows (hip_cy 1.47-2.33): face close-up, body retarget not applicable; face retarget is a separate pipeline |
| 374 | whole | adri | RETARGETED | 226 | 91.9 MB | demos/v374_whole-adri-demo.mp4 (16103 B) | 0.69 | |
| 374 | whole | kiriko | RETARGETED | 226 | 41.1 MB | demos/v374_whole-kiriko-demo.mp4 (17067 B) | 2.29 | |
| 375 | whole | adri | FAILED | 1877 detected, 0 keyed | — | — | — | rc -9 (OOM kill during keying) on 3 straight runs; see FAILED→CHUNKED row below |
| 375 | whole | kiriko | RETARGETED | 1877 | 52.9 MB | demos/v375_whole-kiriko-demo.mp4 (17448 B) | 2.49 | |
| 375 | whole | adri | FAILED→CHUNKED | 1877 detected | — | — | — | whole-clip run died rc -9 (OOM) 3 times; resolved as part1 (938f) + part2 (939f) below |
| 375 | part1 | adri | RETARGETED | 938 | 107.0 MB | demos/v375_part1-adri-demo.mp4 (15290 B) | 0.82 | frames 0–939 of source |
| 375 | part2 | adri | RETARGETED | 939 | 107.0 MB | demos/v375_part2-adri-demo.mp4 (15290 B) | 0.66 | frames 940–1878 of source |

## Not applicable — body retarget (face retarget is a separate pipeline, owed)

- v361 Adri + Kiriko: head-and-shoulders selfie, hips outside frame in all 188 rows (hip_cy 0.65–1.41).
- v364 Adri + Kiriko: upper-body eating close-up, hips outside frame in all 468 rows (hip_cy 1.17–1.62).
- v373 Adri + Kiriko: face close-up, hips outside frame in all 536 rows (hip_cy 1.47–2.33).
- v370 s05/s06/s07/s09 (both models): non-person food cutaways (s05: 0 pose rows; s06/s07: 4–5 tracker false-positive rows on food containers; s09: hand-only close-up, 1 spurious pose row). Baking those would be garbage motion.
- v363 segment B: non-person mannequin-head cutaway — never retargeted as a person.

## Caveats, stated plainly

- v370 s08 keyed only 21 of 44 pose rows: the pipeline's hip filter drops rows
  where hips are out of frame. s10's 39 pose rows track the person's shadow
  figure plus lower legs, not a directly imaged full body — its retarget is a
  shadow-figure proxy, labelled as such.
- v375 Adri whole clip: three straight whole-clip runs died rc -9 (OOM kill
  during keying, 1877 frames). Resolved by splitting the pose CSV by source
  frame range into part1 (frames 0–939, 938 detected) and part2 (frames
  940–1878, 939 detected), each baked rc 0. The two halves are labelled
  part1/part2, never presented as a single whole-clip retarget.
- Duplicate file: `v371_whole-kiriko-retarget.glb` is a re-bake of
  `v371-kiriko-retarget.glb` (same 363 frames, same action); the canonical file
  is `v371-kiriko-retarget.glb`. The demo used the canonical file.
- Motion proof is clay Workbench renders on a dark-grey background, NOT the
  bright white background specified: `render_demo.py`'s white-world setting
  does not take effect in Blender 5.2 headless Workbench (tested
  `use_scene_world_render`, `background_type='WORLD'` — background stays
  (58,58,58); EEVEE produces no output in this headless environment, EGL
  errors). This matches the established demo pipeline's earlier output
  (v371-adri frames from the previous job are the same dark grey). A
  bright-background textured re-render is OWED as a follow-up, not faked here.
- v370 shots s01/s02/s03 show almost no visible movement (mean consecutive
  diff 0.04–0.07 Adri, 0.18–0.49 Kiriko): the source shots are 0.6–1.2 s
  near-static mirror selfies, so the retargeted motion is correspondingly
  tiny. That is faithful to the source, not a render failure — but do not
  present those three as lively motion.
- Adri moves visibly less than Kiriko on the same source clips (mean
  consecutive diff roughly 0.5–1.1 Adri vs 1.7–2.6 Kiriko). The motion is real
  on both (every consecutive frame pair differs), but the amplitude gap is a
  pipeline-quality flag: an Adri retarget-amplitude check against Kiriko is
  owed before these Adri clips are used as finished deliverables.
- Kiriko bone-direction sign check: still owed (was owed before this job).
  These Kiriko retargets used the established 2D-plane proxy pipeline; the
  sign check has not been done in this job.
- Face retarget for v361/v364/v373 (face/upper-body crops) is a separate
  pipeline and is owed, not claimed here.

## Files

- Baked GLBs: this folder (`v*-retarget.glb`, 36 files incl. the v371 Kiriko duplicate).
- Demo videos: `demos/*-demo.mp4` (35 files) + 12 frames each in `demos/<stem>/`.
- Logs: `retarget-361-375-log.json` (60 entries + 2 chunked part entries), `driver-chunk1.log`,
  `driver-chunk2.log`, `v375_adri_retry.log`, `v375_adri_chunked.sh` + log,
  `demo_361_375.py` + `demos/demo_log.json`.
- Staging on disk only. Nothing landed or pushed in this job.
