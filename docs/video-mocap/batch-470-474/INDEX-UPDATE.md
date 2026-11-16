# INDEX-UPDATE — batch 470–474

Do NOT edit MASTER-INDEX.json directly. Merge via the index reconciliation process.
One link in the batch (share 1E1HV3tG4k) was a DUPLICATE of video 469 — no new number, no re-download, no re-track.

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
  },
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
  },
  {
    "video": 472,
    "share_url": "https://www.facebook.com/share/r/1J29TsB1Ws/",
    "canonical_url": "https://www.facebook.com/reel/1094966643265902/",
    "owner": "pleasuringnun69",
    "caption": "",
    "status": "TRACKED",
    "download_error": null,
    "motion_type_derived": "bedroom_dance",
    "mp4": "v472.mp4",
    "retarget_clips": []
  },
  {
    "video": 473,
    "share_url": "https://www.facebook.com/share/r/1FoAgXton2/",
    "canonical_url": "https://www.facebook.com/reel/1130403036004524/",
    "owner": "zoeycakezz",
    "caption": "",
    "status": "TRACKED",
    "download_error": null,
    "motion_type_derived": "jumping_in_place",
    "mp4": "v473.mp4",
    "retarget_clips": []
  },
  {
    "video": 474,
    "share_url": "https://www.facebook.com/share/r/1CD5wEx7ae/",
    "canonical_url": "https://www.facebook.com/reel/1461099369565416/",
    "owner": null,
    "status": "FAILED",
    "download_error": "Cannot parse data on share + canonical reel + m.facebook + watch forms (yt-dlp 2026.10.26, --no-check-certificates)",
    "motion_type_derived": null,
    "mp4": null,
    "retarget_clips": []
  }
]
```

## Batch summary (as of 2026-11-06 ~03:50 UTC — BATCH COMPLETE)

- **470 TRACKED** — The Cryer Family, reel 1712784519949317, scripted gold-digger skit, 16,721f / 557.9 s. SWAP-FIX APPLIED: the first track's single-subject landmarkers flipped between the two people in the two-shots (51% of in-car frames had pose-nose vs face-nose > 0.15; the first face peaks included the man's). Re-tracked f0–4506 with a right-side lead and f4507–16577 with a left-side lead (num_poses=2, num_faces=2, mutual-consistency gate 0.15); after the fix the mismatch is 0.0% in-car and 1.9% outdoors. CORRECTED coverage (female lead only): pose 11792/16721, face 9203/16721, hands 4183/16721, seg 16466/16721. Face peaks HERS (true frames): pucker 0.9717 @f769, jawOpen 0.836 @f13882, browInnerUp 0.9885 @f13825, smile 0.9637 @f5164. Body regions: front 11563; breast 11452, mons 9379, hips 11381 (clothed proxies); buttocks 17; cleavage 1; ONE oscillation burst (seg 31, f7523–7530, peak f7525, amp 0.1254 — a brief shift). Overlay re-encoded from the corrected CSVs (715,897,559 B, ffprobe-verified, 16,721f); f8361 and f12542 viewed — skeleton + face mesh both on the woman, his hands no longer drawn. Originals kept as *.pre-swapfix.
- **471 TRACKED** — Jazmen Walker, reel 644323771692117, gym workout, 3,621f / 120.8 s. SWAP-FIX APPLIED 2026-11-06: the first track's single-subject landmarker locked onto the male trainer in the two-shot segment 8 (f2837–2925) — all 89 pose rows there were his. Re-tracked segment 8 with a right-side lead (num_poses=2, num_faces=2, gate 0.15); her pose now 87/89 there. Her seg-8 hands are a recorded GAP (0/89 — hand landmarker never warmed up on the 89-frame window). CORRECTED coverage: pose 3615/3621, face 13/3621, hands 1439/3621. 10 segments. Overlay re-encoded from the corrected CSVs (146,068,805 B, ffprobe-verified); f2880 viewed — skeleton on Jazmen, trainer clean.
- **472 TRACKED** — pleasuringnun69, reel 1094966643265902, bedroom dance, 316f / 10.7 s. Pose 316/316, face 0/316 (tracker never locked), hands 92/316. 1 segment. Overlay ffprobe-verified (11.6 MB).
- **473 TRACKED** — zoeycakezz, reel 1130403036004524, jumping in place, 253f / 8.4 s. Pose 251/253, face 111/253, hands 131/253. 1 segment. Lock-on face FLAG-RETRACKED (0→0, genuinely absent in opening). Overlay ffprobe-verified (6.7 MB).
- **474 FAILED** — reel 1461099369565416, "Cannot parse data" all 4 forms. Recovery: FDown via live browser (Jay's ordered route) or Jay upload.
- **Link 5 = DUPLICATE of 469** — share 1E1HV3tG4k, reel 1074282038658042. No new number, no re-download, no re-track.

Pipeline notes: csv_counts maxima recomputed against the true frame column (maximaNNN_true.json); scene cuts from pts_time × fps; body_regions seg_of() has an id field per segment. AV1 sources tracked via H.264 working copies (v470_h264.mp4, v473_h264.mp4); frame counts verified equal to the AV1 originals.
