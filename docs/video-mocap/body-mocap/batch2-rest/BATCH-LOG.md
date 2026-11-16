# Body-mocap backfill — Batch 2 log

Spec: `BODY-CHANNELS-SPEC.md` v1.0 (`~/workspace/body-mocap/`). Driver:
`~/workspace/body-mocap/batch2-rest/run_batch2.py` (copy of the Batch 1 driver,
not edited in place). Machine-readable log: `batch2_log.jsonl`. Index entries:
`index_update_entries.json` (91 entries — owner/share/canonical verified
against MASTER-INDEX, see §6). SHA inventory: `SHA-INVENTORY.json`.

Batch 2 = every other TRACKED video with an mp4 on disk (rest of Group A):
91 videos, numeric ascending. Staged only — nothing pushed, nothing landed.

## Result

- **DONE 91 / 91, ERROR 0, SKIPPED 0.** `BATCH2 DRIVER FINISHED` marker present.
- **395,012 body-region rows = 395,012 mp4 frames, zero row-count mismatches.**
  Every queue video has `vNNN_body_regions.csv` + `vNNN_body_regions_summary.json`
  + `vNNN_body_regions_overlay.mp4` (all 91 overlays live in the video dir root,
  not in `overlays/`).
- **Pose-detected rows: 57,618 / 395,012 (14.6%).** The low share is real, not a
  bug: the long Stars-v2 / Acts videos (408–445) were only ever mocap-tracked in
  a short window (typically ~250–300 frames); the body driver writes one row per
  mp4 frame and records `pose_detected=0` outside the tracked window. Nothing
  was filled in.
- Sizes: CSVs 30,300,506 B; summaries 181,404 B; overlays 7,354,298,296 B
  (~7.35 GB — stay on disk, never go to git).

## Runs — six VM-restart deaths, zero driver faults

The driver died 6 times across the batch and was relaunched 6 times; every
relaunch resumed cleanly at the next queued video, no work lost.

| Run | Window (UTC) | Done after | Killed by |
|---|---|---|---|
| 1 | 2026-11-05 16:20 → ~17:35 | 40 (316) | silent; cause never proven (uptime not checked) |
| 2 | ~17:57 → ~19:17 | 67 (407) | silent; cause never proven |
| 3 | ~19:58 → ~21:32 | 70 (428) | **VM restart ~22:04** (uptime 6 min) |
| 4 | ~22:11 → ~23:49 | 72 (431) | **VM restart ~23:57** (uptime 0 min) |
| 5 | ~00:04 → ~02:02 | 78 (437) | **VM restart ~02:05** (uptime 0 min) |
| 6 | ~02:13 → ~04:01 | 85 (444) | **VM restart ~04:02** (uptime 0 min) |
| 7 | ~04:15 → 04:30 | **91 (462) — FINISHED** | — (no restart during this run) |

Deaths 3–6 are proven VM restarts; deaths 1–2 are very likely the same
(the VM restarted at least 6 times on 2026-11-05/06). Zero errors in the log
across all runs. The driver is not the problem; the machine rebooting
underneath it is. Monitor agents each time verified with the self-excluding
`pgrep -af '[r]un_batch2.py'` (plain `pgrep -f run_batch2` matches the check
shell itself and gave false "alive" readings once — do not use it).

Note: the first monitor's "63,304 frames" estimate (from stale pose-CSV row
counts) was wrong. Actual Batch 2 total is 395,012 frames — videos 408/409/
428–445 are far longer than the estimate assumed.

## Lock-on (first-second check)

Rule: pose + face frames 0–29 vs clip average; drop >3 frames = re-track
opening warm-start (backward VIDEO from the stable f60 pose); bad lock =
shoulder width <50% of median of detected neighbours; never fill
genuinely-not-visible frames. Originals kept as `*.csv.pre-lockon`.

- **20 opening retracks ran in Batch 2** (backward-video, frames 0–29).
  17 are flagged `retracked: true` in `batch2_log.jsonl` with a
  `lockon_after_retrack` block; 3 more (320, 432, 445) are evidenced by
  `vNNN_lockon_report.json` files written during Batch 2 — each time the
  driver died (VM restart) after writing the report but before the video's
  DONE line, and on relaunch the opening was already fixed so the flag
  stayed false.
