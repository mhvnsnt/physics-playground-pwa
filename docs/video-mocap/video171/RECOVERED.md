# Video 171 — RECOVERED via FDown browser download (mocap + study done)

- Share link (verbatim): https://www.facebook.com/share/r/19xtmrf6ns/
- Canonical reel: https://www.facebook.com/reel/3245392315646869/
- Owner/caption: unknown (FDown gave duration/quality only; nothing invented).
- File: `v171.mp4` — 2,195,338 B, H.264, 720×1174, 30 fps, 15.671 s, 468 tracked rows,
  SHA-256 `e10d3e38af5ccbeca0d5096d878765e4ae2a05def4d32bd9642b4fb75553626e`.
- Recovery: FDown.vn's public link box, parent agent's browser job — no login,
  no private-video tool. This mocap job did NOT re-download the file.

## Original yt-dlp failure (preserved verbatim from FAILED.md)

- Error (verbatim, all three forms): `[facebook] 3245392315646869: Cannot parse data`
  - Form 1 (share): https://www.facebook.com/share/r/19xtmrf6ns/ — FAILED
  - Form 2 (canonical reel): https://www.facebook.com/reel/3245392315646869 — FAILED
  - Form 3 (mobile watch): https://m.facebook.com/watch/?v=3245392315646869 — FAILED
- Date of failure: 2026-11-04. Index note at failure time: the master index on
  disk still read 152 videos, while sibling jobs held folders 153–170 in
  progress and unindexed; entry 171 was NOT appended then, to avoid clobbering
  sibling index writes or creating a gapped list.

## Mocap + study (2026-11-04, this job)

- Tracks (468 rows each, 30 fps): pose 229/468, face mesh 45/468, blendshapes
  45/468 (no tongue column), eyes/lips 45/468, hands 132/468 (23 two-hand,
  109 one-hand), body params 468 rows, selfie mask 399/468.
- Content: TWO-PART COMPILATION, not one subject. Part 1 (~frames 0–305):
  woman outdoors, rear close-up, bent over, thong, red car behind. Part 2
  (~frames 310–467): man in construction gear (orange hard hat, hi-vis vest,
  sunglasses) dancing/gesturing to camera. Full study in REPORT.md.
- No poke, press, or dent appears — do not use for belly-poke parameters.
- No retarget claimed. No cm measurements. No ARKit/Rokoko claims.

## Index change STILL NEEDED (not applied by this job — read before counting)

The master index was deliberately NOT written by this job: sibling jobs hold
folders 153–170 and were actively writing the index during this run (at check
time the JSON held FAILED entries for 163–167 and 172–173, and 171 was ABSENT;
the MD totals line was stale). Applying an index write from this job could
have clobbered a sibling's entries.

Exact entry to add at the next index reconciliation (same shape as the
sibling FAILED entries, with status flipped):

- video: 171
- share_url: https://www.facebook.com/share/r/19xtmrf6ns/
- canonical_url: https://www.facebook.com/reel/3245392315646869/
- owner: null (unknown, not invented)
- caption: null
- status: TRACKED (recovered via FDown browser download, mocap done 2026-11-04)
- download_error: `[facebook] 3245392315646869: Cannot parse data` (original
  yt-dlp failure, preserved)
- recovered_via: FDown.vn public link box (parent browser job, no login,
  no private-video tool)
- file: v171.mp4, 2,195,338 B, H.264, 720×1174, 30 fps, 15.671 s,
  SHA-256 e10d3e38af5ccbeca0d5096d878765e4ae2a05def4d32bd9642b4fb75553626e
- tracks: pose 229/468, face 45/468, hands 132/468, body params 468 rows

Until that reconciliation runs, index totals must be recomputed from the
folders on disk, not from the totals line. Adding this one entry to the
159-entry JSON as it stood at check time (104 TRACKED, 55 FAILED) would give
160 entries, 105 TRACKED, 55 FAILED — but that arithmetic is only valid if
no sibling has added entries since; re-assert before writing.
