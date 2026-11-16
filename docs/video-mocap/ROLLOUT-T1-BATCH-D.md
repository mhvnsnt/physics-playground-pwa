# Rollout T1 — Batch D (MARGINAL clips) — v3 re-run report

**Batch:** D — clips 130, 153, 366, 52, 85, 11, 141, 150, 132 (by rank).
**Pipeline:** mocap v3 (`mocap_pipeline.py --only clean,recover,regions,overlay,gate`), 60 Hz viewer
(`viewer.py analyze --bone-list current`), 15-frame consecutive contact sheets watched frame to frame.
**Date:** 2026-11-07. **Agent:** T1 Batch D. **Nothing delivered to Jay. Nothing pushed to the repo. No Blender.**

## Batch outcome

| Clip | Frames | Gate | Viewer | Done? |
|---|---|---|---|---|
| 130 | 380 | PASS | PASS | YES — gate + viewer pass, watched clean |
| 153 | 1917 | PASS | **FAIL** (bone cv 1.424 l_ankle-l_heel) | NO — viewer fail |
| 366 | 448 | PASS | **FAIL** (bone cv 0.573 r_ankle-r_heel) | NO — viewer fail |
| 052 | 2154 | PASS | **FAIL** (bone cv 0.563 l_heel-l_foot, 0.574 r_ankle-r_heel) | NO — viewer fail |
| 085 | 272 | **FAIL** (flicker r_pinky 0.066) | **FAIL** (flicker fingers + bone cv 0.545) | NO |
| 011 | 275 | **FAIL** (flicker l_elbow 0.051) | **FAIL** (flicker l_elbow 14 vs limit 13) | NO |
| 141 | 2353 | PASS | PASS | **NOT CLEAN — watched fault** (see below) |
| 150 | 373 | PASS | PASS | YES — gate + viewer pass, watched clean* |
| 132 | 512 | **FAIL** (flicker l_foot 0.070) | **FAIL** (flicker l_foot 36 vs limit 25) | NO |

**2 of 9 fully done (130, 150). 3 gate-FAIL, 3 gate-PASS-but-viewer-FAIL, 1 gate+viewer-PASS-but-watched-fault.**
The bar was NOT lowered anywhere. No clip was re-run with different knobs to force a pass.

## Batch-level notes (read first)

1. **VM reboot mid-batch (~02:07 UTC).** The machine rebooted while v052 was in the recover stage
   (after clean). `/tmp` was wiped (batch log + runner script lost). v130/153/366 were already complete
   and their gate + overlay files survived intact. v052 was recovered properly: its raw CSVs were
   restored from the `.pre-v2` backups (copies, backups kept), then re-run end to end; the interrupted
   run's face CSV was verified intact first (2155 lines = 2154 frames + header, all 5 raw CSVs).
   Remaining clips (085, 011, 141, 150, 132) ran after the reboot. Runner script + log were moved to
   persistent paths (`~/workspace/video-mocap/batchD_run.sh`, `batchD_run.log`).
2. **`/tmp` is a 512 MB tmpfs, 100% full.** Other batches' viewer outputs filled it, so the first v130
   viewer run died with `OSError: [Errno 28] No space left on device` writing `viewer_report.json`.
   Deviation (same tool, same flags): viewer `--out-dir` was moved to
   `~/workspace/video-mocap/viewer_tmp/vNNN_viewer` (persistent disk, 60 GB free). Copies also live in
   each clip's `round_t1/` (viewer_gate.json + viewer_report.json + sheets). The 0-byte corrupt report
   was deleted, not kept. Other batches' `/tmp` files were NOT touched.
3. **Viewer bone-cv fails are all foot bones.** 153/366/052/085 fail the viewer on ankle-heel /
   heel-foot length cv 0.545–1.424 (limit 0.5). These are short bones (means 12–43 px), so cv is
   sensitive to small absolute movement — but the fail is the fail under the stated meter, and in
   153 the ankle mark visibly changes shape frame to frame in the watched window. Not re-metered.
