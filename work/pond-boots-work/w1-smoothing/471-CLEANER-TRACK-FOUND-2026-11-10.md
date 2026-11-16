# Pond 471: the cleaner pose track — FOUND (investigation report, 2026-11-10)

## Bottom line

**v7 was baked from `pond-boots-work/w1-smoothing/v471_pose_smooth.csv` — and the file still exists on disk. It was never lost.** The sharefix agent's addendum ("a cleaner source that no longer exists on disk in that form") is proven wrong: it only compared the current CSV against `.pre-swapfix` and never looked in `w1-smoothing/`. **Do NOT re-track 471. Re-bake the sharefix script with `--pose w1-smoothing/v471_pose_smooth.csv` (~6 min) and verify against v7.**

## 1. Provenance of the current `v471_pose.csv`

- Produced by `video-mocap/video471/track471.py` — **MediaPipe Tasks API v3** (PoseLandmarker, VIDEO mode, num_poses=1, min_pose_detection_confidence=0.5, min_tracking_confidence=0.5), pose 33 + face 478 + 52 blendshapes + hands 2x21 + selfie segmentation, every frame at 30 fps.
- Ran Nov 5 ~23:29 (`track471.log`): 3,621 rows, pose_det 3,617, face_det 13, hand_frames 1,528.
- Source video: `v471.mp4` (29,489,622 B, 720x1280, 30 fps, 120.8 s, SHA-256 `71907fab7606c3cd072bc859b7e4520361a0798883b0c5e73fc248bc2cf67d70`), Facebook reel 644323771692117, owner Jazmen Walker, "A killer workout".
- Segment-8 swap-fix applied Nov 6 03:55 (`track471_seg8_fix.py`): the first track locked onto the male trainer in f2837–2925; re-tracked with right-side lead. Current CSV Nov 6 03:56, SHA-256 `198643ea0bd87f7df6ccfa7eb8cfd275677725a6b97afca6b00b49afe12ebf54`; `.pre-swapfix` Nov 6 03:55, SHA-256 `0fa5d2fb01aaa47789bdc07f4fe7c69ba24b28dfa33882af915dbda473567a83`. The fix changed 2 frames (2848, 2861) to undetected: current has 6 detected=0 frames [1365, 1812, 2342, 2848, 2861, 2926]; pre-swapfix has 4.
- MASTER-INDEX has **no entry for 471** (417 entries, videos 1–463; 470–475 all absent — reconciliation pending). Provenance rests on `video471/REPORT.md` + track logs, which are complete.

## 2. The cleaner CSV — found and proven

**File:** `pond-boots-work/w1-smoothing/v471_pose_smooth.csv` — 3,672,877 B, SHA-256 `2ed726f05ddc26c49a9e37dedac979da4d4755adff223e89f1d42b36f9278db4`, written Nov 7 15:12:45 by `smooth_pose_471.py` (~2.5 h before the v7 bake, Nov 7 17:47).

**What it is:** the SAME MediaPipe track, gap-filled (linear interpolation across v<0.5 frames within segments, filled frames marked v=0.5) + OneEuro-smoothed (`tracklib_v2.OneEuro`, body 0.7/0.03, wrists 0.4/0.02), derived columns (`torso_lean_deg` etc.) recomputed from smoothed positions. Fill counts (`smooth_stats.json`): l_elbow 725, r_elbow 792, wrists 898–1175, knees 31–52, ankles 32–151, heels 68–208, feet 30–93.

**Proof 1 — exact pre-pass replication.** I replicated v7's `_limb_ang` pre-pass + `TORSO_FILTER` verbatim from `retarget_top15_v7.py` (gate both endpoints v>=0.5, `seg_angle=atan2(dx,dy)` radians, unwrap, median-3 0.15 rad, detected-only rows) and ran it on all three candidates (`/tmp/replicate_v7_prepass.py`):

| File | TORSO_FILTER | upperArm_L/R | lowerArm_L/R | upperLeg L/R | lowerLeg L/R | foot_L/R |
|---|---|---|---|---|---|---|
| **v7 bake log** | **1/3615** | **1 / 2** | **1 / 3** | **0 / 0** | **0 / 0** | **2 / 0** |
| **smooth CSV** | **1/3615** | **1 / 2** | **1 / 3** | **0 / 0** | **0 / 0** | **2 / 0** |
| current CSV | 5/3615 | 34 / 70 | 44 / 90 | 25 / 31 | 46 / 52 | 118 / 107 |
| .pre-swapfix | 5/3617 | 30 / 69 | 42 / 85 | 22 / 29 | 38 / 46 | 93 / 91 |

