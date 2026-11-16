# Video 483 — Tangle fix (RTMO re-track)

WWE group spot, six women + referee, one take, fixed ringside camera.
Reel 1092430867028859. `v483.mp4` 7,565,019 B, AV1 1708×932, 30 fps, 945 frames.
Retarget window: Devil's Kiss f90–400 + hold f690–900.

## The problem (measured)

The v3 overlay (`overlays/v483_overlay_multi_v3.mp4`, 19,231,150 B) is CLEAN
(0 drawn-joint jumps >100 px/frame, clean topology, 12 adjacent pairs, no face
points, same six colours per person, referee not drawn) but TOO BARE to use:
drawn body joints v3 (ok=1): W1 116, W2 300, W3 895, W4 184, W5 390, W6 77 —
1,962 total vs 10,356 old-rule drawable (81% drop). Only 402 of 5,670
person-frames have ≥1 body joint drawn. Devil's Kiss f90–400: 11 body joints
drawn total (all W4, across 11 frames). Hold f690–900: 0 body joints drawn —
completely bare. Parent watched the f250 + f700 sheets and confirmed.

Cleaning-only knob tests (NOT re-rendered): min-run 3 → 3,161 drawn
whole-clip, Devil's Kiss 161, hold 13, jumps 0, worst 18.9 px. Bone_dev 0.5
(min-run 10) → 3,110 drawn, Devil's Kiss 76, hold 0, jumps 0, worst 15.8 px.
Neither knob alone fixes the key windows. Main drivers: bone rejections
2,948 raw + 217 smoothed, jump rejections 1,035, min-run drops 3,929 (at 10).
The pile-up tracking is genuinely poor AND the single-segment bone median
(one median over 945 frames, 30% tolerance) is strict for a tangle where
limbs foreshorten constantly — W4 (most dynamic woman) lost 1,409 joints
to bone rejections alone.

## Where the current (YOLO) track breaks (measured from the CSVs)

- **Detector finds too few people in the tangle.** YOLOv8n-pose + ByteTrack,
  conf 0.35, imgsz 640: 2.35 det/frame in Devil's Kiss, 2.29 in hold
  (6 women + ref in frame). Per-window complete skeletons (≥10 kpts ≥0.5)
  on 9 sample frames: pile-up f150/210/250/300 = 3/2/0/1, recovery f450 = 4,
  hold f700/750/800/850 = 3/2/3/1. Total 19/9 frames.
- **The hold pair is ONE chimera, duplicated, not split.** YOLO bt207 and
  bt252 at f700 have nearly identical skeletons (nose 0.48,0.54 vs 0.48,0.53;
  shoulders/hips/knees all within 0.05) — the same skeleton detected twice.
  The assignment was right to merge them (S53/S56 as one track). The two
  women in the hold are never separated by YOLO.
- **Temporal instability.** W4 median frame-to-frame joint jump 41.3 px,
  p95 285.7 px (raw, before cleaning). The cleaner (jump threshold 48.5 px
  at 932p height) eats roughly half the joints on jumps alone.
- **Foreshortening vs the single-segment bone median.** One median per bone
  over all 945 frames with 30% tolerance: a bent-over woman's thigh is
  genuinely half its standing length, so the median rejects real joints.
  Per-phase segments measured +36% drawn (1,962 → 2,677) on the same YOLO
  track with the same gate bars — the median, not the bar, was the problem.

## Research: how the best multi-person trackers handle tangles

