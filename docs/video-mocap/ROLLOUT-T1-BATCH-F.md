# ROLLOUT T1 — Batch F (MARGINAL clips) — 2026-11-06/07

Batch agent report to the T1 coordinator. 8 clips, rank order: 218, 374, 30, 31, 163, 57, 33, 42.
Pipeline v3 re-run (`--only clean,recover,regions,overlay,gate`), 60 Hz viewer
(`--bone-list current`), 15-frame consecutive contact sheets watched frame to
frame. No bar lowered anywhere; no clip re-run with different knobs to force a
pass. Nothing delivered to Jay; nothing pushed to the repo; no Blender.

## Tally

| Clip | Gate | Viewer | Watched | Verdict |
|---|---|---|---|---|
| 218 | FAIL (ok-rate 0.594) | PASS | f0–14, f105–119 | MIXED — gate fail, viewer pass |
| 374 | FAIL (flicker l_knee 0.060) | FAIL (flicker + r_heel-r_foot cv 0.784) | f0–14, f135–149 | FAIL / FAIL |
| 030 | PASS [] | FAIL (10 bone-stability, cv ≤ 0.695) | f0–14, f5010–5024, f5445–5459 | MIXED — gate PASS is hollow (8/11 segments FAIL, viewer FAIL) |
| 031 | NOT RUN — pipeline crash (see below) | — | — | NOT RUN |
| 163 | FAIL (ok-rate 0.40) | PASS | f0–14, f810–824 | MIXED — gate fail, thin viewer pass |
| 057 | FAIL (ok-rate 0.583 + flicker l_index 0.051) | FAIL (flicker l_index 13/12) | f0–14, f60–74 | FAIL / FAIL |
| 033 | PASS [] | FAIL (heel–foot cv 0.805 / 0.768) | f0–14, f1140–1154, f2085–2099 | MIXED — gate pass, viewer fail, stretch visible |
| 042 | FAIL (ok-rate 0.37) | FAIL (r_ankle-r_heel cv 0.704) | f0–14, f105–119 | FAIL / FAIL |

Gate PASS 2/7 run (030, 033). Viewer PASS 2/7 (218, 163). **Clean pass on BOTH:
ZERO.** 030 and 033 pass the gate but fail the viewer; 218 and 163 pass the
viewer but fail the gate.

## Per clip

### 218 — gym lat-pulldown, 1588 f, 30 fps, 1 segment
- Gate: **FAIL** `['pose ok-rate 0.594 < 0.60']`. Worst body median l_elbow 6.1
  (n=224). Teleports 0 remaining (raw 4,352). Flicker worst 0.033 (r_ankle).
  Face 62/1588. Regions: breast 0, cleavage 0, hip 15, buttock 15, mons 0.
  Arm-angle both-above-60° longest 4.63 s (NOT alive by that meter — arms
  raised holding the bar; the exercise, not a T-pose). Segment [0,1587] FAIL.
- Viewer: **PASS**. Flicker worst 53 (l_heel), total 1,014. Chest px 17 / csv 0.
  Zigzag px 0 / csv 0. Bone cv max 0.374. Teleports 0. Worst median 9.0
  (l_pinky). Decoded 1588/1588.
- Watched: YES — f0–14 (standing side view): only hand/foot red dots + a short
  foot bone, steady all 15 f. f105–119 (seated pulldown): full skeleton on her
  body, holds steady; the pixel chest flags are the ~86° vertical torso chain,
  a legitimate bone, not a chest line. No zigzag. Face mesh never drawn (face
  turned away — honest).
- Verdict: MIXED.

### 374 — axe throwing, 233 f, 30 fps, 1 segment
- Gate: **FAIL** `['flicker: l_knee ok toggles 0.060 of frame pairs > 0.05']`.
  Ok-rate 0.649. Worst body median r_heel 5.6 (n=43). Teleports 0 (raw 530).
  Flicker worst 0.060 l_knee (l_ankle 0.052 also over). Face 5/233. Regions:
  breast 0, cleavage 0, hip 89, buttock 89, mons 0. Arm-angle both-above-60°
  3.53 s (arms raised with the axe). Segment PASS.
- Viewer: **FAIL** — flicker l_knee 14/11, l_ankle 12/11; bone stability
  r_heel-r_foot cv 0.784 (mean 19.3 px, min 0.8, max 47.8). Chest px 64 /
  csv 0. Zigzag 0/0. Flicker total 169. Bone cv max 0.784. Teleports 0.
  Worst median 6.0 (r_ankle). Decoded 233/233.
