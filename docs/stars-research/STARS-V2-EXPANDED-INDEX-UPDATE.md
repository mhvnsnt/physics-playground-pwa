# STARS-V2-EXPANDED — Index Update (finish pass, 2026-11-05)

Reconciliation file for the Stars v2 expansion finish pass. It records
what changed, what was found on disk, and what is still owed — so the
main index (`STARS-V2-EXPANDED.md`, `CLIPS-V2-LANES.md`,
`CLIPS-HORIZONTAL.md`) can be updated without re-reading the track logs.

Rules for this file: dedup keys only (Pornhub viewkeys, XVideos page
IDs). No full URLs, no porn video links, no uploader names, no titles
naming people, no performer attribution for a random tube clip.

## 1. Per-clip status table

| Clip | Lane / category | Status | Coverage (rows / pose / face / hands) | Overlay |
|---|---|---|---|---|
| 407 | v2 gaping (2A) | EXCERPT-TRACKED (60 s @127.4 s) | 1799 / 1145 / 1 / 1291 | `video407/overlays/v407_overlay.mp4` |
| 408 | v2 squirting (3-1) | EXCERPT-TRACKED (60 s @125 s) | 1711 / 1472 / 5 / 995 | `video408/overlays/v408_overlay.mp4` |
| 409 | v2 watersports (4-3) | EXCERPT-TRACKED (60 s @94.5 s) | 1802 / 1679 / 1304 / 353 | `video409/overlays/v409_overlay.mp4` |
| 428 | Acts-25 lane 4 gaping | TRACKED (full, 123.2 s) | 3695 / 3405 / 1900 / 1524 | `video428/overlays/v428_overlay.mp4` |
| 429 | Acts-25 lane 4 gaping | WINDOW-TRACKED (360.0–433.4 s) | 2202 / 2041 / 32 / 459 | `video429/overlays/v429_overlay.mp4` |
| 430 | (replacement slot) | NOT TRACKED — download failed, no file | — | — |
| 431 | Acts-25 lane 4 gaping | WINDOW-TRACKED (15.0–120.1 s) | 3150 / 2008 / 385 / 1332 | `video431/overlays/v431_overlay.mp4` |
| 432 | Acts-25 lane 4 gaping | WINDOW-TRACKED (15.0–120.0 s) | 3150 / 2973 / 978 / 1843 | `video432/overlays/v432_overlay.mp4` |
| 433 | fisting | SEGMENT-TRACKED (300–320 s) | 300 / 44 / 0 / 0 | `video433/overlays/v433_overlay.mp4` |
| 434 | deepthroat | SEGMENT-TRACKED (200–220 s) | 250 / 250 / 140 / 31 | `video434/overlays/v434_overlay.mp4` |
| 435 | creampie | SEGMENT-TRACKED (340–360 s) | 250 / 250 / 0 / 45 | `video435/overlays/v435_overlay.mp4` |
| 436 | bukkake | SEGMENT-TRACKED (210–230 s) | 300 / 225 / 0 / 39 | `video436/overlays/v436_overlay.mp4` |
| 437 | rimming | SEGMENT-TRACKED (370–390 s) | 250 / 242 / 199 / 217 | `video437/overlays/v437_overlay.mp4` |
| 438 | pegging | SEGMENT-TRACKED (540–560 s) | 250 / 250 / 0 / 160 | `video438/overlays/v438_overlay.mp4` |
| 439 | prostate-play | SEGMENT-TRACKED (5–25 s) | 300 / 298 / 8 / 185 | `video439/overlays/v439_overlay.mp4` |
| 440 | sounding | SEGMENT-TRACKED (200–220 s) | 300 / 87 / 0 / 300 | `video440/overlays/v440_overlay.mp4` |
| 441 | bondage | SEGMENT-TRACKED (600–620 s) | 300 / 294 / 66 / 275 | `video441/overlays/v441_overlay.mp4` |
| 442 | impact-play | SEGMENT-TRACKED (565–585 s) | 285 / 283 / 0 / 246 | `video442/overlays/v442_overlay.mp4` |
| 443 | feet | SEGMENT-TRACKED (120–140 s) | 250 / 250 / 132 / 193 | `video443/overlays/v443_overlay.mp4` |
| 444 | lactation | SEGMENT-TRACKED (160–180 s) | 300 / 257 / 108 / 236 | `video444/overlays/v444_overlay.mp4` |
| 445 | pregnant | SEGMENT-TRACKED (300–320 s) | 250 / 250 / 60 / 60 | `video445/overlays/v445_overlay.mp4` |
| 397 | Acts-25 lane 2 (sucking/oral) | EXCLUDED — different job, already tracked elsewhere | — | — |
| 410–427 | (reserved) | EMPTY — folders contain only CLAIM.txt | — | — |
| 446–453 | (reserved) | EMPTY — folders contain only CLAIM.txt | — | — |