The smooth CSV matches the v7 log **exactly on all 11 numbers**. (The 6-row denominator difference in my first run was my script missing v7's detected-only row filter; with it, denominators are 3615 everywhere.) The `.pre-swapfix` claim is verified independently: it is NOT v7's source.

**Proof 2 — baked limb angles.** Smooth CSV `_limb_ang` series at f1896: thighL **−179.0°**, shinL **110.5°** — exactly v7's baked angles (sharefix report §2b). Current CSV at f1896: −145.7° / 146.6° — exactly the sharefix's baked angles.

**Proof 3 — documented invocation.** `471-W1-SMOOTHING.md:158` records the v7 command: `--pose w1-smoothing/v471_pose_smooth.csv --face video471/v471_face_blendshapes.csv --hands ...`. `ROLL-FIX-REPORT.md:77`: "Re-bake: v6 on the smoothed CSV"; `:151`: "Full v7 bake: DONE."

**§2a (pelvis inversion) also explained — no tip-formula bug.** Smooth CSV `torso_lean_deg` swings ~11° tops→bottoms (tops mean −109.3°, bottoms −120.2°) vs raw ~20° (−106.7° vs −126.9°). OneEuro smoothing pulled the extremes 3–8° toward the middle — exactly the sharefix report's measured tip difference (v7 tips pulled toward the middle; sharefix tip = raw conversion). The pelvis inversion gap is a raw-vs-smooth INPUT difference. No tip-formula investigation is needed. (`v471_pose_smoke.csv`, 13 rows, Nov 7 17:43, is the smoke-test subset — not a bake source.)

## 3. RTMW re-track assessment — NOT needed

- `track_rtmw.py` exists and outputs the same 33-joint MediaPipe-schema CSVs (POSE_NAMES from `tracklib_v2`, `_v` = normalized RTMW score) into `video<vid>/rtmw/` — schema-compatible in principle.
- **Cost (measured):** 2504's own CPU log shows **6.63–6.80 s/frame** (frame 810/1971 at 5512 s, 6.80 s/f). 471 = 3,621 frames → 3,621 × ~6.8 s ≈ 24,600 s ≈ **6.8 hours** CPU. Queued behind the 2504 resume (~1,161 frames ≈ 2.2 h) → ~9 h before a re-tracked 471 bake could start.
- **Would it restore fully-visible 3615-value jobs?** Plausibly better than raw MediaPipe (2505: RTMW ok 0.707 vs MP 0.659, hip/buttock 206f vs 28f; 902: 0.364 vs 0.056; 897: RTMW CLEAN PASS) — but 3615/3615 on ALL jobs is not guaranteed under 471's heavy occlusion (lying pose, feet-end camera, arms behind torso), and it would NOT reproduce v7's numbers: v7's numbers come from gap-fill + OneEuro smoothing of the MediaPipe track, and an RTMW track is a different measurement. It would still need the same `smooth_pose_471.py` step to be comparable.
- **Recommendation: do NOT re-track.** The cleaner source already exists. The correct next step is a ~6-minute re-bake of the sharefix script with `--pose w1-smoothing/v471_pose_smooth.csv` (same face/hands CSVs, same params, distinct output name), then verify against v7's numbers with the identical probe method. Expected: pelvis inversion back toward −0.277 m, feet back into v7's ranges, torso/legs still passing together. If it does NOT reproduce v7, revisit then — but the mechanism is fully explained, so it should.

## Correction to the parent's earlier call

The parent's call ("the source-faithful sharefix is the target, not v7's blend") was made when v7's source was believed lost. That premise is now false. The precise statement: the sharefix is faithful to the **raw** CSV; v7 is faithful to the **smoothed** CSV — and the smoothed CSV is the pipeline's own standard preprocessing stage (gap-fill + OneEuro, documented in `471-W1-SMOOTHING.md` as the fix for the v3 render glitches), which the v10/sharefix bakes skipped by pointing at the raw file. Bake sharefix-from-smooth and verify; that is the target.