4. **Viewer worst medians use the gate's ≥10-jump floor** (same as the 498 round-4 merge). Raw worst
   medians (incl. tiny-sample joints) are named in each gate JSON's viewer note, never dropped.
   Finger tips are measured, never gated, in both meters.
5. **Chest line / face zigzag: CSV 0 on all 9 clips.** Pixel Hough chest counts are corroboration
   only (unreliable on mp4v) and are reported in the gate JSONs; the CSV decision is 0 everywhere.
   The two v3 renderer faults Jay saw on 498 are gone on all 9.
6. **Segments:** bare `segments.json` generated per clip with `make_segments.py` (ffmpeg scene
   detection, threshold 0.35). 130: 2 cuts [120, 249]. 366: 1 cut [394]. 141: 23 cuts
   (median segment ~100 frames, 1 cut per ~102 frames — not absurd, kept). All others: 0 cuts
   (single segment). The numbered `vNNN_segments.json` files were NOT used (bogus, as briefed).
   Old derived outputs (overlay mp4, regions CSV + summary) archived in each clip's `t1_old/`.
   Clip 366's unprefixed `vpose.csv`/`vface_mesh.csv`/`vhands.csv` ignored; `v366_*` used only.

## Per-clip detail

### v130 — 380 f — GATE PASS / VIEWER PASS — DONE
- Gate: ok-rate in-frame **0.893** (overall 0.458), worst body median **4.4 r_wrist (n=62, p95 12.1)**,
  teleports raw 1549 → cleaned **0**, flicker worst **0.024 l_elbow**, face **373/380**, hands 190/380,
  first second pose 30/30 face 30/30. Regions: breast 28, **cleavage 0**, hip 28, buttock 0, mons 0.
  Per-segment: all 3 PASS (0.915 / 0.858 / 0.898).
- Viewer: PASS, 380/380 frames decoded, worst median 4.4 r_wrist, flicker total 126 (worst l_elbow 9),
  chest CSV 0, zigzag CSV 0, bone cv max 0.171 l_elbow-l_wrist, teleports 0.
- Watched Y — sheets `sheet_000_f0000` (f0–14) + `sheet_012_f0180` (f180–194). Face mesh stable on
  her face in both windows, no chest line, no zigzag, no red-dot pops. Hand track appears only when
  her hand is actually visible (f14). Clean.

### v153 — 1917 f — GATE PASS / VIEWER FAIL — NOT DONE
- Gate: ok-rate in-frame **0.748** (overall 0.626), worst body median **5.9 r_foot (n=95, p95 15.6)**,
  teleports raw 2134 → cleaned **0**, flicker worst **0.037 r_knee**, face **1577/1917**, hands 1288/1917,
  first second 30/30. Regions: breast 638, **cleavage 0**, hip 1477, buttock 80, mons 647.
  Per-segment: single segment PASS.
- Viewer: **FAIL — bone stability: l_ankle-l_heel length cv 1.424 (mean 25.4 px, min 4.3, max 105.1)**.
  1917/1917 frames, worst median 6.0 r_pinky (finger tip, measured not gated), flicker total 930
  (worst r_knee 70, under the 0.05 rate), chest CSV 0, zigzag CSV 0, teleports 0.
- Watched Y — `sheet_000_f0000` (f0–14), `sheet_060_f0900` (f900–914), plus targeted foot window
  `sheet_007_f0105` (f105–119, best foot-bone window). Front windows: torso frame + face mesh stable,
  no chest line/zigzag; arms mostly undrawn while visible (sparse arms). **f105–119 (back-view turn):
  the leg line pops on/off and the ankle mark changes shape frame to frame — the viewer bone fault is
  visible in motion.** Gate passes its meters; the viewer fail stands.

### v366 — 448 f — GATE PASS / VIEWER FAIL — NOT DONE
- Gate: ok-rate in-frame **0.636** (overall 0.510), worst body median **7.1 r_knee (n=66, p95 17.6)**,
  teleports raw 1627 → cleaned **0**, flicker worst **0.040 l_hip**, face **365/448**, hands 225/448,
  first second 30/30. Regions: breast 174, **cleavage 0**, hip 186, buttock 0, mons 21.
  Per-segment: both PASS (0.637 / 0.630).