All paths are under `~/workspace/video-mocap/`. "Rows" is the CSV row
count (face/hands counts are rows with a detection, not frames).
Horizontal segments were sampled every 2nd frame (15 fps sampling);
v2 excerpts and lane-4 windows were tracked every frame (30 fps).

## 2. Dedup keys (no full URLs)

- 407: Pornhub viewkey `6625b094ec412`. 408: `6ab18221a900a`.
  409: `6a36b29b9c335`.
- 428: `6754b41548543`. 429: `6655b74aa52b0`. 431: `6529cffdd2a65`.
  432: `65c3a36c60f52`.
- 433: XVideos page ID `oltilec0d02`. 434: `opvekdo01d7`.
  435: `upuadbb16e7`. 436: `ooudulha58e`. 437: `omdpffcea41`.
  438: `oommfdp25d0`. 439: `omviehe128e`. 440: `kdbhufo6ef7`.
  441: `kfeiacdbc8e`. 442: `omhuede3bc6`. 443: `ouapvub25f1`.
  444: `oltpolb7d55`. 445: `kfofcvoac70`.

## 3. Cataloguing facts found on disk (record, do not re-download)

- **407 / 433 are the same video.** `video433/v433.mp4` is
  byte-identical to the v2 407 source: same SHA-256
  `923de6935924709cbdf190e91160d3b3cddc9b0f8386d083404a85d76dd6bce2`,
  same 64,202,052 bytes, same 637 s duration. The same video is
  filed under two lanes with different tracked segments (407 excerpt
  127.4–187.4 s; 433 segment 300–320 s). The full `v407.mp4` file is
  ABSENT on disk (the summary claims 64,202,052 bytes); only the
  excerpt `v407-excerpt.mp4` survives. Whether to recover the full
  407 file from the v433 copy is a parent decision — not taken in
  this pass, and no re-download was done.
- **430 download failed.** No mp4 on disk — only
  `v430_orig_failed.mp4.part` (84 MB) plus a `.ytdl` file. Four
  attempts, provider redirection / title-extraction failures, HTTP
  410/474. Replacement slot owed; nothing to track.
- **397 excluded.** Acts-25 lane 2 (sucking/oral, O-series),
  already tracked separately (75 s window, 6 CSVs, REPORT present).
  Not part of this expansion job.
- **428–432 are Acts-25 lane 4 (gaping), not horizontal-worker
  clips.** The brief lumped them in, but on-disk CLAIM.txt files,
  `lane4_sourcing.md`, and `~/workspace/acts-25-work/lane4_finish.py`
  prove lane-4 ownership. They were tracked in this finish job and
  are reported in `CLIPS-V2-LANES.md` under lane 4.
- **410–427 and 446–453 are reserved numbers.** Folders exist and
  contain only `CLAIM.txt` — no clips, nothing tracked.

## 4. Incidents and repairs (so the next pass does not re-litigate them)

- **407 summary clobber + repair.** `clips-v2-lanes-track.py`
  `save_summary(rows)` merges stale in-memory rows over fresh file
  contents, so saving 408's entry clobbered 407's TRACKED entry
  back to PREPPED. Repaired from `video407_motion_notes.json`.
  Final summary: 407 TRACKED, 408 TRACKED (peaks [0,1,3,855]),
  409 TRACKED (peaks [47,166,573,901]).
- **409 driver crash + recovery.** The first driver run crashed in
  `DRV.extract_frames` — an ffmpeg single-frame extract for check
  frame 1782 timed out after 120 s under heavy VM load
  (`TimeoutExpired`, `fb-batch-361-375-driver.py` line 36). The
  CSVs survived; a rerun (`clips-v2-lanes-track409c.log`, PID 19376)
  reused them and completed: REPORT + overlay + summary TRACKED.
