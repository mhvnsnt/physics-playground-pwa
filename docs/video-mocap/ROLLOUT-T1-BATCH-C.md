# ROLLOUT T1 — Batch C (FAIL 6 + MARGINAL 3)

Re-run through the rebuilt v3 pipeline + 60 Hz viewer + watched consecutive
sheets. Bar NOT lowered. Nothing delivered to Jay, nothing pushed to the repo,
no Blender used.

- Clips: 159, 47, 146, 35, 119, 134 (FAIL queue) + 139, 136, 217 (MARGINAL queue)
- Command (per clip, from `~/workspace/video-mocap`):
  `LD_LIBRARY_PATH=~/workspace/video-mocap/lib venv/bin/python mocap_pipeline.py <dir> --only clean,recover,regions,overlay,gate`
- Old derived outputs archived to `<clip>/t1_old/` (old overlay mp4, regions CSV + summary).
  Raw CSVs NOT moved; clean stage made its own `.pre-v2` backups.
- Segments: bare `segments.json` generated with `make_segments.py` (ffmpeg scene
  gt(scene,0.35)) for 159, 47, 146, 35, 119, 134, 139, 136. 217 kept its existing
  bare segments.json (script skipped it). No absurd cut counts; no `--threshold 0.5`
  re-run needed. Numbered `vNNN_segments.json` files NOT used (bogus cuts).
- 217 used `v217_*` CSVs only; the unprefixed `vpose.csv` etc. ignored.
- Viewer: `viewer.py analyze <overlay> --pose-csv vNNN_pose.csv --face-csv
  vNNN_face_mesh.csv --bone-list current --sheets`, merged into `vNNN_gate_v2.json`
  under `"viewer"` (T0 pattern). Sheets: 15 consecutive frames each, whole video.
- Run log: `batch-c-run.log` (+ `batch-c-run2.sh`/`batch-c-run2.log` for the resume),
  viewer log `batch-c-viewer.log`, viewer outputs + sheets in `batch-c-viewer/vNNN_viewer/`.

## Result summary

| Clip | Gate | Viewer | Both pass? |
|---|---|---|---|
| 159 | PASS | PASS | YES |
| 047 | FAIL (ok-rate 0.115) | PASS | no |
| 146 | FAIL (ok-rate 0.383) | PASS | no |
| 035 | FAIL (ok-rate 0.382) | FAIL (bone cv) | no |
| 119 | FAIL (ok-rate 0.323) | PASS | no |
| 134 | FAIL (ok-rate 0.415) | PASS | no |
| 139 | PASS | FAIL (bone cv 0.503) | no |
| 136 | FAIL (ok-rate 0.444) | PASS | no |
| 217 | FAIL (ok-rate 0.551) | PASS | no |

**1 of 9 passes both gate and viewer (159). 2 gate-PASS (159, 139), 7 gate-FAIL —
all 7 on pose ok-rate only.** Every clip: 0 teleports remaining, worst body median
≤ 9.2, flicker ≤ 0.045 (gate bar 0.05). Cleavage 0 on all 9 (≥ 3 px rule).

## Per clip

### 159 — GATE PASS, VIEWER PASS (fully passes)
- Gate: PASS, ok-rate 0.676 (overall 0.637), worst r_foot 6.8 (n=235, p95 14.9),
  teleports 0 remaining (raw 1,739), flicker 0.042 r_ankle, face 8/555,
  cleavage 0, breast 0, hip 105. Per-segment: single segment PASS (0.676).
  First second pose 30/30, face 0/30.
- Viewer: PASS, worst median 6.8 r_foot (n=235), flicker total 375 (worst r_ankle
  23 toggles, limit 27), chest CSV 0 (pixel 74 — Hough longest-green-segment,
  informational only, arm/leg bones), face zigzag CSV 0 (pixel 0), bone cv max
  0.397, teleports 0, frames decoded 555/555.
- Watched Y: sheet_000 f0–14 — skeleton sits on her, stable frame to frame, no
  chest line, no zigzag; sheet_036 f540–554 — camera spinning/dropping, no person
  in shot, nothing drawn (correct).

### 047 — GATE FAIL (ok-rate), VIEWER PASS
- Gate: FAIL `['pose ok-rate 0.115 < 0.60']`, ok-rate 0.115, worst l_eye_out 5.4
  (n=78 — note: a pose face landmark, not a body joint; see observations),
  teleports 0 (raw 1,977), flicker 0.013 nose, face 1/939, hands 450/939,
  regions all 0. Per-segment: single segment FAIL. First second pose 15/30.
