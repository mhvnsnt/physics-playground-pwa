# Index reconciliation — append 454–463 (2026-11-05, everything-owed sweep)

Master index: `~/workspace/mocap-library/MASTER-INDEX.json`
Before: 408 entries — 265 tracked, 143 failed.
After: **418 entries — 271 tracked, 147 failed** (recomputed from the full entry list in JSON, not pasted over a newer total).
Backup: `MASTER-INDEX.json.bak-2026-11-05-reconcile-454-463`, `MASTER-INDEX.md.bak-2026-11-05-reconcile-454-463`.
Script: `~/workspace/everything-owed/reconcile_454_463.py` (plus a one-line body_params repair; see below).

## Appended — 10 entries
- TRACKED (6): 454 (pool walk), 455 (kitchen lip-sync), 456 (gym group), 457 (Angel Fernandez), 459 (lawn mowing), 462 (brown bodysuit pose).
- FAILED (4): 458 (reel 2160721151498542, Cannot parse data), 460 (reel 1151587437405513, Cannot parse data / connection errors), 461 (reel 1709689324159984, Cannot parse data), 463 (X bedras status 2118032735096787387, api.x.com hangs).

## Verification done at append time
- No video number or reel ID already present (asserted before append; zero dup video numbers after).
- Every TRACKED mp4 SHA-256 + size verified on disk at append time.
- Track counts recomputed from the current CSVs on disk (not copied blind from the INDEX-UPDATE files): 454 pose 542/547 (was 535/547 in the batch file — lock-on fix improved it; face still 106/547, first-30 face 0/30 is genuine: face not trackable that far away, recorded as not-visible, not filled in). Other videos' counts matched their batch files.
- Repair: the first pass of the script wrote body_params as "0/N" (it counted a `detected` column that body_params CSVs do not have). Fixed in place: body_params restored to "N rows" for all six tracked videos, verified by reload.

## Deliberately NOT appended
- Folders 376–389: second numbering of the same 15 reels as 361–375 (see RECONCILIATION-376plus-NOTE.md). The everything-owed sweep's videos fragment initially flagged 378/380/382/383/384/386/387/388 as "unindexed" — that flag is WRONG; they are intentional dedupes. Corrected in MASTER-OWED.json.
- No repo push made by this job (local reconciliation only). MD readable tables NOT regenerated — JSON counts are authoritative; only the MD totals line was updated.