| Tool | Licence | How it handles tangles/occlusion | Verdict for 483 |
|---|---|---|---|
| **RTMO-m (MMPose, one-stage)** | Apache 2.0 | One-stage: detects people AND poses in a single pass, no separate detector box to merge. Trained on CrowdPose (the crowded-people benchmark): 73.2 AP CrowdPose, 74.8 AP COCO. Dynamic coordinate classification + dual 1-D heatmaps keep per-joint resolution high in crowds. No box-NMS merging of overlapping people — each person is a separate detection head output. | **WINNER — implemented** |
| RTMPose-m (MMPose, top-down) | Apache 2.0 | Top-down: needs a detector box per person first (YOLO/RTMDet), then one pose per box. In a pile-up the detector merges overlapping people into one box, so the pose stage never sees the second person. 75.8 AP COCO, 11.1 ms/person CPU — best single-person accuracy, wrong architecture for a tangle. | A/B candidate, rejected on architecture |
| YOLOv8m-pose (top-down, one-stage-ish) | AGPL-3.0 | Same box-then-pose as the v8n already used; bigger backbone. Measured on the same 9 frames: complete 20 vs 19 (flat) — does NOT split the hold pair (seg mask = ONE mask for the pair). | Measured, no gain |
| YOLOv8n-pose (current) | AGPL-3.0 | The incumbent. Box detector merges the hold pair; per-frame keypoints jitter (median jump 41 px). | Baseline |
| MoveNet MultiPose Lightning (TFLite, bottom-up) | Apache 2.0 | Bottom-up: finds all keypoints first, then groups them into people. No box merging. 6-person cap, 256×256 input — small input loses the small tangled joints. PINTO zoo has an ONNX build (137_MoveNet_MultiPose). | Backup, not tested — RTMO won first |
| OpenPose | Non-commercial licence only | Bottom-up, the classic crowd tracker — but licence forbids commercial use, C++ build, last release Nov 2020, ~0.2 fps CPU. | REJECTED (licence + build + speed) |
| YOLO26-pose | AGPL-3.0 | Newer YOLO pose; AGPL-3.0 licence. No measured advantage over v8m on this clip's failure mode (box merging). | REJECTED (licence) |
| Tracking-by-detection + ReID (ByteTrack/BoT-SORT + OSNet) | Mixed (ByteTrack Apache 2.0) | ReID embeddings re-identify people after occlusion — helps ID stability across gaps, but does NOT fix the detector merging two people into one box, and does NOT fix per-frame keypoint jitter. A tracker on top of a bad detector inherits the bad detections. | Useful as a layer, not a fix |

**The failure here is a detection failure, not a tracking failure.** The
detector merges the hold pair into one box and finds only ~2.4 of 7 people
per frame in the tangle. A better tracker (ReID, Kalman) cannot recover
people the detector never saw. The fix has to be a detector that separates
overlapping people — that is RTMO (one-stage, CrowdPose-trained) or a
bottom-up model (MoveNet). RTMO won the head-to-head on the actual frames.

## Decisive tests (measured, 9 sample frames + 2 stability windows)

Same 9 frames (f150, 210, 250, 300, 450, 700, 750, 800, 850), complete =
≥10 kpts at score ≥0.5:

| Frame | YOLOv8n | YOLOv8m | RTMO-m |
|---|---|---|---|
| f150 (kiss) | 3 | 2 | 3 |
| f210 (kiss) | 2 | 2 | 3 |
| f250 (kiss) | 0 | 2 | 2 |
| f300 (kiss) | 1 | 1 | 3 |
| f450 (recovery) | 4 | 3 | 7 |
| f700 (hold) | 3 | 3 | 3 |
| f750 (hold) | 2 | 3 | 2 |
| f800 (hold) | 3 | 3 | 4 |
| f850 (hold) | 1 | 1 | 2 |
| **TOTAL** | **19** | **20** | **29** |

- **Pile-up (f150–300): RTMO 11 complete vs 6 (v8n) / 7 (v8m) — nearly double.**
  At f250, the worst YOLO frame (0 complete), RTMO finds 3 complete
  skeletons on three different pile-up women (visually verified on the
  drawn frame: one per woman, correct bodies) + the referee's legs.
- **Recovery f450: RTMO 7 vs 4/3.** The clearest single-frame gain.
- **Hold: RTMO 11 vs 9/10 — modest count gain, but the qualitative win is
  the SPLIT.** At f700 RTMO draws TWO skeletons on the hold pair with
  different heads and different legs (green = standing holder, yellow =
  bent-over woman, visually verified). YOLO at the same frame draws the
  same chimera twice. At f750 RTMO merges them again (one skeleton) — the
  split is frame-dependent, not constant. The full re-track measures how
  often the split holds across f690–900.
- **Temporal stability (consecutive frames, greedy hip-centre match):**
  RTMO median joint jump 10.2 px (hold f690–729) / 12.6 px (pile-up
  f240–269), p95 84.5 / 102.2 px, only 9.5% / 14.4% of jumps over the
  cleaner's 48.5 px threshold. YOLO W4 median 41.3 px, p95 285.7 px.
  **RTMO is 3–4× steadier** — the v3 cleaner keeps far more of it.