- Viewer: PASS, worst median 5.4 l_thumb (n=33), flicker total 190 (worst nose 12),
  chest CSV 0 (pixel 0), zigzag CSV 0, bone cv max 0.26, teleports 0, 939/939.
- Watched Y: sheet_000 f0–14 + sheet_031 f465–479 — back-view bent-over twerk,
  NO skeleton drawn in either window. Honest absence, not a wrong skeleton:
  the tracker holds almost nothing on this pose.

### 146 — GATE FAIL (ok-rate), VIEWER PASS
- Gate: FAIL `['pose ok-rate 0.383 < 0.60']`, ok-rate 0.383, worst l_ankle 6.4
  (n=19, p95 17.6), teleports 0 (raw 6,091), flicker 0.012 r_thumb,
  face 106/1,223, cleavage 0, hip 53, buttock 53. Per-segment: [0,343] PASS
  (0.709, worst 6.4); [344,1222] FAIL (0.03 — pose lost after the cut).
  First second pose 30/30, face 30/30.
- Viewer: PASS, worst median 6.4 l_ankle (n=19), flicker total 200 (worst r_thumb
  14), chest CSV 0 (pixel 56), zigzag CSV 0, bone cv max 0.322, teleports 0,
  1,223/1,223.
- Watched Y: sheet_000 f0–14 — TWO women side by side (pipeline is single-person);
  face mesh + leg bones on the LEFT woman only, stable on her. Sheet_024 f360–374
  (just after cut 344) — extreme eye close-up, nothing drawn. Explains the
  segment split: seg 2 has no body visible at all.

### 035 — GATE FAIL (ok-rate), VIEWER FAIL (bone stability)
- Gate: FAIL `['pose ok-rate 0.382 < 0.60']`, ok-rate 0.382, worst l_heel 4.0
  (n=94, p95 12.0), teleports 0 (raw 6,243), flicker 0.027 nose, face 70/1,240,
  cleavage 0, hip 93. Per-segment: only [104,203] PASS (0.841); [0,47] FAIL 0.556,
  [48,103] FAIL 0.162, [204,255] FAIL 0.0, [256,451] FAIL 0.427, [452,901] FAIL
  0.116, [902,1239] FAIL 0.33. First second pose 30/30, face 21/30.
- Viewer: FAIL — bone stability: l_elbow-l_wrist cv 0.665, r_shoulder-r_elbow
  0.814, r_elbow-r_wrist 0.832, r_shoulder-r_hip 1.073, l_hip-r_hip 1.014,
  r_heel-r_foot 0.518. Worst median 4.0 l_heel (n=94), flicker total 536 (worst
  nose 29), chest CSV 0 (pixel 12), zigzag CSV 0, bone cv max 1.073, teleports 0,
  1,240/1,240.
- Watched Y: sheet_000 f0–14 — face close-up, tongue out; face mesh sits on her
  face and follows her turn well; one stray short green bone in the last tile.
  Sheet_031 f465–479 — back-view twerk, NOTHING drawn in any of the 15 frames
  (seg 452–901 ok-rate 0.116). The viewer bone-cv FAIL matches the sparse,
  stretching arm/hip joints across segments.

### 119 — GATE FAIL (ok-rate), VIEWER PASS
- Gate: FAIL `['pose ok-rate 0.323 < 0.60']`, ok-rate 0.323, worst r_heel 4.8
  (n=11, p95 6.7), teleports 0 (raw 1,810), flicker 0.037 l_eye_out, face 0/300,
  hands 0/300, regions all 0. First second pose 0/30, face 0/30.
- Viewer: PASS, worst median 4.8 r_heel (n=11), flicker total 89 (worst l_eye_out
  11), chest CSV 0 (pixel 0), zigzag CSV 0, bone cv max 0.29, teleports 0, 300/300.
- Watched Y: sheet_000 f0–14 — pumpkin head + pumpkin-painted buttocks, back view,
  NOTHING drawn. Sheet_010 f150–164 — nothing except a tiny red dot / short green
  tick popping on her upper back ~f157–164 (a lone joint blip). Skeleton
  essentially absent; face 0/300 because the head is a pumpkin.