- Watched: YES — f0–14: face mesh correct on her face for the first 5 f, then
  honestly gone as she turns away; no body skeleton. f135–149 (back view, axe
  overhead): full skeleton on her body, steady all 15 f; hip–hip bone across
  her lower back is a legitimate hip bone; pixel chest flags are vertical
  torso/leg bones. Foot bones at the frame bottom are small and jittery.
- Verdict: FAIL / FAIL.

### 030 — grocery walk, 7030 f, 30 fps, 11 segments (10 scene cuts)
- Gate: **PASS** `[]` overall — but see segments. Ok-rate 0.70. Worst body
  median r_wrist 2.4 (n=1137). Teleports 0 (raw 9,214). Flicker worst 0.021
  (l_pinky). Face 495/7030. Regions: breast 24, cleavage 0, hip 2053,
  buttock 1214, mons 174. Arm-angle both-above-60° 1.77 s (alive).
  Per-segment: only 3/11 PASS ([0,2797] 0.829, [3058,3519] 0.812);
  8 FAIL — [2798,3057] 0.539, [3520,3723] 0.348, [3724,4812] 0.514,
  [4813,5004] 0.23, [5005,5121] 0.164, [5122,5258] 0.339, [5259,6712] 0.57,
  [6713,6883] 0.373, [6884,7029] 0.0.
- Viewer: **FAIL** — 10 bone-stability fails, whole left leg + hips + torso:
  l_heel-l_foot cv 0.695, r_heel-r_foot 0.667, l_hip-r_hip 0.674,
  l_ankle-l_heel 0.569, l_knee-l_ankle 0.552, l_hip-l_knee 0.544,
  l_elbow-l_wrist 0.545, r_hip-r_knee 0.54, r_knee-r_ankle 0.516,
  l_shoulder-l_hip 0.513. Chest px 837 / csv 0. Zigzag 0/0. Flicker total
  2,899, worst 147 (r_pinky). Bone cv max 0.695. Teleports 0. Worst median
  2.9 (r_pinky). Decoded 7030/7030.
- Watched: YES — f0–14 (back view, cart): only tiny red hand dots, honest.
  f5010–5024 (segment [5005,5121], ok 0.164): **no person in frame at all** —
  just a shelf of dried-date bags; no overlay in any frame, honest emptiness
  (the segment fails on absence, not bad tracking). f5445–5459 (back view,
  produce): full skeleton on her body, but the foot/ankle points visibly shift
  frame to frame and the upper body pops in mid-window — the viewer bone-cv
  fail is visible by eye. Pixel chest flags (up to 1,154 px, −86°) are the
  vertical leg/torso bones, not a chest line.
- Verdict: MIXED — the gate PASS is hollow. NOT a clean pass.

### 031 — NOT RUN (pipeline crash)
- The pipeline crashed in `ensure_h264` before any stage:
  `ValueError: invalid literal for int() with base 10: b'406,'` at
  `mocap_pipeline.py:137`. The probe lambda does
  `int(ffprobe -of csv=p=0 -show_entries stream=nb_frames)`; on v031.mp4
  (29.97 fps h264+aac, 406 frames) ffprobe emits `406,` with a trailing
  comma, while the other clips emit a clean `406`. Reproduced by hand.
- No gate, no overlay, no clean; raw CSVs untouched (0 `_ok` columns).
  Needs a coordinator decision — the probe needs a fix (strip the trailing
  comma / use the default output format). I did not patch the shared
  pipeline.

### 163 — garage bent-over on bars, 837 f, 25 fps, 1 segment
- Gate: **FAIL** `['pose ok-rate 0.4 < 0.60']`. Worst body median r_foot 5.7
  (n=50). Teleports 0 (raw 2,860). Flicker worst 0.036 (r_thumb).
  Face 28/837. Regions all 0. Arm-angle both-above-60° 6.5 s (NOT alive by
  that meter — folded-over pose). Segment FAIL.
- Viewer: **PASS**. Flicker worst 30 (r_thumb), total 449. Chest 0/0.
  Zigzag 0/0. Bone cv max 0.265. Teleports 0. Worst median 5.7 (r_foot).
  Decoded 837/837.
- Watched: YES — f0–14 (bent over, head down): almost nothing drawn — one or
  two red dots, a tiny arm bone in the last 3 f. f810–824 (side, bent over):
  a short arm bone for ~6 f then gone, red dots only. The track barely exists
  in these folded poses — exactly what the 0.40 ok-rate says. Nothing
  misdrawn, because almost nothing is drawn.
- Verdict: MIXED — gate fail, thin viewer pass.