- **Speed:** ~0.8 s/frame on this VM's CPU → 945 frames ≈ 13 min.
- **YOLOv8m-seg:** hold pair = ONE mask. Confirms the box/seg route
  cannot split the pair; the fix had to be a different architecture.

## Proposed approach (implemented)

**RTMO-m as the detector, everything downstream reused (thin glue).**

1. **Re-track** (`track483_rtmo.py`): RTMO-m (end2end.onnx, 640×640,
   score_thr 0.3) on all 945 frames; keep detections with ≥4 kpts ≥0.5;
   first-pass greedy fragment matching (hip-centre 0.10 + shoulder
   agreement 0.18, coast 15 — same thresholds as the YOLO route's Stage 1).
   Writes `v483_pose_rtmo_raw.json` in the SAME format as
   `v483_pose_yolo_raw.json` (track_id = fragment id, box_conf = mean
   visible-kpt score, box = keypoint-extent box padded 10%).
   Model: `https://download.openmmlab.com/mmpose/v1/projects/rtmo/onnx_sdk/rtmo-m_16xb16-600e_body7-640x640-39e78cc4_20231211.zip`
   (82.6 MB, from the installed rtmlib's own model list, Apache 2.0).
2. **Assign** (`rtmo_assign.py`, a copy of `yolo_assign.py` with RTMO
   paths/anchors/output names): same Stage 1 greedy assignment, merge pass,
   and Stage 2 anchor clustering. Anchors at f30 matched to the YOLO
   anchors by hip position (women bt 1,2,3,5,7,17; ref bt 8). Outputs
   `v483_pose_multi_v2.csv` + per-person CSVs + REF + body regions +
   `v483_multi_tracks_v2.json` + `v483_multi_quality_v2.json`.
   Position-only clustering first (no appearance override); the override is
   only added if the orphan count demands it.
3. **Clean + render** (`make_overlay483_multi_v4.py`, a copy of the v3
   renderer): same gate bars (jump 48.5 px, bone_dev 0.30, min-run 10,
   ok-rate 0.60, flicker 0.05 — NOT loosened), but cleaning uses the FIVE
   phase segments [(0,89), (90,400), (401,689), (690,900), (901,944)] so
   each phase gets its own bone medians. Writes
   `v483_pose_multi_v2_clean.csv` and `overlays/v483_overlay_multi_v4.mp4`.
   Same six colours, adjacent bones only, no face points, referee not drawn.
4. **Verify the full way** (below).

No gate bar was lowered. No tracker was hand-built. The old overlay #5 and
the v3 overlay are untouched; all new files are v2/v4 names.

## Implementation + verification

### What was built (all new files, nothing overwritten)

| File | What it is |
|---|---|
| `video483/track483_rtmo.py` | RTMO-m full re-track, 945 frames, ~0.64 s/frame CPU (603 s total). Writes `v483_pose_rtmo_raw.json` (2,799,548 B, 145 first-pass fragments) in the YOLO raw format. Model in `video483/rtmo-m/` (89 MB ONNX, Apache 2.0). |
| `video483/rtmo_assign.py` | Copy of `yolo_assign.py` with RTMO paths/anchors/outputs. Anchor frame f40 (all 6 women + ref present post-dedup; f30 lacks the ref, f24 lacks one woman). W labels forced to the YOLO route's women by hip position (frag4=W4, frag1=W2, frag10=W3, frag7=W1, frag3=W5, frag5=W6, frag11=REF), so per-woman counts are comparable. Outputs `v483_pose_multi_v2.csv` + per-person/REF/body-region CSVs + `v483_multi_tracks_v2.json` + `v483_multi_quality_v2.json`. |
| `video483/cluster483_appearance_rtmo.py` | Copy of the appearance matcher (colour head/torso/knee, L1 < 0.45, margin > 0.08). Rescued only 3 SIDs (S30→W1, S36→REF, S64→W4) — colour cannot tell bare-skin pile-up bodies apart (margins 0.00–0.07 on the long orphans). |
| `video483/v483_rtmo_cluster_override.json` | Appearance results + 7 human-verified curated assignments (see below). |
| `video483/make_overlay483_multi_v4.py` | Copy of the v3 renderer: same gate bars (jump 48.5 px, bone_dev 0.30, min-run 10 — NOT loosened), but cleaning uses the FIVE phase segments [(0,89), (90,400), (401,689), (690,900), (901,944)] so each phase gets its own bone medians. Writes `v483_pose_multi_v2_clean.csv` + `overlays/v483_overlay_multi_v4.mp4`. Same six colours, adjacent bones only, no face points, referee not drawn. |
| `video483/draw_rtmo_frags.py`, `draw_v2map.py` | Verification drawing tools (raw fragments with IDs; W-labelled outfit map). |

### The hold identification problem — and the curated fix

Position-only clustering left the ENTIRE hold window (f690–900) orphaned:
the anchor trajectories end before the hold (W1's anchor ends f170, W2's
f108, W5's f53), so no fragment in the hold has an anchor within 90 frames.
Colour matching could not fix it either (margins 0.00–0.07 — bare skin).
The fix was human verification: the hold frames were drawn with fragment
IDs and the two women identified by outfit/hair against the f40 outfit map
(W5 = dark/black long hair + red outfit + black thigh-highs;
W4 = reddish/blonde hair + red-white/cow-print bottoms + black thigh-highs;
REF = grey shirt + black pants, top of frame). Curated assignments in the
override, each documented there:
- S39 → REF (f472–764), S56 → REF (f756–822) — the referee's recovery/hold track.
- S46 → W5 (f588–769, standing/holding woman). Colour said W1 0.14 — wrong:
  the head sample caught the adjacent blonde woman; the dark hair on the
  frame is unambiguous.
- S53 → W4 (f688–724, bent-over woman, cow-print bottoms).
- S57 → W5 (f770–839, red-outfit woman at f800), capped [770,832] (hip
  jumps 102 px at f836, the roll transition).
- S58 → W5 (f780–819, same woman as S57 — hips agree within 0.02 in the overlap).
- S59 → W4 [782,830] (right woman at f800). The fragment is ABSENT f831–839
  and reappears on the other woman at f840, so it is two clean pieces; W4
  (primary subject, zero drawn hold motion) gets the f782–830 piece, W5
  keeps her continuous f690–832 track via S46+S57. The late hold f833–900
  is empty for both women (honest gap — the pair rolls on the mat and the
  tracker cannot separate them there).
- Left orphan (honest): S38, S45 (recovery, colour ties), S60 (third woman
  lying at the top of the frame, unidentifiable), S62/S65 (end window).

### Measured results — v4 vs v3

Detection (assignment coverage, chosen detections / 945):

| Label | YOLO cov | RTMO cov | YOLO n | RTMO n |
|---|---|---|---|---|
| W1 | 0.134 | 0.274 | 127 | 259 |
| W2 | 0.087 | 0.112 | 82 | 106 |
| W3 | 0.229 | 0.430 | 216 | 406 |
| W4 | 0.354 | 0.574 | 335 | 542 |
| W5 | 0.058 | 0.269 | 55 | 254 |
| W6 | 0.089 | 0.604 | 84 | 571 |
| REF | 0.852 | 0.763 | 805 | 721 |
| **Women total** | — | — | **899** | **2,175** |

Drawn body joints (ok=1, cleaner with the same bars, per-phase segments):

| Window | v3 drawn | v4 drawn | v4 person-frames with ≥1 joint |
|---|---|---|---|
| Opening f0–89 | (part of 1,962) | 3,017 | 354 |
| **Devil's Kiss f90–400** | **11** | **1,456** | **485** |
| Recovery f400–689 | (part of 1,962) | 1,049 | 378 |
| **Hold f690–900** | **0** | **247** | **101** |
| End f900–944 | (part of 1,962) | 18 | 0 |
| **Whole clip** | **1,962** | **5,769 (2.9×)** | **1,318 (3.3×)** |

Per person, whole clip: W1 651, W2 601, W3 878, W4 1,335, W5 791, W6 1,513.
Kiss by person: W4 779 (239 frames), W3 327 (146), W6 225 (61), W2 76 (16),
W1 49 (23), W5 0. Hold by person: W5 232 (86 frames, f707–805), W4 15
(15 frames, f784–798).

### Verification — watched the full way

- **No teleports:** drawn-joint jumps >100 px = **0 total** (all six women).
  RTMO median frame-to-frame joint jump 10.2 px (hold) / 12.6 px (pile-up)
  vs YOLO W4 41.3 px.
- **Consecutive-frame sheets watched** (15 frames each, `v4watch_kiss250.png`,
  `v4watch_hold700.png`, `v4watch_hold790.png`):
  - Kiss f250–264: blue (W3) + cyan (W4) hip/leg fragments track the centre
    and right women stably across all 15 frames — no jumps, no swaps,
    colours stay on the same woman. The left pile-up (2–3 women) is undrawn.
  - Hold f700–714: nothing f700–706, then W5's magenta leg line f707–714,
    stable on her left leg. W4 undrawn.
  - Hold f790–804: W5's magenta leg line + W4's cyan dot f790–799, both
    fade as the women press together f800–804.
- **Topology clean:** adjacent bones only, no face points, no chest lines,
  no zigzags. Referee not drawn. Same six colours per person throughout.
- **The hold pair split:** RTMO splits the pair at f700 (frag118 + frag103,
  two distinct heads/legs, visually verified) and at f800 (frag131 + frag134,
  two clean skeletons on the two women). At f750 it merges them into one
  skeleton. The split is frame-dependent, not constant.

### The honest limit — per-frame density is still low

The totals are 2.9× v3, but each frame still shows only FRAGMENTS, not full
skeletons. Joints-per-person-frame distribution: kiss — 47% of detected
frames draw 0 joints, only 6% draw ≥6 of 12, max 7; hold — 46% draw 0,
0% draw ≥6, max 4. Average ~3 joints per drawn frame. The cleaner (same
bars, not loosened) still rejects ~79% of RTMO's detected body joints:
bone-deviation (foreshortening in the tangle — a bent limb is genuinely
shorter than the segment median) and min-run (detections are fragmented,
so ok-runs break before 10 frames). W4's hold S53 track draws 0 joints
because its longest clean run is 9 frames (f688–696) — one short of
min-run 10, and the bar was not lowered to let it through. The hold is
partial: W5 through most of it (f707–805), W4 briefly (f784–798), nothing
after f805, nothing for W4 before f784. The kiss is usable for hip/leg
motion (W4's 779 joints over 239 frames) but is not a complete body track.

### Incidents

1. **VM restart mid-run (2026-11-07 ~11:52).** The first full RTMO run
   finished all 945 frames (603 s) but died at the final `json.dump` with
   `TypeError: float32 is not JSON serializable` — `round()` on a numpy
   float32 returns a numpy float32 (extent-box arithmetic). Fixed by
   forcing Python floats + `default=float` on the dump. The re-run was then
   killed by a VM restart that wiped `/tmp` (tmpfs) — the model, test
   scripts and sample frames were lost. Recovered by re-downloading the
   model into the workspace (`video483/rtmo-m/`, 86 MB) and re-running
   (603 s, EXIT=0, identical fragment counts — deterministic).
2. **MEMORY.md trim incident** during this task (background job removed
   parent-appended entries; noted, not this task's scope).

### Verdict

RTMO-m is a clear, proven winner over YOLOv8-pose for this clip and is now
the implemented tracker for 483: detection 2.4×, drawn joints 2.9×, kiss
11 → 1,456, hold 0 → 247, hold pair split (frame-dependent), 3–4× more
temporally stable, 0 teleports, clean topology, same gate bars. The v4
overlay (`overlays/v483_overlay_multi_v4.mp4`, H.264 1708×932, 30 fps,
945 frames, 31.5 s, 19,749,362 B, SHA-256 prefix `3c27821600c8f639`) is the
new best overlay for 483. It is NOT a complete body track — per-frame
density is ~3 joints, the hold is partial, and ~47% of detected
person-frames draw nothing. No gate bar was lowered. The old overlay #5
(HELD) and the v3 overlay are untouched. Nothing was pushed to the repo.
Do NOT deliver to Jay — parent verifies first.

### Open / next (parent's call)

- The remaining sparseness is a cleaner-vs-tangle limit, not a detector
  limit: bone-deviation on foreshortened limbs + min-run on fragmented
  runs. A further gain would need either per-posture bone medians (a
  pipeline change, not a bar change — needs parent approval) or a denser
  detector pass (RTMO-l, the larger model, ~2× slower; or RTMO-m at a
  higher input resolution). Neither was tried — the brief said implement
  only if a clear winner exists, and RTMO-m already is one.
- W2 (106 frames) and W1 (259) remain thin — they leave the frame / are
  occluded for long stretches; no tracker recovers a woman who is not
  visible.
- S60 (third woman lying at the top of the frame in the late hold) is
  unidentified and left orphan; if the parent wants her, she needs a
  visual ID pass like the hold pair got.