### 134 — GATE FAIL (ok-rate), VIEWER PASS
- Gate: FAIL `['pose ok-rate 0.415 < 0.60']`, ok-rate 0.415, worst l_heel 5.1
  (n=136, p95 16.8), teleports 0 (raw 506), flicker 0.009 r_heel, face 89/1,617,
  cleavage 0, hip 14. Pose detected only 232/1,617. Per-segment: [0,1075] FAIL
  0.435; [1076,1517] FAIL 0.342; [1518,1565] and [1566,1616] PASS with ok-rate
  None / 0 in-frame joints — empty segments pass vacuously (see observations).
  First second pose 30/30, face 30/30.
- Viewer: PASS, worst median 5.1 l_heel (n=136), flicker total 196 (worst r_heel
  14), chest CSV 0 (pixel 0), zigzag CSV 0, bone cv max 0.396, teleports 0,
  1,617/1,617.
- Watched Y: sheet_000 f0–14 — screen-recorded Blender tutorial (giant wireframe
  Pikachu + small man at a keyboard); face mesh sits on the small man's face,
  stable; Pikachu untouched. Sheet_072 f1080–1094 (after cut 1076) — Blender
  cloth-physics UI, no person, nothing drawn. Most of this clip has no full
  person in shot, which is the ok-rate story.

### 139 — GATE PASS, VIEWER FAIL (bone stability)
- Gate: PASS, ok-rate 0.808 (overall 0.633), worst r_foot 6.0 (n=229, p95 24.5),
  teleports 0 (raw 6,376), flicker 0.02 l_knee, face 3,347/3,715, hands 3,240,
  cleavage 0, breast 2,311, hip 2,639, mons 689. Per-segment: [0,2422] PASS
  0.855; [2423,2769] PASS 0.841; [2770,3129] FAIL (ok-rate 0.697 but worst
  r_wrist 25.1 > 15); [3130,3714] PASS 0.653. First second pose 30/30, face 30/30.
- Viewer: FAIL — bone stability: r_elbow-r_wrist length cv 0.503 (mean 182.8 px,
  min 99.1, max 478.7; bar 0.5, just over). Worst median 6.0 r_foot (n=229),
  flicker total 1,113 (worst l_knee 72 toggles, limit 185), chest CSV 0 (pixel
  2,310 — Hough longest-green-segment, informational only: the long torso/hip/arm
  bones trip it, not a chest line), zigzag CSV 0 (pixel 29), bone cv max 0.503,
  teleports 0, 3,715/3,715.
- Watched Y: sheet_000 f0–14 — full-body skeleton on her, stable, no chest line,
  no zigzag. Sheet_186 f2790–2804 (inside the failing segment) — pregnancy-test
  close-up, face mesh on her face behind her hand, NO arm bones drawn in this
  window; the seg-3 wrist FAIL is a meter fact from elsewhere in the segment,
  not visible in this window. Overall gate PASS does not stand alone: the clip
  is NOT done until the viewer bone FAIL is resolved.

### 136 — GATE FAIL (ok-rate), VIEWER PASS
- Gate: FAIL `['pose ok-rate 0.444 < 0.60']`, ok-rate 0.444, worst l_heel 9.2
  (n=18, p95 13.2), teleports 0 (raw 1,461), flicker 0.041 l_thumb, face
  223/223, hands 135/223, regions all 0. Per-segment: single segment FAIL.
  First second pose 30/30, face 30/30.
- Viewer: PASS, worst median 13.4 r_foot (n=9 — small-sample median the gate
  does NOT decide on), flicker total 67 (worst l_thumb 9), chest CSV 0 (pixel 0),
  zigzag CSV 0, bone cv max 0.025, teleports 0, 223/223.
- Watched Y: sheet_000 f0–14 — lying on bed, face to camera; face mesh stable
  on her face all 15 frames; small green arm bone on the pillow from ~f3.
  Sheet_007 f105–119 — face mesh stable, no body bones (lying down, body
  occluded). Face is solid; the body is mostly absent, which is the ok-rate story.

### 217 — GATE FAIL (ok-rate), VIEWER PASS
- Gate: FAIL `['pose ok-rate 0.551 < 0.60']`, ok-rate 0.551, worst l_eye_in 7.8
  (n=160 — note: a pose face landmark, not a body joint; see observations),
  teleports 0 (raw 1,097), flicker 0.045 r_shoulder, face 173/178, hands 118/178,
  cleavage 0, breast 43, hip 70. Per-segment: single segment FAIL.
  First second pose 26/30, face 30/30.