### 057 — She-Hulk cosplay dance, 255 f, 30 fps, 1 segment
- Gate: **FAIL** `['pose ok-rate 0.583 < 0.60', 'flicker: l_index ok toggles
  0.051 of frame pairs > 0.05']`. Worst body median l_knee 3.8 (n=69).
  Teleports 0 (raw 911). Flicker worst 0.051 l_index. Face 207/255.
  Regions: breast 19, cleavage 0, hip 25, buttock 0, mons 8. Arm-angle
  both-above-60° 0.87 s (alive). Segment FAIL.
- Viewer: **FAIL** — flicker l_index 13 toggles (limit 12, 255 frames); one
  toggle over. Chest px 59 / csv 0. Zigzag px 207 / csv 0. Flicker total
  146. Bone cv max 0.099. Teleports 0. Worst median 3.8 (l_knee).
  Decoded 255/255.
- Watched: YES — f0–14: **no overlay at all** in any frame, although she is
  fully visible, facing the camera, dancing. f60–74: face mesh correct and
  stable on her face all 15 f; skeleton pops in at f65 and sits roughly on
  her folded pose. The pixel zigzag 207 is the face mesh itself (CSV 0
  decides — no zigzag by eye). Pixel chest lines are the near-vertical torso
  chains, legitimate bones.
- Verdict: FAIL / FAIL.

### 033 — unicorn onesie, garage, 6182 f, 30 fps, 1 segment
- Gate: **PASS** `[]`. Ok-rate 0.617. Worst body median l_ankle 2.8 (n=387).
  Teleports 0 (raw 1,829). Flicker worst 0.013 (r_pinky). Face 322/6182.
  Regions: breast 10, cleavage 0, hip 205, buttock 133, mons 3. Arm-angle
  both-above-60° 8.93 s (NOT alive by that meter — arms raised/held up in
  much of the clip). Segment PASS.
- Viewer: **FAIL** — bone stability l_heel-l_foot cv 0.805 (mean 49.3 px,
  min 0.2, max 109.1), r_heel-r_foot cv 0.768 (mean 44.3 px, min 0.1,
  max 105.0). Chest px 14 / csv 0. Zigzag 0/0. Flicker total 1,014, worst
  78 (r_pinky). Bone cv max 0.805. Teleports 0. Worst median 2.8 (l_ankle).
  Decoded 6182/6182.
- Watched: YES — f0–14 (front, holding phone): face mesh correct and stable
  all 15 f; no body skeleton. f1140–1154 (back view, walking away): leg bones
  on her legs, but **the foot bones dangle below her feet onto the garage
  floor** in several frames, worst on her raised foot in f1150–1154 — the
  viewer fail visible by eye, same class as Batch E's 32. f2085–2099 (front/
  side, walking to bins): full skeleton on her body, steady; foot bones
  still angle slightly onto the floor. Pixel chest flags (552 px, −89°) are
  the vertical leg bones, not a chest line.
- Verdict: MIXED — gate pass, viewer fail, stretch visible.

### 042 — bedroom twerk, back view, 672 f, 59.98 fps, 1 segment
- Gate: **FAIL** `['pose ok-rate 0.37 < 0.60']`. Worst body median r_knee 3.4
  (n=119). Teleports 0 (raw 1,041). Flicker worst 0.039 (nose).
  Face 2/672. Regions: breast 10, cleavage 0, hip 41, buttock 0, mons 31.
  Arm-angle both-above-60° 0.0 s (alive). Segment FAIL.
- Viewer: **FAIL** — bone stability r_ankle-r_heel cv 0.704 (mean 43.3 px,
  min 13.4, max 159.6). Chest px 8 / csv 0. Zigzag 0/0. Flicker total 566,
  worst 26 (nose). Bone cv max 0.704. Teleports 0. Worst median 3.4
  (r_knee). Decoded 672/672.
- Watched: YES — f0–14: essentially **no overlay at all** (two tiny red foot
  dots in the last 5 f) although she is fully visible and moving. f105–119:
  no overlay for the first 5 f, then the full skeleton pops in at f110 and
  sits on her body and holds for the last 10 f. Pixel chest lines are the
  vertical leg bones, legitimate. No face mesh (back of head — honest).
- Verdict: FAIL / FAIL.

## Pattern notes (batch-wide)

- **Viewer failure is foot bones again** — 374, 030, 033, 042 all fail on
  ankle–heel / heel–foot cv (0.667–0.805), same as Batches B and E. On 033
  and 030 the stretch is visible by eye (bones dangling below the feet onto
  the floor). The v3 second bone pass did not cure it.
