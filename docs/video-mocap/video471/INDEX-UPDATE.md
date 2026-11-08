# INDEX-UPDATE — video 471 (TRACKED)

Do NOT edit MASTER-INDEX.json directly. Merge via the index reconciliation process.

```json
[
  {
    "video": 471,
    "share_url": "https://www.facebook.com/share/v/1FSxqyQKdS/",
    "canonical_url": "https://www.facebook.com/reel/644323771692117/",
    "owner": "Jazmen Walker",
    "caption": "A killer workout",
    "status": "TRACKED",
    "download_error": null,
    "motion_type_derived": "gym_workout_step",
    "mp4": "v471.mp4",
    "retarget_clips": []
  }
]
```

- 471 TRACKED: reel 644323771692117, owner Jazmen Walker. v471.mp4 29,489,622 B, h264, 720x1280, 30 fps, 120.8 s, 3,621f, SHA-256 71907fab7606c3cd072bc859b7e4520361a0798883b0c5e73fc248bc2cf67d70. FEMALE-led gym workout at JERA FITNESS CLUB, 10 cut segments (step-ups/lunges, bent-over platform, hip thrusts, seated knee tucks, deep squats, breath-catch, step lunges, talk/banter "I DON'T GIVAAA DAMN", standing talk). SWAP-FIX APPLIED: the first track's single-subject landmarker locked onto the male trainer in the two-shot segment 8 (f2837–2925) — all 89 pose rows there were his (shoulder-x median 0.375). Re-tracked segment 8 with a right-side lead (num_poses=2, num_faces=2, mutual-consistency gate 0.15); her pose now found on 87/89 frames. Her seg-8 hands are a recorded GAP (0/89 — the hand landmarker never warmed up on the 89-frame window and her hands sit at the frame edge; the original mixed hands were dropped, not replaced). CORRECTED coverage: pose 3615/3621, face 13/3621 (thin — brief upward glances only), hands 1439/3621 (1138 one-hand, 301 two-hand), seg 3621/3621. Lock-on PASS both channels. Face peaks (true frames, 13 detected frames only, all in segments where she is alone): pucker 0.9486 @f1916, eyeLookUpRight 0.9885 @f1916, smile 0.5953 @f2319. Body regions: front 3487/3621; breast/mons/hips visible (clothed proxies); buttocks 0/3621 per module flag (module gap noted in REPORT — bent-over frames show backside to camera, flag stayed 0); cleavage 3/3621; ZERO oscillation bursts. Overlay: video471/overlays/v471_overlay.mp4 re-encoded from the corrected CSVs (146,068,805 B, ffprobe-verified, 3,621f) + 5 stills; f2880 viewed from the corrected overlay — skeleton on Jazmen, trainer clean.
