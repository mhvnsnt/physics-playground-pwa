# Index update needed for video 250 (NOT applied by this job — race guard)

The master index was NOT written by this job because the Miss Anjela batch job
is actively writing it (index mtime was 2026-11-04 22:44 while this job ran,
and this job collided with that batch at numbers 185, 186, and 192 — those
sibling claims were restored from their FAILED.md evidence).

Entry to add at the next reconciliation, recomputed from folders on disk:
- Video 250, share https://www.facebook.com/share/r/1EJ1kxDdQw/,
  canonical https://www.facebook.com/reel/1453891306717644/,
  owner "Melissa Coleman", status TRACKED, file v250.mp4 (1,069,580 B,
  VP9, 720x1280, 30 fps, 10.833 s, 325 frames,
  SHA-256 070c8f51a8aa88ba6a42814d3e4c14254d8025b2b1b7c809ed50507cf2b16633),
  tracks pose 325/325, face mesh 325/325, blendshapes 325/325,
  eyes/lips 325/325, hands 1/325, body params 325 rows.
- Do NOT add 185/186/192 entries for this job — those numbers belong to the
  Miss Anjela batch (reels 1622987725565977, 1504236776095530,
  1873236180755017, all FAILED at last check).
