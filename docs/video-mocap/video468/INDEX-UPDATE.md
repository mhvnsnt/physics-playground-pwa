# INDEX-UPDATE — video 468 (TRACKED)

Do NOT edit MASTER-INDEX.json directly. Merge this entry via the index reconciliation process.

```json
{
  "video": 468,
  "share_url": "https://www.facebook.com/share/r/1KTZJZbdCY/",
  "canonical_url": "https://www.facebook.com/reel/2636828996760065/",
  "owner": "Ryoya",
  "caption": "A Simple Chest Workout to Make Your Chest Bigger‼️",
  "status": "TRACKED",
  "download_error": null,
  "motion_type_derived": "walk_chest_workout",
  "mp4": "v468.mp4",
  "retarget_clips": []
}
```

- Reel ID 2636828996760065. Share code 1KTZJZbdCY. Duplicate check: 0 matches for share code and reel ID.
- File: v468.mp4, 7,227,629 B, AV1 1080x1920, 30 fps, 23.567 s, 707 frames, SHA-256 0515068dbf0826515fc285314dcd00dc5274e8ae5f59653576869fc218e49f50.
- Tracking source: v468_h264.mp4 (H.264 working copy, 707 frames verified equal; original AV1 retained).
- Coverage: pose 706/707, face 581/707, hands 595/707 (193 one-hand, 402 two-hand), seg 707/707.
- TWO-PART video, 10 segments (cuts at f112, 156, 209, 262, 450, 517, 535, 608, 625): f0–208 FEMALE stairs + pool-side walk/pose (tiger-print dress); f209–706 MALE (Ryoya) chest workout — tank-top talk/pout, marker chest diagram, resistance-band sets 15x3 upper / 20x3 middle / 30x3 bottom.
- Lock-on: face FLAGGED 0/30 opening → backward warm-start re-track (seed f60): face_before 0, face_after 0 — NOT recovered, genuinely not visible (she is far away on the stairs in f0–29); terminal FLAG-RETRACKED. Hands 27→30/30 recovered; pose PASS 30/30. Originals kept as *.pre-lockon.
- Face peaks (TRUE frame numbers): mouthPucker 0.8268 @f218 (male pout), mouthSmileRight 0.9469 @f162 / mouthSmileLeft 0.9453 @f156 (female pool walk), jawOpen 0.4651 @f626, browInnerUp 0.6069 @f263.
- Body regions: v468_body_regions.csv + summary JSON (per-segment summaries, ids 0–9). View front 706/707. Chest/breast region 706/707 — in the six male segments this is a shirtless man's chest (chest-region proxy), NOT female breast motion. Hips 624/707, mons 498/707 (clothed silhouette proxy). Buttocks 0/707 NOT VISIBLE, cleavage 0/707 module flag never fired. ZERO oscillation bursts in all 10 segments.
- Overlay: overlays/v468_overlay.mp4 (707f, 1080x1920, 30 fps, 23.567 s, ffprobe-verified) + 6 stills (f0, 156, 218, 263, 450, 626). Stills f218 and f156 viewed — face mesh and pose skeleton track correctly on both subjects.
- Full record: video468_motion_notes.json, segments.json, REPORT.md, v468_lockon_report.json, maxima468_true.json.
- NOTES FOR PARENT: (1) csv_counts maxima-frame bug confirmed again on 468 — reported pucker "f96" was really f218, jawOpen "f500" was really f626, browDown "f0" was really f121; all corrected to true frames in stats468.json + maxima468_true.json. Earlier batches' peak frames may be wrong wherever face detection was sparse. (2) scene_cuts helper records the showinfo counter n:, not the source frame — its [1..7] output is meaningless; true cuts are pts_time x 30 fps in segments.json. (3) body_regions seg_of() needs an 'id' field per segment to split per-segment summaries — without it all frames collapse to segment 0; ids 0–9 added to segments.json and the run repeated, per-segment summaries now correct.