- Viewer: **FAIL — bone stability: r_ankle-r_heel length cv 0.573 (mean 32.1 px, min 8.5, max 58.0)**.
  448/448 frames, worst median 8.0 r_pinky (finger tip), flicker total 218 (worst l_hip 18),
  chest CSV 0, zigzag CSV 0, teleports 0.
- Watched Y — `sheet_000_f0000` (f0–14) + `sheet_023_f0345` (f345–359, best foot-bone window).
  Close-up: face mesh stable, no zigzag/chest line; hand red dots stay on fingers. **f345–359 (squat):
  skeleton very sparse — face mesh absent though her face is visible, foot bits pop on/off near the
  ankle.** Viewer fail stands.

### v052 — 2154 f — GATE PASS / VIEWER FAIL — NOT DONE
- Gate: ok-rate in-frame **0.714** (overall 0.596), worst body median **4.0 r_wrist (n=511, p95 11.6)**,
  teleports raw 3787 → cleaned **0**, flicker worst **0.031 l_knee**, face **1594/2154**, hands 1565/2154,
  first second pose 30/30 face 28/30. Regions: breast 670, **cleavage 0**, hip 933, buttock 107,
  mons 454. Per-segment: single segment PASS.
- Viewer: **FAIL — bone stability: l_heel-l_foot cv 0.563 (mean 43.5 px, min 7.9, max 100.6);
  r_ankle-r_heel cv 0.574 (mean 12.3 px, min 0.5, max 31.2)**. 2154/2154 frames, worst median 5.7
  l_pinky (finger tip), flicker total 1034 (worst l_knee 66, under rate), chest CSV 0, zigzag CSV 0,
  teleports 0.
- Watched Y — `sheet_000_f0000` (f0–14) + `sheet_050_f0750` (f750–764, best foot-bone window).
  **f0–14: face lock-on wobbles — mesh scattered/off-face in f0–3, absent f4–5 in motion blur, stable
  from f6.** f750–764: face mesh stable, shin lines stable frame to frame; the flagged foot-bone cv
  is not visible as jumping in this window (bones are tiny at this scale); arm bones mostly absent
  while her arms are visible. Viewer fail stands.

### v085 — 272 f — GATE FAIL / VIEWER FAIL — NOT DONE
- Gate: **FAIL — flicker: r_pinky ok toggles 0.066 of frame pairs > 0.05.** Ok-rate in-frame **0.829**
  (overall 0.735), worst body median **7.1 l_foot (n=29, p95 12.2)**, teleports raw 168 → cleaned **0**,
  face **142/272**, hands 224/272, first second 30/30. Regions: breast 109, **cleavage 0**, hip 209,
  buttock 88, mons 85. Per-segment: PASS (0.829) — the segment passes its own meters; the clip fails
  on the whole-clip flicker meter.
- Viewer: **FAIL — flicker r_pinky 18 (limit 13), r_index 18, r_thumb 16, l_pinky 14; bone stability
  l_ankle-l_heel cv 0.545 (mean 17.0 px, min 6.9, max 37.3).** 272/272 frames, worst median 7.3
  r_pinky, flicker total 220, chest CSV 0, zigzag CSV 0, teleports 0.
- Watched Y — `sheet_000_f0000` (f0–14) + `sheet_009_f0135` (f135–149, back view). Front window: full
  skeleton stable and on her body, face mesh stable, no chest line/zigzag. **Back window: hip/leg
  frame stable, but the upper-body skeleton pops IN at f143 after 9 frames absent, shoulder dots
  flickering before that — the flicker fail is visible.**

