# INDEX-UPDATE — video 470 (TRACKED)

Do NOT edit MASTER-INDEX.json directly. Merge via the index reconciliation process.

```json
[
  {
    "video": 470,
    "share_url": "https://www.facebook.com/share/v/19vbvkSkCj/",
    "canonical_url": "https://www.facebook.com/reel/1712784519949317/",
    "owner": "The Cryer Family",
    "caption": "The Worst Gold Digger EVER 🙄 | Damion Cryer",
    "status": "TRACKED",
    "download_error": null,
    "motion_type_derived": "scripted_skit_talk",
    "mp4": "v470.mp4",
    "retarget_clips": []
  }
]
```

- 470 TRACKED: reel 1712784519949317, owner The Cryer Family. v470.mp4 125,379,170 B, av1, 1080x1080, 29.97 fps, 557.9 s, 16,721f, SHA-256 bbb2c8d658f10a35e973aaba400e486e13d7322e9730879beb60c693385dca76. FEMALE-led scripted skit — the "gold digger" test: woman in black crop top + denim shorts dismisses a man outdoors, then changes her tune at his white Rolls-Royce Cullinan; long in-car two-shot conversation is the bulk. 39 cut segments. SWAP-FIX APPLIED: first track used single-subject landmarkers (num_poses=1, num_faces=1) which flipped between the two people in two-shots — 51% of in-car frames had pose-nose vs face-nose > 0.15, and the first face peaks included the man's (pucker 0.9965 @f15710 and jawOpen 0.8542 @f15438 were his). Re-tracked f0–4506 with a right-side lead and f4507–16577 with a left-side lead (num_poses=2, num_faces=2, mutual-consistency gate 0.15, never filled with the other subject); after the fix the mismatch is 0.0% in-car (1 frame) and 1.9% outdoors (3 frames). Originals kept as *.pre-swapfix. CORRECTED coverage (female lead only): pose 11792/16721, face 9203/16721, hands 4183/16721 (3780 one-hand, 403 two-hand), seg 16466/16721. Lock-on: pose PASS 30/30; face FLAG-RETRACKED 0→0 (genuinely absent in opening — side profile at her phone). Face peaks are HERS (true frames): pucker 0.9717 @f769, jawOpen 0.836 @f13882, browInnerUp 0.9885 @f13825, smile 0.9637 @f5164, eyeLookUpRight 0.9959 @f1734, browDownLeft 0.9902 @f1401, eyeBlinkRight 0.953 @f1375. Body regions: front 11563/16721; breast 11452, mons 9379, hips 11381 (clothed proxies); buttocks 17/16721; cleavage 1/16721; ONE oscillation burst (segment 31, in-car, absolute frames ~7523–7530, peak f7525, breast_R_cx, amp_norm 0.1254 — a brief shift, not sustained jiggle). Overlay: video470/overlays/v470_overlay.mp4 (715,897,559 B, ffprobe-verified, 16,721f) + 5 stills; f8361 and f12542 viewed — skeleton + face mesh both on the woman, his hands no longer drawn.
