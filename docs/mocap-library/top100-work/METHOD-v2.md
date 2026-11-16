# Top-100 All-Round Method — v2 note (2026-11-05)

The standing method is [METHOD.md](METHOD.md) (Jay, 2026-11-04 ~23:21).
v2 re-runs that method on the live index. **The method did not change.
What changed is the library, the files on disk, and three handling rules
the new library forced.** This note records exactly those.

## What changed and why

### 1. Library grew: 376 → 418 entries (271 tracked, 147 failed)
- Recomputed from `MASTER-INDEX.json` at run time (418 entries — 271
  TRACKED, 147 FAILED). v1 ranked on 376 — 241 tracked, 135 failed.
- New tracked entries: 30 (videos 397–401, 407–409, 428–429, 431–445,
  454–457, 459, 462). New failed entries: 12 (390–396, 430, 458, 460,
  461, 463). The 376+ reconciliation added Pornhub + XVideos public-free
  entries; the 454–463 reconciliation added 6 tracked Facebook clips.
- If the index changes again, re-run before quoting ranks. The count
  ranked on is stated in TOP100-v2.md and TOP100-v2.json.

### 2. Pornhub / XVideos excerpts are ranked but labelled, never equated
- The new entries are mostly **20–60 s excerpts / segments** of longer
  sources (e.g. 397 is a 75 s window of a 588 s source; 433–445 are
  20 s segments), NOT full clips. They are ranked by the same score —
  the method has no separate lane — but every table marks them
  `PH excerpt` / `XV segment`, and the summary says plainly that a
  20 s segment's coverage is not comparable to a full clip without
  saying so. Frame count is shown beside every score, as the standing
  honesty rule already requires.
- 7 of them reached the v2 top 100 (397 #11, 437 #25, 401 #43, 399 #71,
  400 #82, 428 #83, 432 #86). 437 is the sharpest case: rank 25 on a
  250-frame segment — coverage alone, no claim about the full source.

### 3. One file, two track runs: 407 excluded, 433 ranked
- `v407.mp4` (Pornhub gaping) and `v433.mp4` (XVideos fisting) are
  byte-identical (same size, same SHA-256
  923de6935924709cbdf190e91160d3b3cddc9b0f8386d083404a85d76dd6bce2,
  verified in RECONCILIATION-376plus-NOTE.md) — two different track
  runs on different parts of one file. 433 is the surviving renumbered
  number, so **407 is excluded from the ranking pool** and 433 is ranked
  (mean 0.062 — it does not reach the top 100). One file never ranks
  twice. Recorded in ranked-v2.json (`dup_file_excluded`, `dup_file_note`).

### 4. Duplicate-numbered folders 376–389 never rank
- Folders 376–389 are a second numbering of the same 15 links as
  361–375 (reel-ID verified). They were never appended to the index,
  so the scan never sees them. Video 386 is the same reel as 372;
  the canonical 372 is ranked, never 386 as a separate video.

### 5. Motion-notes counts can go stale after a lock-on re-track
- New failure found while scanning: some `*_motion_notes.json`
  `track_counts` hold **pre-lock-on** values while the current CSVs on
  disk hold the re-tracked values (e.g. 433 pose 44/300 in motion-notes
  vs 56/300 in the current `v433_pose.csv`; 434 face 140/250 vs 147/250,
  hands 31/250 vs 33/250; 407 pose 1145 vs 1175). The v2 scanner was
  patched to parse the new `"44/300"` string form of counts, and the
  three stale rows were **recomputed from the current CSVs** and tagged
  `RECOMPUTED from current CSV (motion-notes held pre-lock-on counts)`
  in scan_coverage-v2.csv. The current CSV is authoritative; a
  motion-notes count is never copied unchecked when a newer CSV exists.
- The same lock-on pass changed 14 older videos' rates after v1
  (6, 29, 51, 57, 98, 153, 158, 161, 162, 172, 233, 259, 325, 341 —
  all carry `.pre-lockon` files). v2 measures the current files; v1
  numbers were correct for the files as they were then. The per-video
  deltas are listed in TOP100-v2.md ("What moved vs v1").

### 6. Retarget-note wording (no model-order change)
- Retarget notes still say Adri first / original Kiriko fit + blockers,
  per the standing method. No top-15 retarget set is picked in v2 —
  the pick is Jay's. The v1 Qhala note (153 rank 40, 052 uncapped 53)
  is superseded by the v2 figures (153 rank 44, 052 uncapped-by-mean 59);
  Qhala is parked while Pond takes her place in the focus order, per
  Jay 2026-11-05 ~21:28 — the notes are data, not a pick.

## What did NOT change
- Score = mean(pose, face, hands) + gap bonus (max +0.06), same rare-entry
  list, same COVERAGE maxima, same catalog mapping (rank_videos_v2.py
  is rank_videos.py plus the 407 exclusion only).
- Cap 4 per recorded owner, 8 for owner-unrecorded (flagged), PRTY DEPT.
  capped at 4 and flagged (known-corrupted canonicals, pending audit).
- Face-only definition (pose < 0.20 and face >= 0.50): still EMPTY (0
  clips). Face-strong list (face >= 0.90, top 20) published instead.
- 10 study angles per clip (pose, face, eyes, lips, hands, body params,
  silhouette, rhythm, jiggle proxy, segments); rhythm still not computed,
  never guessed. Gap-fill against the faces catalog + acts catalog
  (~/workspace/mature-faces-actions/).
- Sourcing stays a research list from public creator posts only — no
  paywall / sign-in / age-gate bypass, no leak/repost sites, NO downloads
  in this job. Nothing pushed anywhere; staged only.

## Reproducibility (v2 files, all in ~/workspace/top100-work/)
- `scan_coverage_v2.py` → `scan_coverage-v2.csv` (271 tracked scanned,
  all with all three rates; 105 motion-notes+CSV, 82 face-mocap sampled,
  47 CSV, 37 motion-notes only; 0 unverified, 0 index-only)
- `rank_videos_v2.py` → `ranked-v2.json`
- `angles_v2.py` → angles + retarget notes + face-strong list in ranked-v2.json
- `build_top100_v2.py` → `TOP100-v2.md` + `TOP100-v2.json`
- v1 files untouched: TOP100.md, TOP100.json, ranked.json, METHOD.md,
  SOURCING-CANDIDATES.md, TOP100-RANKING/STUDY/RESEARCH files.