- Viewer: PASS, worst median 14.5 l_index (n=79 — a finger tip; the viewer meter
  still lacks the gate's finger-tip exclusion, same known gap as 498),
  flicker total 110 (worst r_shoulder 8), chest CSV 0 (pixel 69), zigzag CSV 0,
  bone cv max 0.101, teleports 0, 178/178.
- Watched Y: sheet_000 f0–14 — arched-back couch pose, only sparse red dots.
  Sheet_006 f90–104 — full skeleton present but the TORSO BOX IS MISPLACED on the
  arched pose: stable frame to frame (not jumping), but the shoulder–hip box
  cuts across her midriff instead of sitting on her arched torso; hip line sits
  too low/forward. Face mesh dots are on her face; hand dots on her hand at her
  hip. Failure mode here is misplacement, not just sparsity.

## Incidents / deviations (all in the log, none hidden)

1. **First driver died at the 139 start.** The nohup'd driver (`/tmp/batch_c_run.sh`,
   pid 6937) vanished after finishing 134 (~02:07); `/tmp/batch_c_run.sh` itself was
   gone (tmp cleaned). No 139 output was produced by that attempt except a
   truncated `v139_h264.mp4` (2.3 MB). Resumed with a driver stored in the workspace
   (`batch-c-run2.sh`, setsid + nohup) for 139/136/217 — completed cleanly.
2. **Truncated h264 copy stalled 139.** `ensure_h264` reuses an existing
   `v139_h264.mp4` without a validity check, so the rerun hung reading the truncated
   file ("moov atom not found", process running but no progress). Killed it, deleted
   the truncated copy, relaunched; the pipeline re-transcoded (3,715 frames verified)
   and ran normally. No knobs changed; this was recovery from a killed-run artifact.
3. **/tmp full during viewer runs.** `/tmp` is a 512 MB tmpfs, filled by many
   batches' viewer outputs. The first viewer pass failed to write `viewer_report.json`
   for 047/146/035/119 (0-byte files, no gate, no sheets). Killed it, re-ran the
   viewer for the 8 remaining clips with out-dirs under
   `~/workspace/video-mocap/batch-c-viewer/vNNN_viewer/` (159's complete /tmp output
   copied there). All 9 viewer outputs now exist there. The task's `/tmp/vNNN_viewer`
   paths were not usable as written because the shared tmpfs was full.
4. **159's sheets were short and were rebuilt.** The /tmp viewer run left 20 sheets
   for 555 frames (should be 37); rebuilt with `viewer.py sheets` — now 37,
   f0000–f0540. All other clips' sheet counts check out (ceil(frames/15)).
   The 159 viewer gate/report (555/555 decoded) were unaffected.
5. **Gate worst-joint pick includes pose face landmarks.** On 047 the gate's worst
   median is `l_eye_out` (5.4) and on 217 `l_eye_in` (7.8) — both pose face
   landmarks, not body joints. Values pass (≤ 15) so no verdict changes, but the
   meter's "body joints only" wording and the worst-joint pick disagree; the
   coordinator may want the gate to exclude landmarks 0–10 from the worst pick.
6. **Empty segments pass vacuously.** On 134, segments [1518,1565] and [1566,1616]
   have ok-rate None / 0 in-frame joints and verdict PASS. A segment with no
   in-frame joints arguably should not PASS; flagging, not changing.
7. **Viewer still lacks the gate's sample floor + finger-tip exclusion** (known from
   498): 136 viewer worst is r_foot 13.4 over n=9; 217 viewer worst is l_index
   14.5 (finger tip). Neither affects the gate verdicts.

## Files

- Report: `~/workspace/video-mocap/ROLLOUT-T1-BATCH-C.md` (this file)
- Gates (viewer merged under `"viewer"`): `video{159,047,146,035,119,134,139,136,217}/vNNN_gate_v2.json`
- Overlays: `video{...}/vNNN_overlay_v2.mp4`
- Viewer outputs + 15-frame sheets: `~/workspace/video-mocap/batch-c-viewer/vNNN_viewer/`
- Old outputs: `video{...}/t1_old/`
- Merge script: `~/workspace/video-mocap/batch-c-merge-viewer.py`
- Logs: `batch-c-run.log`, `batch-c-run2.log`, `batch-c-viewer.log`
