# mdown test log — 2026-11-04

All tests on already-tracked public files only. No tracked video was
re-downloaded for testing; no private content was touched.

## download.py

- `sites` (2026-11-04): 1,754 extractors. Named families present:
  youtube (21 name hits incl. `youtube`, `youtube:clip`), tiktok (8
  incl. `TikTok`), facebook (5 incl. `facebook`, `facebook:reel`),
  instagram (5 incl. `Instagram`), twitter (6 incl. `twitter`),
  reddit (1: `Reddit`). Honest limit: some upstream sub-extractors are
  marked CURRENTLY BROKEN by yt-dlp itself (TikTok sound/tag/live
  variants, Instagram user) — reported, not hidden.
- `info` on video 138's reel (https://www.facebook.com/reel/1763472528203376):
  resolves to m.facebook.com/watch/?v=1763472528203376, qualities
  available [1080p] only — what the source actually offers, not invented
  lower qualities. No download performed.
- `probe` + `verify` on video 138's file: hash matches the Part A record
  (d8f043f2…e855890), duration/resolution match.
- `bulk` error path (from v2, same code): bogus reel id 0000000000000000
  → HTTP 404, FAILED logged, no file claimed. Bulk success path shares
  the tested `do_download` code path; first real bulk run should be
  observed and its log checked before bulk is called proven.

## watch.py (eyes + 60 Hz chain)

- `--reuse` on video 138's already-tracked files (2026-11-04): 783
  viewing frames extracted at source 30 fps; `fps60_claim: false`
  (correct — a 30 fps source cannot become 60 fps by extraction; 60
  would only duplicate); motion-notes JSON counts match the tracking
  run exactly: pose 783/783, face 0/783, blendshapes 0/783,
  eyes/lips 0/783, hands 783/783, body_params 783/783.
- One counting bug found by this test and fixed: body_params CSVs carry
  `pose_detected`, not `detected` — watch.py now counts that column for
  body_params (783, not 0).
- Not yet proven on a fresh 60 fps source: the fps>=60 branch
  (`fps60_claim: true`, extract at 60) awaits a real 60 fps clip before
  it is claimed proven. Supporting evidence for the extraction step:
  the deep-research job's synthetic 60 fps test (5 s, exactly 300 PNGs).

## What is still owed

- A real multi-site download test (one public clip per family) — not run
  yet, because the task forbids re-downloading tracked videos and no
  fresh public test links were supplied. Until then, site coverage is
  proven at the extractor level, not at the download level, for
  YouTube/TikTok/Instagram/Twitter/Reddit. Facebook download itself is
  proven by Part A (videos 138–141 downloaded via the same yt-dlp path).
- A live `watch.py` (full track, not `--reuse`) run through the mdown
  copy of track.py — the per-video trackers used for Part A are the same
  code, but the mdown copy's end-to-end run should be observed once.