- **445 segment added.** `hz_segments.json` had 20 s segment starts
  for 433–444 but none for 445. Added start 300.0 s ("bedroom
  cowgirl, face visible at check frames 4–5 (305–367 s); outdoor
  opening frames 0–2 excluded, later reclined/rear frames
  excluded"). Check frames are 9 evenly spaced at duration×f/10
  (f=1..9); 445 duration 611 s, so check_4 ≈ 305.5 s,
  check_5 ≈ 366.6 s — verified by viewing the contact sheet.
- **432 window defined.** Video432 had no window defined ("queued
  after 431" in the lane-4 docs). Defined from viewed samples:
  frames 450–3600 (15.0–120.0 s), kitchen standing rear view, face
  3/4 visible, hand + plug framing; the position change to floor
  kneeling at ~300 s is a segment boundary and is excluded. Wrote
  `video432/window.json` and built `video432/track432_win.py` from
  `video431/track431_win.py` (sed 431→432); model files copied into
  video432.
- **442 tail gap.** The 442 segment tracker read 569 of 600 raw
  frames, so the segment has 285 sampled rows, not 300 — the last
  ~1 s / 15 sampled rows are missing at the tail. Recorded in
  `CLIPS-HORIZONTAL.md` and in §C3 of the expanded doc; the segment
  is otherwise complete and usable.
- **431/432 overlays + REPORTs.** At the end of the tracking pass
  the sibling `lane4_overlay.py` run (PID 22336) had finished 428
  and 429 but not 431/432, and the sibling process was no longer
  alive at final check. The finish worker ran `lane4_overlay.py`
  for 431 (frames 450–3600, stills 917, 2225, 3090, 3433) and 432
  (frames 450–3600, stills 897, 1010, 2341, 3467) itself —
  `video431/lane4_overlay_431.log` and
  `video432/lane4_overlay_432.log`. REPORT.md files for 431/432
  were not yet written at final check (sibling finish step) — the
  per-clip coverage and peaks in `CLIPS-V2-LANES.md` are taken
  from the CSVs and the jiggle files, which do exist.
- **Peak-frame convention.** Peaks are reported by the CSV `frame`
  column (first occurrence of the max). An earlier row-index
  computation was wrong for windowed clips (429/431/432) — row
  indices must not be used as frames.
- **Sibling collision.** The sibling worker launched `track428.py`
  + `track429_win.py` at 2026-11-05 06:54:04 (PIDs 2292/2291) and
  `track431_win.py` at 07:23:32 (PID 8898). The finish worker killed
  its duplicate 431 run (PID 9522) and kept the sibling's.
  The sibling also ran `lane4_finish.py` (jiggle files exist for
  428/429/431/432).

## 5. What changed in the expanded doc

- Vertical lanes with a TRACKED segment for the first time: gaping
  held-gap (407 excerpt, 428, 429, 431, 432); squirting 3-1 (408
  excerpt, timing only); watersports 4-3 (409 excerpt, face 72%).
  Still OWED: pulse/vaginal gaping, squirting 3-2/3-3/3-4/3-5,
  watersports 4-1/4-2/4-4/4-5.
- Horizontal categories with a TRACKED segment for the first time:
  13 of 31 (433–445). Six of the 13 have face 0/rows (433, 435,
  436, 438, 440, 442). No performer was verified by any clip.
- Flags preserved exactly: vomiting OWED / no confirmed performer
  (§A5B); triple anal OWED / performer UNCONFIRMED, Candela X
  WEAK, Adriana Chechik stronger list-level candidate still OWED
  (§A10); breath play category-only, no how-to, no clip kind
  (§B11).
- Consolidated OWED list: Part C of `STARS-V2-EXPANDED.md` is the
  only owed list. It merges vertical §15 and horizontal §§34–35
  and updates them with the 16 clips tracked in this pass.

## 6. Files written by this pass

- `~/workspace/stars-research/CLIPS-V2-LANES.md` (16,481 bytes)
- `~/workspace/stars-research/CLIPS-HORIZONTAL.md` (26,371 bytes)
- `~/workspace/stars-research/STARS-V2-EXPANDED.md` (2,075 lines,
  ~121,934 bytes — header + Part A vertical depth + Part B
  horizontal categories + Part C consolidated OWED list + Limits)
- `~/workspace/stars-research/STARS-V2-EXPANDED-INDEX-UPDATE.md`
  (this file)
- Per-clip: `REPORT.md` + `videoNNN_motion_notes.json` + overlay
  video + peak stills under each `~/workspace/video-mocap/videoNNN/`
  folder (431/432 REPORTs pending — see §4).
