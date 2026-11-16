# INDEX-UPDATE — batch 465–468 (4 videos: 1 FAILED, 3 TRACKED)

Do NOT edit MASTER-INDEX.json directly. Merge these entries via the index reconciliation process. Per-video INDEX-UPDATE.md files also exist in each video dir. Video 464 is already assigned (FAILED, reel 1240853424749072) and is NOT part of this batch.

```json
[
  {
    "video": 465,
    "share_url": "https://www.facebook.com/share/r/1G7XErDdfD/",
    "canonical_url": "https://www.facebook.com/reel/1390604636498411",
    "owner": null,
    "status": "FAILED",
    "download_error": "Cannot parse data on share + canonical reel + m.facebook forms (yt-dlp 2026.10.26, --no-check-certificates)",
    "motion_type_derived": null,
    "mp4": null,
    "retarget_clips": []
  },
  {
    "video": 466,
    "share_url": "https://www.facebook.com/share/r/17va5joMvj/",
    "canonical_url": "https://www.facebook.com/reel/1805475647901792/",
    "owner": "IamSugar",
    "caption": "Stretch everyday.",
    "status": "TRACKED",
    "download_error": null,
    "motion_type_derived": "floor_stretch",
    "mp4": "v466.mp4",
    "retarget_clips": []
  },
  {
    "video": 467,
    "share_url": "https://www.facebook.com/share/r/1BJBrTZW4H/",
    "canonical_url": "https://www.facebook.com/reel/1865689641073547/",
    "owner": "Christine Thornton",
    "caption": "you a bahd ahh bihh bestie! #mamacookie #fuckdepression",
    "status": "TRACKED",
    "download_error": null,
    "motion_type_derived": "walk_talk_pose",
    "mp4": "v467.mp4",
    "retarget_clips": []
  },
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
]
```

- 465 FAILED: share 1G7XErDdfD, reel 1390604636498411, owner unknown. "Cannot parse data" on all 3 pinned forms. Recovery: FDown via live browser or Jay upload. Records: video465/FAILED.md + INDEX-UPDATE.md.
- 466 TRACKED: reel 1805475647901792, owner IamSugar. v466.mp4 4,696,365 B, AV1 1080x1920, 30 fps, 18.667 s, 560f, SHA-256 dafbf1bc94bcc5efa4d66a148af053da8f2a658bb1c3f3d4902a43650d62c7f5. Floor stretch routine (prone frog → reach → kneeling cobra), side profile. Coverage: pose 560/560, face 0/560 (never detected — side profile, head down/turned away), hands 479/560, seg 560/560. Lock-on PASS both channels. Body regions: buttocks/cleavage/mons NOT VISIBLE; zero oscillation bursts. Overlay: video466/overlays/v466_overlay.mp4 (ffprobe-verified) + 5 stills.
- 467 TRACKED: reel 1865689641073547, owner Christine Thornton. v467.mp4 8,723,687 B, AV1 1440x2560, 30 fps, 13.733 s, 412f, SHA-256 f5f9caf25f01d9fd91b8bff48189a0f6049e0a7b61339d152c331c8a97318d87. Walk-to-camera talking/posing, outdoors. Coverage: pose 381/412, face 360/412 (after lock-on re-track; was 330), hands 93/412, seg 412/412. Lock-on: face FLAGGED 0/30 opening → backward warm-start recovered 0→30/30 opening, 330→360/412 clip; now PASS both channels. Face peaks (TRUE frames): pucker 0.9986 @f82, jawOpen 0.9149 @f73. Body regions: 1 oscillation burst (~2.41 Hz, f84–87); buttocks/cleavage NOT VISIBLE. Overlay: video467/overlays/v467_overlay.mp4 (ffprobe-verified) + 5 stills.
- 468 TRACKED: reel 2636828996760065, owner Ryoya. v468.mp4 7,227,629 B, AV1 1080x1920, 30 fps, 23.567 s, 707f, SHA-256 0515068dbf0826515fc285314dcd00dc5274e8ae5f59653576869fc218e49f50. TWO-PART, 10 segments: f0–208 FEMALE stairs + pool-side walk/pose (tiger-print dress); f209–706 MALE chest workout (tank-top talk/pout, marker chest diagram, resistance-band sets 15x3 upper / 20x3 middle / 30x3 bottom). Coverage: pose 706/707, face 581/707, hands 595/707, seg 707/707. Lock-on: face FLAGGED 0/30 opening → backward warm-start did NOT recover (face_before 0, face_after 0 — genuinely not visible, far away on stairs); terminal FLAG-RETRACKED. Hands 27→30/30 recovered; pose PASS 30/30. Face peaks (TRUE frames): pucker 0.8268 @f218 (male pout), smile 0.9469 @f162, jawOpen 0.4651 @f626. Body regions: chest/breast region 706/707 (male segments = shirtless man's chest proxy, NOT female breast motion); hips 624/707, mons 498/707; buttocks/cleavage 0/707 NOT VISIBLE; ZERO oscillation bursts in all 10 segments. Overlay: video468/overlays/v468_overlay.mp4 (707f, 1080x1920, 30 fps, 23.567 s, ffprobe-verified) + 6 stills; f218 and f156 viewed — tracking correct on both subjects.
- BUGS FLAGGED (all documented in video467 + video468 INDEX-UPDATE.md files): (1) csv_counts blendshape maxima "frame" is a detected-row index, NOT a true frame number — wrong whenever face detection is sparse (467: pucker "f29" was really f82; 468: pucker "f96" was really f218, jawOpen "f500" was really f626). All batch peaks recomputed with true frames (maxima467_true.json, maxima468_true.json; stats files corrected in place). Earlier batches' peak frames may be wrong wherever face detection was sparse. (2) scene_cuts records the showinfo counter n:, not the source frame — true cuts come from pts_time x 30 fps. (3) body_regions seg_of() needs an 'id' field per segment to split per-segment summaries — without it all frames collapse to segment 0.