- **Retracked (17, JSONL-flagged):** 158, 162, 170, 233, 251, 259, 268, 325,
  336, 401, 407, 428, 431, 433, 434, 437, 441.
- **Retracked (3, report-only):** 320, 432, 445.
- **Outcomes after retrack (pose opening /30):** 16 PASS; **428 FLAG-RETRACKED
  (opening still 0/30 — the subject is not in frame in the first second;
  clip pose is 3,405/3,695, so the body is tracked later, never filled)**;
  433 PASS at 12/30 (tracked window is only 56 frames); 431 PASS at 22/30;
  325 PASS at 26/30. **445's retrack fixed the FACE lock (3 → 30/30) and
  hands (8 → 28/30) in the first second** — a real improvement the JSONL
  flag misses. 320/432 changed nothing (pose 30 → 30, face 0 → 0 — face
  genuinely not visible in the opening second).
- 71 videos passed the first-second check with no retrack (no report file —
  the driver only writes one when a retrack runs).
- Index entries carry `"lockon": null` for all 91 — the driver never populates
  that field; the lock-on record lives in `batch2_log.jsonl`
  (`lockon_after_retrack`) and the per-video `vNNN_lockon_report.json` files
  (20 on disk). Do not read the index `lockon` field as "no check ran".

## AV1 fallback (H.264 re-encodes)

16 videos had AV1 primaries unreadable in this OpenCV build and fell back to
the H.264 re-encode with equal frame counts (the `[av1] Missing Sequence
Header` stderr noise is the expected probe of the primary before falling
back): 143, 147, 149, 156, 157, 158, 162, 170, 211, 213, 214, 215, 216, 330,
332, 355.

## Channel coverage (of 57,618 pose-detected rows)

- breast position/width (`breast_visible`): 44,870 rows (77.9%). Zero in
  120, 158, 330, 332, 373, 444.
- hip position/width (`hip_visible`): 37,626 (65.3%).
- mons position/width (`mons_visible`): 31,840 (55.3%).
- cleavage (`cleavage_visible` / `cleavage_gap_px`): 253 rows (0.4%) — only a
  handful of videos show a measurable cleavage gap; the rest is honestly
  not-visible (clothed / angle), never filled.
- buttocks (`buttock_visible`): 83 rows (0.1%) — nearly every clip is
  front-facing; rear-view buttock channels exist almost nowhere in this
  batch. Not-visible recorded, never filled.
- **GAP — `shoulder_width_pose_norm` and `hip_width_pose_norm`: 0 rows in all
  91 videos (and 0 in Batch 1 spot-checks 301/151).** Root cause, proven in
  `body_regions.py` lines 203–204: the driver copies those two fields from
  the pose CSV, but the pose tracker never writes those columns — so they
  are always empty. The values are computable in-driver from the shoulder/
  hip landmarks it already reads (it computes `sh_w`/`hip_w` for the view
  classifier and throws them away). **Spec v1.1 candidate:** compute and
  store them in `body_regions.py` instead of copying; then backfill Batches
  1+2. Per-region px widths (`breast_L_w_px`, `hip_L_w_px`, …) ARE populated
  and unaffected.
- Summary JSONs on disk carry `video/method/fps/frames/segments` with per-
  segment oscillation stats (amp_norm, freq_hz, bursts, peak displacement)
  — e.g. v462: breast amp_norm 0.0083 @ 1.35 Hz, peak displacement frame 221.
  The `"channels": {}` in the JSONL's embedded summary is a logging artifact
  (the driver embeds an empty channels dict); the real channel data is in
  the CSV columns and the summary `segments`. Do not read the JSONL
  `"channels": {}` as empty data.

## Diagnoses

- **Video 120 — EMPTY channels, correctly.** Pose 0/211, face 0/211, hands
  0/211 (see `video120/REPORT.md`: woman from behind, pumpkin-head covering,
  thong + body paint, pink floral backdrop; back view + covered head defeats
  the pose tracker entirely — same subject in v119 read 150/300). Only
  silhouette segmentation fires (211/211 rows) but with no pose anchors all
  widths are null. The body-regions CSV is all-empty, honestly. **Re-track
  check owed is ANSWERED for the same-model route: re-running the same pose
  model will fail the same way. Only a different pose model/approach could
  recover it — not a repeat run.**
