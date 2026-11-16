# INDEX-UPDATE — video 469 (TRACKED)

Do NOT edit MASTER-INDEX.json directly. Merge this entry via the index reconciliation process. Supersedes the earlier FAILED entry for 469.

```json
{
  "video": 469,
  "share_url": "https://www.facebook.com/share/r/1E1HV3tG4k/",
  "canonical_url": "https://www.facebook.com/reel/1074282038658042/",
  "owner": null,
  "status": "TRACKED",
  "download_error": null,
  "motion_type_derived": "cooking_beef_stirfry",
  "mp4": "v469.mp4",
  "retarget_clips": []
}
```

- Reel ID 1074282038658042. Share code 1E1HV3tG4k. Duplicate check: 0 matches for share code and reel ID.
- File: v469.mp4, 33,842,673 B, H.264 1080x1920, 30 fps, 59.978 s, 1,799 frames, SHA-256 9f018535656773f7a4b775efa61be95b769805251ab1f437f73c503ea4f5d166. Source: fdownloader.net 1080p render — FDown's "?error=private" verdict on this video was WRONG (same as 464). No private-video tool used.
- Tracking source: v469.mp4 directly (already H.264; no re-encode needed).
- Coverage: pose 1051/1799, face 647/1799, hands 705/1799 (325 one-hand, 380 two-hand), seg 1777/1799.
- FEMALE single-subject cooking reel — beef stir-fry/fajitas: posing with bowl balanced on head, slicing + seasoning raw beef, pan fry, serve over rice, taste-to-camera. On-camera f0–716 + f1737–1798; pan-only close-ups f717–1736. 13 segments (cuts at f131, 191, 270, 311, 595, 623, 717, 929, 1404, 1488, 1534, 1737).
- Lock-on: pose PASS 30/30; face FLAGGED 0/30 opening → backward warm-start re-track (seed f60): face_before 0, face_after 0 — NOT recovered, genuinely not visible (back-to-camera in f0–29); terminal FLAG-RETRACKED. Hands 25→29/30 recovered. Originals kept as *.pre-lockon.
- Face peaks (TRUE frame numbers): mouthPucker 0.7738 @f1755 (final forkful), browInnerUp 0.9607 @f596, jawOpen 0.2285 @f596, eyeBlinkLeft 0.8577 @f672. CheekPuff max 0.0004, noseSneer 0.0 — dead channels.
- Body regions: v469_body_regions.csv + summary JSON (per-segment summaries, ids 0–12). View front 1024, side 27, unknown 748. Breast/hip/mons are CLOTHED proxies (grey sweatshirt + white shorts); mons 836/1799 flagged visible (clothed silhouette proxy). Buttocks 0/1799 NOT VISIBLE, cleavage 6/1799 scattered noise frames. ZERO oscillation bursts in all 13 segments. Pan segments 7–11 carry pose false positives (median shoulder width 0.05–0.10 vs 0.43–0.49 on real-person frames) — NOT claimed as body motion.
- Overlay: overlays/v469_overlay.mp4 (1799f, 1080x1920, 30 fps, 59.978 s, ffprobe-verified) + 6 stills (f65, 160, 450, 596, 1755, 1768). Plus v469_body_regions_overlay.mp4.
- Full record: video469_motion_notes.json, segments.json, REPORT.md, v469_lockon_report.json, maxima469_true.json.