### v011 — 275 f — GATE FAIL / VIEWER FAIL — NOT DONE (marginal)
- Gate: **FAIL — flicker: l_elbow ok toggles 0.051 of frame pairs > 0.05** (0.001 over the bar).
  Ok-rate in-frame **0.628** (overall 0.628), worst body median **3.8 r_heel (n=121, p95 8.5)**,
  teleports raw 694 → cleaned **0**, face **244/275**, hands 275/275, first second pose 30/30
  face 10/30. Regions: breast 16, **cleavage 0**, hip 16, buttock 0, mons 0. Per-segment: PASS.
- Viewer: **FAIL — flicker l_elbow 14 toggles (limit 13, 275 frames).** 275/275 frames, worst median
  3.8 r_heel, flicker total 145, chest CSV 0, zigzag CSV 0, bone cv max 0.407, teleports 0.
- Watched Y — `sheet_000_f0000` (f0–14) + `sheet_009_f0135` (f135–149). Bent-over workout pose;
  skeleton sits on her body and is stable in both windows, face mesh stable where her face is visible,
  no chest line/zigzag. **The left-arm bone pops in at f144 after being absent — the one-toggle-over
  flicker fail, visible.** Marginal fail, reported as a fail; NOT re-run or re-metered.

### v141 — 2353 f — GATE PASS / VIEWER PASS — WATCHED FAULT, NOT CLEAN
- Gate: ok-rate in-frame **0.631** (overall 0.564), worst body median **5.3 l_heel (n=454, p95 18.7)**,
  teleports raw 5195 → cleaned **0**, flicker worst **0.028 r_thumb**, face **1186/2353**,
  hands 1598/2353, first second 30/30. Regions: breast 669, **cleavage 0**, hip 782, buttock 0,
  mons 182.
- **Per-segment: 13 of 24 FAIL, 11 PASS** — the clip-level PASS hides failing segments. Failing
  segments include several with ok-rate 0.0 (no-person montage shots, e.g. f190–264, f680–734,
  f1073–1118, f1235–1239 5-frame segment, f1240–1287, f1288–1339) and weak ones (f600–679: 0.212,
  worst 19.1 r_ear; f1609–1696: 0.089). Segment f1821–1880 has 0 in-frame joints and verdict PASS
  (vacuous pass — gate quirk, flagged not fixed).
- Viewer: PASS, 2353/2353 frames, worst median 5.3 l_heel, flicker total 1035 (worst r_thumb 54),
  chest CSV 0, zigzag CSV 0, bone cv max 0.487 l_heel-l_foot, teleports 0.
- Watched Y — `sheet_000_f0000` (f0–14) + `sheet_082_f1230` (f1230–1244, spans the 5-frame segment
  and the cut at 1235) + full-res `frame_0005.png` check. **FAULT FOUND IN f0–14, confirmed at full
  resolution: the hip→knee→ankle→foot lines are drawn straight down through the counter and INTO the
  foreground glass bowl — knees on the bowl rim, ankles/feet at the bottom of the bowl. Her legs are
  hidden behind the counter; the leg track is hallucinated onto an occluding foreground object, in
  all 15 frames.** Face mesh and arm bones in the window are correctly placed; the second woman at
  the frame edge has no skeleton (single-person mode, per pipeline limits). f1230–1244: montage
  (oven dial / batter bowl / cake pan), no person, correctly no skeleton drawn. **Both meters pass
  but the watched check fails the clip's "skeleton sticks to the person" bar — coordinator to decide
  disposition; I do not override the gate verdict, I flag the fault.**
- Note: v141 is a multi-shot cooking montage (23 scene cuts). The clip-level meters average over
  no-person shots; per-segment verdicts are the honest read.

### v150 — 373 f — GATE PASS / VIEWER PASS — DONE (with a note)
- Gate: ok-rate in-frame **0.690** (overall 0.566), worst body median **13.3 r_foot (n=14, p95 18.0)**
  — just under the 15 bar, on n=14 jumps, face **21/373**, hands 373/373, first second pose 30/30
  face 21/30. Regions: breast 73, **cleavage 0**, hip 73, buttock 0, mons 0. Per-segment: PASS.