- **Videos 408–445 — window-only coverage.** Body channels exist only inside
  each video's previously-tracked window (e.g. 433: 56 pose rows of 19,109
  frames; 434: 250 of 25,925; 441: 294 of 36,266; 444: 257 of 49,930). The
  rest of each long mp4 is `pose_detected=0`. To get full-length body
  channels for these, the full videos would need full-length mocap tracking
  first (a Batch 3 / tracking job, not a backfill fix).
- **Video 143 (face close-up) — out-of-frame landmarks recorded.** `hip_cy`
  reaches 1.88 (below frame bottom) on a face close-up where the pose
  tracker extrapolates hips it cannot see. The overlay correctly draws no
  bands there, but the CSV rows carry the extrapolated values. **Downstream
  retarget use must filter landmark coords to [0,1];** close-up face clips
  (143, 147, …) carry body channels derived from edge-of-frame landmarks —
  treat with care. Same caveat likely applies to other close-ups; not
  re-measured batch-wide here.
- **Pose-source normalisation:** 14 videos had nonstandard tracker names
  (`vpose.csv` / `vface_mesh.csv`); the driver copied them to the standard
  `vNNN_pose.csv` / `vNNN_face_mesh.csv` names (original tracker pose, NOT
  re-tracked): 211, 213, 214, 215, 216, 328, 330, 332, 361, 364, 370, 373,
  407, 409.

## Overlay spot-checks (viewed frames, 2026-11-06)

- **v462 f90:** CORRECT — green chest band with breast L/R dots on the
  chest, blue hip band with hip dots, magenta mons band with mons dot;
  `view=front`. Bands sit on the right anatomy.
- **v143 f90:** CORRECT — face close-up, no bands/dots drawn, `view=front`.
  (Row f90 has `breast_visible=0`; the driver does not draw bands without
  band geometry.)
- **v433 f90:** CORRECT — outside the tracked window, `view=unknown`, no
  bands/dots drawn, nothing falsely overlaid.

## Index enrichment (audit fix)

34 of the 91 `index_update_entries.json` entries had `owner/share_url/
canonical_url = null` — the driver's `load_master()` breaks on MASTER-INDEX's
null-video entry (index 350, FAILED Miss Anjela reel 955226590476760) and
falls back to the stale `inventory.json` (407 entries, predates videos
454–463). The audit enriched all 34 from MASTER-INDEX and verified **all 91
entries now match MASTER-INDEX owner/share/canonical exactly** (including
the 5 newest: 455 SexyBaka Cosplays, 456 Chimocurves, 457 AngelFerrnandezz,
459 Twinadime, 462 Neenahbtch). Where MASTER-INDEX itself has owner `''`
(31 entries) or `None` (328, 330, 332) or canonical `''` (e.g. 154), the
null/empty was copied faithfully — genuinely unknown in the master, not
invented. MASTER-INDEX itself was never edited.

## What is owed for Batch 3

- **82 TRACKED videos with no mp4 on disk** (271 TRACKED − 189 with mp4) —
  cannot be backfilled; owed: re-locate the video file or re-download (no
  guessed URLs, no dead-form retries). FAILED stay FAILED.
- **Spec v1.1:** compute `shoulder_width_pose_norm` / `hip_width_pose_norm`
  in-driver from landmarks; backfill Batches 1+2 for those two columns.
- **Full-length tracking for 408–445** if full-length body channels are
  wanted (see Diagnoses above).
- **Video 120:** only a different pose model/approach could recover it.
- **Landing:** Batch 2 text files (CSV + summary JSON per video) are staged
  for `docs/mocap-library/`; pushes need Jay's card tap. Raw video bytes and
  the 7.35 GB of overlays stay off git.
- **MASTER-INDEX null-video entry (index 350)** still breaks the driver's
  `load_master()` — fix the entry (or the driver's loader) before Batch 3
  so owner fields populate on the first pass.