- **Gate failure is ok-rate** — 218 (0.594), 163 (0.40), 057 (0.583), 042
  (0.37) — plus flicker on 374 and 057. The ok-rate fails are honest
  sparsity (folded poses, back views, green body paint, out-of-shot
  stretches), not jitter: every clip's worst well-sampled body median is
  ≤ 6.1 px/frame and cleaned teleports are 0 everywhere.
- **No real chest line anywhere.** Every pixel chest flag is a near-vertical
  (80–89°) torso/leg bone; CSV chest is 0 in all 7 clips. No face-zigzag
  CSV anywhere; 057's pixel zigzag 207 is the face mesh itself.
- **Overlay absence in fully-visible windows:** 057 f0–14 (nothing at all),
  042 f0–14 (nothing), 163 (barely anything — folded pose), 030 f5010 (no
  person in frame). The gate ok-rate captures this; the viewer PASS on 163
  is thin for the same reason.
- **Arm-angle "not alive" on 218, 374, 163, 033** is the activity (bar,
  axe, bent-over, arms up), not a T-pose; recorded next to the verdicts,
  not a gate fail reason.
- Cleavage 0 on every clip (≥3 px rule working as designed — no 1–2 px seam
  claims). Breast counts are small where present (030: 24, 057: 19, 033: 10,
  042: 10).
- Dark-gap zoom check: NOT DONE by this pipeline run (stated in every gate
  JSON). No bed/blanket clip in this batch except 042 (bedroom, bed) — no
  zoom check was done here; that stays owed if the coordinator wants it.

## Setup / incidents (for the coordinator)

- **218 was already v2-cleaned** (33 `_ok` columns + `.pre-v2` backups dated
  Nov 5) although the task said the raws were never cleaned. I killed the
  first run mid-218, restored the raws from `.pre-v2` (md5-verified), removed
  the stale `.pre-recovery` files, and re-ran. The 218 gate above is from a
  single clean of true raw.
- **First batch loop died mid-030 clean** (~02:08, no gate/overlay; CSVs
  half-cleaned with `_ok` flags but no clean JSON). Restored 030 raws from
  `.pre-v2` and re-ran to completion. Likely cause: memory pressure (8 GB
  RAM, ~200 MB free, many concurrent batches) and/or `/tmp` filling (below).
  No other batch's work was touched.
- **`/tmp` (512 MB tmpfs) hit 100% full** with other batches' viewer outputs
  (v013, v133, v008, v049, v363, v112, v111, v384, v159, v070 — ~500 MB).
  I did not delete any of it. Viewer out-dirs therefore went to
  `batchF_viewer_out/vNNN_viewer/` in the workspace instead of
  `/tmp/vNNN_viewer` (same files, same merge — Batch E's precedent of a
  durable location over `/tmp`). Batch scripts/logs also live in the
  workspace: `batchF_viewer.sh`, `batchF_sheets.sh`, `batchF_merge_viewer.py`,
  `batchF_viewer.log`, `batchF_sheets.log`.
- **The batchF2 run log lost its tail** (057/033/042 GATE lines never flushed)
  when the loop shell vanished after 042's gate was written (03:13:15). All
  gate JSONs on disk are complete and timestamped in sequence; verdicts
  above are taken from the JSONs, not the log.
- **Segments:** make_segments.py wrote 374 (0 cuts, 233 f), 030 (10 cuts
  [2798, 3058, 3520, 3724, 4813, 5005, 5122, 5259, 6713, 6884], 7030 f —
  sane, median segment ~640 f), 031 (0 cuts, 406 f), 057 (0 cuts, 255 f),
  033 (0 cuts, 6182 f), 042 (0 cuts, 672 f @ 60 fps). 218 and 163 kept their
  existing bare `segments.json` (0 cuts each, script skipped them). The
  numbered `vNNN_segments.json` files were not used. Old outputs archived
  in each clip's `t1_old/` (old overlay mp4 + regions CSV + summary).
- 030's re-run took ~45 min (h264 transcode + face-crop recovery over 7,030
  frames under load); 033 took ~14 min. Total batch wall time ~02:09–03:29.

## Files

- Report: `~/workspace/video-mocap/ROLLOUT-T1-BATCH-F.md` (this file)
- Per clip: `videoNNN/vNNN_gate_v2.json` (with merged `"viewer"` key),
  `videoNNN/vNNN_overlay_v2.mp4`, `videoNNN/sheets_v3/` (15-frame sheets),
  `videoNNN/t1_old/` (archived old outputs)
- Viewer outputs: `batchF_viewer_out/vNNN_viewer/` (viewer_gate.json +
  viewer_report.json); merge helper `batchF_merge_viewer.py`
- 031: no new outputs — crash only, see above.
