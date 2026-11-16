# INDEX-UPDATE.md — video 2112

## Source
- Share: https://www.facebook.com/share/r/1F32LeNjym/
- Canonical reel: https://www.facebook.com/reel/2865309770534531
- Uploader: Mum Liam (verified, Following)
- Caption: "Let's be friends" #mumliam — 11.3K reactions, 190 comments, 59 shares
- Content: one woman dancing outdoors on a grassy field (soccer goalpost + trees, dusky sky), long braided hair, light pink/white long-sleeve crop top + wide-leg pants, back mostly to camera; a second person appears fleetingly in the background (not seen in the sheets watched, never tracked)

## Recovery
- FAILED 2026-11-07 ~20:02 (yt-dlp all forms "Cannot parse data"; mdown age-gated logged-out; signed-in check confirmed loads + plays, no gate).
- **RECOVERED 2026-11-07 ~22:27 via GetFVid** (https://getfvid.io/facebook-reels-downloader, no login/account/install) — Jay's order "find a different site". HD 720p MP4.
- File: v2112.mp4 — 1,285,338 B, SHA256 `8a9bb8a6503e3b7ec897910e93e944a0d61d67ba97acee4eee3f5ee590340001`
- ffprobe: H.264 632×1278, 28.575 fps, 278 frames, 9.797 s, AAC audio.

## Mocap — full v3 pipeline, 2026-11-08 ~05:22 UTC
- One segment 0–277, no cuts. View runs: front 0–64, back 65–157, side 158–217, front 218–277.
- Pose 277/278. Face 10/278. Hands 0/278. First second: pose 30/30, face 10/30.
- **Gate: FAIL — flicker only.** l_heel ok toggles 0.061 (17/277 pairs) > 0.05. ok-rate 0.628 (bar 0.60, PASS). Worst median 1.4 px/frame (l_heel). Teleports remaining 0 (raw 228, all cleaned).
- **Viewer: FAIL.** Flicker l_heel 17 toggles (limit 13), r_pinky 14 (limit 13). Bone cv l_heel–l_foot 0.63, r_heel–r_foot 0.679 (bar 0.5). Chest line CSV 0, face zigzag CSV 0. 278/278 frames decoded.
- Watch (sheets f0/f30/f60/f120/f180/f240): legs track well front-facing; one leg only in side view; legs drop out ~5 frames mid-back-view; arms NEVER drawn when raised (hands behind head / overhead) — only short arm chains at her sides in the final front window; face mesh only f0–9; feet unstable (horizontal foot segments at ground level). The three 498 faults ABSENT (no chest line, no face zigzag, no visible teleport).
- Arm-angle flag fires (L median 80.8°, R 86.1°, both >60° for 2.4 s) — MISREADS a dance pose: the watch shows her arms moving (behind head → overhead → out to sides; arms range 225.9 px, largest of any part). Not a frozen T-pose; the real fault is the tracker not drawing raised arms.
- Regions (visible frames / 278): breast 34, cleavage 0, hip 115, buttock 25, mons 79.

## Verdict
- **FAIL/FAIL — thin, near-miss. NOT a retarget source as-is.**
- RTMW candidate (same thin-track family as 902/890/894/895/507/2111). Legs/hips/torso are stable where drawn; feet + raised arms + face need the stronger tracker.

## Files
- v2112.mp4 (1,285,338 B, SHA `8a9bb8a6…`)
- v2112_overlay_v2.mp4 (4,543,696 B, SHA `63277a56a0ec554e816a121eee52a305b59707a74672036f99eb58a8fe9a98ac`, MPEG-4 632×1278, 278f, 9.729 s)
- v2112_gate_v2.json (11,023 B) — FAIL, flicker only
- viewer/viewer_gate.json + viewer/viewer_report.json + viewer/sheets/ (19 sheets, 15 frames each)
- v2112_pose.csv (433,559 B), v2112_face_mesh.csv, v2112_face_blendshapes.csv, v2112_eyes_lips.csv, v2112_hands.csv, v2112_body_params.csv, v2112_body_regions.csv + _summary.json, v2112_clean_v2.json, v2112_face_recovery.json, v2112_pipeline_v2.json, v2112_h264.mp4
- ROLLOUT-2112-2026-11-07.md (this run's full report)
- FAILED.md (kept, updated with the recovery)
- CLAIM.txt (original download claim)

## Pipeline incidents (this run)
1. First full run died at the regions write on transient "Disk quota exceeded" (btrfs subvolume quota is the binding limit; df showed 47 GB free).
2. `--only clean,recover,regions,overlay,gate` re-run died silently during the overlay encode under heavy VM load (load ~31, four sibling pipelines, ~190 MB free — likely OOM kill; no traceback, log ends after regions).
3. `--only overlay,gate` retry succeeded; overlay + gate both wrote clean.
