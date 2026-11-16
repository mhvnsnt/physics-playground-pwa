# CANONICAL NOTE — which Top-100 ranking in this directory is canonical

Written 2026-11-05 as part of the fix-up (video44 dropped, video133 backfilled).
This file states which ranking is canonical and why. It does not change any
ranking file.

## Canonical: `TOP100-RANKING.md` + `top100.json` (the Top-100 All-Round Method spec)

- **Score** = mean of pose%, face%, hands% from the `detected` column only
  (full-frame CSV counts; a CSV's row total is never a detection count).
- **Face-specialists excluded** from the all-round pool by their own REPORT
  text (head-and-shoulders / extreme close-up / pose rows are extrapolation,
  not usable body data) — 23 folders.
- **Creator cap:** at most 4 per KNOWN creator; `unknown` is uncapped (a
  stated limitation — 69/100 clips are creator-unknown).
- **One folder per canonical reel** in the 100 (higher score kept; the other
  is duplicate-dropped and backfilled).
- **Tie-break:** score desc, total frames desc, folder name asc.
- **Universe:** 315 folder units + 82 loose top-level stems; 170 scored
  folders; 147-clip all-round pool; 100 ranked.
- Fix-up 2026-11-05 applied here: video44 (rank 36) dropped as a
  byte-identical duplicate of video173 (SHA-256 `25d35c55…`), backfilled
  with video133 (rank 101 under this spec — next eligible pool clip after
  raw 145; raw 146, score 3.07%) at rank 36. video128 is NOT the backfill:
  it is rank 64 in this list (raw 101 != rank 101).

## NOT canonical: `TOP100.md` + `TOP100.json` (+ `build_top100.py`, `ranked.json`)

A different ranking built by a parallel pass, kept in this directory for
reference. **Do not overwrite it, do not delete it.** It differs from the
canonical spec in four ways (recorded in the ranking MD's divergence note):

1. It adds a gap bonus (+0.02 per rare catalog entry, max +0.06) on top of
   the mean — the canonical SCORE is the mean only.
2. It ranks the 82 loose clips from face-mocap sampled summaries — the
   canonical pass treats sampled rates as not comparable to full-frame
   detected counts and excludes them as UNKNOWN.
3. Its face-only rule is pose < 0.20 and face >= 0.50, which yields an EMPTY
   specialists list, so it keeps head-and-shoulders clips (e.g. video213,
   video332) in the all-round 100 — the canonical pass excludes them
   because their own REPORTs say the pose rows are extrapolation / not
   usable body data.
4. It caps owner-unrecorded at 8 — the canonical pass leaves `unknown`
   uncapped and reports the 69/100 figure.

The two rankings agree at the top of the list where the rules coincide
(video301 / video151 at the top). Any work that cites "the Top 100" means
the canonical `TOP100-RANKING.md` / `top100.json` unless it names the
sibling files explicitly.