- Viewer: PASS, 373/373 frames, worst median 13.3 r_foot, flicker total 160 (worst r_hip 12),
  chest CSV 0, zigzag CSV 0, bone cv max 0.119 l_elbow-l_wrist, teleports 0.
- Watched Y — `sheet_000_f0000` (f0–14) + `sheet_024_f0360` (f360–372, 13 frames). Face mesh locks
  on from ~f3 in the early window and stays on her face; no pops, no chest line/zigzag. **Note:
  face is detected in only 21/373 frames, all f2–22 — the face landmarker loses her for the remaining
  351 frames (she wears a black face mask). The blue dots near her face in the late window are hand
  landmarks (hands holding the phone in front of her face), NOT a face mesh.** Early-window arm bones
  form a wide, stable M across the torso (both arms drawn); elbow placement is uncertain at tile
  scale, so it is noted, not claimed as a fault. Late window: nearly bare skeleton but stable.
- The 13.3 r_foot median is the closest call in the batch (bar 15, n=14); it passes as measured.

### v132 — 512 f — GATE FAIL / VIEWER FAIL — NOT DONE
- Gate: **FAIL — flicker: l_foot ok toggles 0.070 of frame pairs > 0.05.** Ok-rate in-frame **0.727**
  (overall 0.709), worst body median **7.6 l_foot (n=330, p95 17.1)**, teleports raw 790 → cleaned **0**,
  face **0/512** (she is face-down the whole clip — correct, not a miss), hands 407/512,
  first second pose 30/30 face 0/30. Regions: breast 7, **cleavage 0**, hip 19, buttock 0, mons 17.
  Per-segment: PASS (0.727) — segment passes; clip fails on whole-clip flicker.
- Viewer: **FAIL — flicker l_foot 36 toggles (limit 25, 512 frames).** 512/512 frames, worst median
  7.6 l_foot, flicker total 214, chest CSV 0, zigzag CSV 0, bone cv max 0.409, teleports 0.
- Watched Y — `sheet_000_f0000` (f0–14) + `sheet_017_f0255` (f255–269). **f0–14 (on all fours):
  the thigh/leg line pops on/off across the window — the flicker fail is visible.** f255–269 (lying
  prone): almost no skeleton for 13 frames, then bones pop in at f267–268. No face mesh anywhere
  (correct — face down, face 0/512).

## Files (per clip, in the clip dir)

- `vNNN_overlay_v2.mp4`, `vNNN_gate_v2.json` (with merged `"viewer"` key), `vNNN_clean_v2.json`,
  `vNNN_body_regions.csv` + summary, `segments.json` (bare, coordinator's script).
- `round_t1/`: `viewer_gate.json`, `viewer_report.json`, `sheets/` (15-frame consecutive sheets,
  whole clip). Old v2 outputs in `t1_old/`.
- Batch logs: `batchD_run.log`, `batchD_viewer.log`, `batchD_viewer.sh`, `batchD_run.sh`,
  `batchD_merge.py`, `viewer_tmp/` (viewer out-dirs — see /tmp note above).

## Open questions for the coordinator

1. v141: gate + viewer PASS but legs hallucinated onto the foreground bowl in f0–14 (verified at
   full res). Is this a clip FAIL on the watched check, or a re-track / mask-check fix?
2. Viewer bone-cv fails on 153/366/052/085 are all short foot bones (cv 0.545–1.424, limit 0.5).
   Is the 0.5 cv bar right for 12–43 px bones, or is this a meter that needs the same kind of
   floor the jump medians got? I did NOT re-meter; the fails stand as measured.
3. v141's per-segment pattern (13/24 FAIL incl. 0.0 ok-rate no-person montage shots, one vacuous
   PASS on 0 in-frame joints): does the clip-level PASS still mean anything for a montage clip?
4. v011 fails by exactly one flicker toggle (14 vs limit 13). Leave as FAIL, or is there a
   coordinator call to make?
5. v150's face track dies after f22 (21/373) — face mask defeats the landmarker. Face is not a gate
   meter; flagging in case the coordinator wants a face-recovery pass for it.
