# Tracker upgrade — the highest industry-standard tracker, wired up

**Date:** 2026-11-07. **Order:** Jay — "Get a higher the highest industry standard tracker wired up then."
**Winner: RTMW (OpenMMLab, via rtmlib Wholebody, mode=performance = RTMW-X-L).**
**Runner-up wired as the fast alternative in the same wrapper: DWPose (mode=balanced/lightweight).**
**Second opinions on free GPU (Colab T4), not the daily driver: SDPose (2025, MIT code) and ViTPose-H.**

## 1. Why the tracker had to change

The v3 MediaPipe baseline FAILS honestly on the same family of thin tracks, and the bar is never lowered:
897 (gate PASS but viewer FAIL on foot-bone CV only), 898 (carrier ok-rate 0.306 / carried 0.152),
900 (0.553), 902 (0.056), 890 (0.408), 894 (0.406), 895 (0.329), 507 (0.569), 503, 506, 884
(mocap suit fights the pose model). The failure is DETECTION, not smoothing: the skeleton is
absent or hallucinated (902: face landmarks on her back; 898: two entangled bodies merged into
one detection; 890/895: leg/hip close-ups with no skeleton at all).

## 2. Research — what is actually best right now (checked 2026-11-07)

| Model | Keypoints | COCO-WholeBody AP | Licence | Cost | Runs here |
|---|---|---|---|---|---|
| **RTMW-X-L (winner)** | 133 whole-body | 70.2 (RTMW-l; -x higher) | Apache 2.0 | free | CPU, ONNX |
| **DWPose-l** | 133 whole-body | Body 72.2 / Feet 70.4 / Face 88.7 | Apache 2.0 | free | CPU, ONNX |
| SDPose (2025) | 133 whole-body | 71.5–72.8 wholebody; COCO body 81.3 | MIT code* | free | GPU only (~1B params) |
| ViTPose-H | 17 body (133 via ViTPose+) | COCO body 79.1; CrowdPose 76.3; OCHuman 90.9 | Apache 2.0 | free | GPU only (2–8 fps CPU) |
| Sapiens / Sapiens2 | 308 | best dense face | CC BY-NC 4.0 / custom | — | BLOCKED (licence) |
| YOLO26-pose | 17 | current YOLO | AGPL-3.0 | — | BLOCKED (licence) |
| UniHCP | 17 (not whole-body) | OCHuman 87.4 | Apache 2.0 | free | too heavy, not whole-body |
| RTMO-m | 17 body only | CrowdPose 83.8 | Apache 2.0 | free | CPU — kept for person separation |
| OpenPose | 18/25 | below modern models | non-commercial | — | REJECTED (already) |
| MediaPipe Pose (v3 baseline) | 33 | — | Apache 2.0 | free | CPU — kept for face/hands |

Sources: RTMW paper (arXiv, 70.2 whole-body mAP RTMW-l, foot AP 79.6, 14 datasets);
DWPose paper (ICCV 2023, DWPose-l val numbers); SDPose paper (arXiv:2509.24980,
WACV 2027, COCO body 81.2–81.3, wholebody 71.5–72.8); ViTPose (NeurIPS 2022,
ViTPose-G 80.9 COCO test-dev); forasoft 2026 guide (RTMPose-m 75.8 COCO AP,
90+ fps i7 CPU; ViTPose 2–8 fps CPU); rtmlib 0.0.16 model zoo (installed).

\* SDPose licence caveat: the CODE is MIT, but the released weights are fine-tuned
from Stable Diffusion v2, whose weights carry the CreativeML OpenRAIL-M licence.
That is not a blocker for this private non-commercial project, but it is NOT the
clean permissive story RTMW has — so SDPose stays a second opinion, not the
daily driver, until its licence file is read in full. Its 1024×768 input and
~0.98B-param U-Net also make it GPU-only in practice (free Colab T4).

Why RTMW wins over DWPose: DWPose is the distilled student — faster, and its
published whole-body numbers are close — but practitioners report RTMW-x
outperforms DWPose "especially for arms, hands, and feet", which is exactly
where our thin tracks fail (897 foot, 890/895 arms, 507 hands). RTMW is
trained on 14 datasets (vs DWPose's COCO-WholeBody+UBody), and the -x size
is the largest whole-body model in the family. Both ship in the same rtmlib
`Wholebody` wrapper, so DWPose stays one flag away if a clip ever needs speed.

Why not ViTPose-H or SDPose as the daily driver: both beat RTMW on COCO body
AP, but neither runs on this CPU-only VM at usable speed (ViTPose 2–8 fps CPU;
SDPose ~1B params), and neither clearly beats RTMW on whole-body 133
(ViTPose whole-body is ~60 AP in third-party benches; SDPose wholebody
71.5–72.8 vs RTMW-l 70.2 — close, not decisive, and SDPose's weights carry
the OpenRAIL-M caveat). They are the right SECOND OPINION on free Colab T4
for any clip RTMW still fails.

Why not Sapiens: 308 keypoints and the best dense face, but CC BY-NC 4.0 —
the same non-commercial trap as OpenPose. Blocked, watch only.

## 3. How it is wired (thin glue only)

- Tool: `rtmlib` 0.0.16 (Apache 2.0-style, pip-install, pure Python + ONNX,
  no mmcv/mmdet build). Already in the mocap venv (installed by the 898
  agent). Models auto-download from download.openmmlab.com on first use
  into ~/.cache/rtmlib/.
- New script: `~/workspace/video-mocap/track_rtmw.py` — RTMW replaces the
  BODY pose detector ONLY. MediaPipe FaceLandmarker (468 mesh + 52
  blendshapes), HandLandmarker and ImageSegmenter stay and feed the
  face/hands/regions CSVs exactly as before.
- Mapping: WB133 -> the standard 33 MediaPipe joint names (body 0–16,
  feet 17–22, face 23–90, hands 91–132; big toe = foot_index, heel =
  heel, hand tips from the 21-point hand chains). Layout verified
  empirically on 897 frame 0 before the full run (see
  `video897/rtmw/v897_rtmw_layout_check.json`): the coordinates form a
  coherent inverted body and match the v3 MediaPipe positions within
  ~0.03 normalised on the joints both trackers see.
- **Score calibration (the one parameter that matters):** RTMW scores are
  raw SimCC max logits, NOT probabilities (frame 0 of 897: body 2.5–6.1,
  face 1.3–1.7 — verified in the installed rtmlib source,
  `tools/pose_estimation/post_processings.py:get_simcc_maximum`: the score
  is the mean of the per-axis max SimCC responses, no softmax). The
  pipeline's clean stage does NOT read `_v` — ok is decided by jump /
  bone-deviation / mask / out-of-frame — so the TRACK-time presence
  threshold is the real confidence gate. Threshold MEASURED, not guessed
  (`rtmw_score_survey.py`, `rtmw_score_survey_897/902/890.json`, 19 sampled
  frames, performance mode):
  - 897 (headstand, body really there): body joints 2.2–6.4, all 17 ≥ 2.0 on
    every sampled frame; feet 2.8–5.2; hands 3.8–4.8.
  - 902 (back view, face ABSENT the whole clip): body 0.9–5.6, only 8/17
    ≥ 2.0 on the hardest frame (f300); face-68 median 1.5–2.9 — OVERLAPS
    897's present-face scores (1.3–2.1), so no threshold separates present
    from absent face points. BUT on 902 f100 the face points sit on the
    back of her head, geometrically coherent above the shoulders (nose
    (617, 897), face centroid (625, 920), shoulders y ~1110) — better than
    v3 MediaPipe's nose-on-mid-back — so they stay on the same threshold
    with this caveat recorded, not silently dropped. The gate's face
    presence still comes from MediaPipe (0/450 in 902), and face joints are
    only 6 of 33 in the ok-rate.
  - 890 (close-up, body partly out of frame): body 0.5–8.2, only 6–11/17
    ≥ 2.0 on the close-up frames, 17/17 once the full body is in frame.
  - **Threshold set: raw SimCC score ≥ 2.0** for every joint (body, feet,
    hands, face). `_v` is informational only, mapped so the threshold reads
    0.25 and a confident joint reads 1.0: `v = clip((s − 1.0) / 4.0, 0, 1)`.
  - The first version of the script used 0.3 / 0.5 (a probability scale) —
    WRONG for logits, everything would have passed. Fixed before any pilot
    ran (SCORE_THR = KPT_MIN = 2.0 in `track_rtmw.py`).
- **Speed (measured on this VM, contended — load average ~12, Blender
  rendering + the 903 split agent's own RTMW run in parallel):**
  performance mode (YOLOX-m 640×640 + RTMW-X-L 384×288) = **9.94 s/frame**
  (60 frames of 897, 596.1 s elapsed). At that rate the full 897 clip
  (852 frames) is ~2.4 h and the 8-clip pilot set (~4,640 frames) is ~13 h
  of single-job CPU time. **Balanced mode is NOT a speed win and NOT
  usable uncalibrated:** measured 10.27 s/frame on the same 60 frames —
  the YOLOX-m detector at 640×640 dominates the time in both modes, so
  the smaller pose input saves nothing — and its SimCC scores sit on a
  DIFFERENT scale (897 f0: nose 0.48, body median 0.55 vs performance
  3.35 / 3.41 — ~6x lower for the same joints in the right places), so
  the 2.0 threshold killed every detection (0/60). Balanced needs its
  own survey before it can be used; it is not the pilot mode. Lightweight
  (YOLOX-tiny + RTMW-L-M) is untested — a smaller model, not the highest
  standard. **Pilots run in performance mode.** Performance is also the
  right mode for a free-GPU run (Colab T4), where the same weights run
  in real time.
- **60-frame validation run (897, performance mode, 2026-11-08 ~01:46–01:56
  UTC):** script runs end to end — 60/60 frames with a detection, 0
  frames with none, 0 identity swaps, all 17 body joints + feet + wrists
  present 60/60, face 0/60 (correct — headstand, face on the floor),
  all CSVs written (`v897_pose.csv`, face/hands/regions/params) plus the
  raw JSON. The performance-60 outputs are preserved in
  `video897/rtmw_perf60/` so the balanced run can overwrite `rtmw/` cleanly.
  OPEN: 12 hand detections in those 60 frames were unassigned (hand wrist
  > 0.15 from the RTMW wrist) — most likely feet-as-hands in the headstand,
  or real hands the gate rejected; needs a visual check in the pilot.
  Hands are measured, never gated, so it does not change any gate verdict.
  (v3 found hands in 141/852 frames of 897 overall.)
- **Driver validation (60 frames, `run_rtmw.py`) — two real bugs found
  and fixed before any full pilot ran:**
  1. **Self-loop symlinks:** the driver symlinked video + model files
     into `rtmw/` with a bare basename target, which resolves relative to
     the link's own dir — all 5 links pointed at themselves. `stage_recover`
     crashed FileNotFoundError on face_landmarker.task. Fixed: absolute
     symlink targets in `run_rtmw.py`.
  2. **Poisoned clean from garbage W/H:** the first driver run read the
     video size from the broken symlink and got -1x-1; the clean stage
     then used jump threshold ~0 px and rejected 1414/1980 joints, and the
     gate read ok-rate 0.0 on a good track. The raw track was verified
     smooth by direct measurement (max frame-to-frame jump 52.5 px,
     median 4.8 px, zero jumps over the 133 px bar) — the 0.0 was the
     cleaner's arithmetic on garbage dimensions, not the track. Fixed:
     `run_rtmw.py` now fails loudly if W/H ≤ 0, the poisoned clean/gate/
     overlay were deleted, the pose/face/hands CSVs were restored from
     their .pre-v2 backups, and the re-run's clean is healthy
     (jump_rejected 0, joints_ok 986/1980).
- **Disk quota — BLOCKING (2026-11-08 ~02:17–02:35 UTC):** writes under
  home fail intermittently with Errno 122 "Disk quota exceeded" even
  though `df` shows 47G free on a 150G filesystem — a quota ceiling the
  workspace is hovering exactly at. It flaps: freeing one 5.5 MB file
  restored writes, then they failed again everywhere including
  ~/workspace/ itself. It killed an overlay render mid-encode (OpenCV
  mp4 with no moov atom — 5.5 MB of unwritten video). Mitigation in
  `track_rtmw.py`: final outputs are staged in /tmp first, then copied
  into the video dir with 30×60 s retries, so a quota flap can delay
  landing but never loses hours of tracking. The quota itself is a
  parent/Jay decision — what gets deleted to make headroom (the tree is
  57G in video-mocap alone; failed-unverified is 6.1G, browser_downloads
  6.6G). Pilot agents are briefed to track + gate (small writes) and to
  retry/re-render the overlay when the quota clears.

## 4. Venv regression check

Before: numpy 2.5.4, opencv-python 5.0.0, onnxruntime 1.31.1, rtmlib
0.0.16, mediapipe 1.2.0 — all import cleanly. After the wiring: the v3
MediaPipe stages (FaceLandmarker, HandLandmarker, ImageSegmenter) ran
inside `track_rtmw.py` on the 897 60-frame test and produced valid CSVs
(face 0/60, hands, regions, params — all well-formed, no crashes, no
import errors). That is the after-wiring check for the MediaPipe side:
the rtmlib install did not break it. **Full v3 gate re-run DONE
2026-11-08 ~02:46 (on /tmp copies of 897's v3 CSVs, originals untouched):
verdict PASS, ok-rate 0.792, worst 6.9 l_foot, flicker 0.048 r_heel,
teleports 0, face 43 — EXACT match to the original v897_gate_v2.json.
No regression.**

## 5. Pilot results — before (v3 MediaPipe) vs after (RTMW)

Same meters, same bars. ok-rate / worst joint / foot-bone CV / flicker.

### 897 (pilot clip — forearm headstand, foot-bone CV fail)
- v3: gate PASS (ok 0.792, worst 6.9, flicker 0.048), viewer FAIL foot-bone CV only (l_heel–l_foot 0.645).
- RTMW 60-frame validation (performance, f0–59): 60/60 detections, all body joints present 60/60 — the track EXISTS where v3's was thin. Full-clip pilot (852f) + clean/gate/viewer comparison: [TO FILL — pending the balanced-mode speed measurement, then the full run]

### 898 (2-body fireman's carry — RTMO-m recovered P2, both FAIL)
- v3+RTMO: P1 ok 0.306 worst 17.6 r_ankle; P2 ok 0.152 worst 21.6 r_ear.
- **RTMW DONE 2026-11-08 ~06:51 — both FAIL, but P2 now exists.**
  P1: FAIL, ok **0.261** (v3: 0.306), worst **33.0** r_shoulder
  (v3: 17.6), pose 82/334, face 0, hands 20. P2: FAIL, ok **0.392**
  (v3: 0.152 — 2.6× up), worst **34.7** l_wrist (v3: 21.6), pose
  284/334, face 96 after recovery (42 tracked + 54 recovered),
  hands 52. Both fail on ok-rate AND worst-joint (jitter ~2× worse
  than v3). Flicker PASS both (P1 nose 0.012; P2 r_eye_in 0.048,
  just under 0.05). Teleports clean 0 both (raw P1 183, P2 811).
  Viewer: P1 FAIL (jitter 33.0 only); P2 FAIL (jitter 34.7 + foot
  bones l_heel–l_foot CV **0.831**, r_ankle–r_heel 0.622). Chest line
  0, face zigzag 0, both. Watched 7 sheets: P2's skeleton sits
  correctly on the woman (carrier) in the walk/bend, but **the P2
  label hops bodies** — man's face in the bed close-ups (face mesh
  stable there, no zigzag); **17 identity swaps**, incl. 8
  consecutive f150–157. Detector finds two people on only 31/334
  frames; 302 frames have a single merged detection for two
  entangled bodies. P1 (82/334, no torso/legs) is a sparse leftover,
  not a second person track. Track: attempt 7 completed 334f in
  2,249.7 s (6.74 s/f) once load eased; attempts 1–6 died (restart,
  OOM ×3, quota on log write, restart). Overlays verified: P1
  30,577,040 B SHA `738243d1…`, P2 31,556,447 B SHA `923e1227…`;
  gates verified (P1: "worst-joint 33.0 > 15", "ok-rate 0.261 <
  0.60"; P2: "worst-joint 34.7 > 15", "ok-rate 0.392 < 0.60").
  **Not a retarget source as-is. Identity stability is now the
  blocker, not detection count** — needs a parent decision
  (stricter swap rule, appearance/shape anchoring, or a different
  two-person strategy).

### 900 / 902 / 890 / 894 / 895 / 507
- **895: DONE 2026-11-08 ~04:09 — RTMW did NOT fix it (verified files).**
  Gate FAIL on ok-rate only: **0.228** (v3: 0.329). Pose detected
  185/207 (v3: 173/207); face 13/207 (v3: 38/207); hands 0/207 both.
  Worst cleaned median 5.9 px r_ear (v3: 10.0 r_heel) — steadier.
  Raw teleports 358 (v3: 590), cleaned 0 both. Flicker worst 0.029
  r_eye PASS (v3: 0.039 PASS). Viewer PASS, but vacuous on feet:
  only 5 bones ever measurable, max CV 0.089 (r_hip–r_knee); **no
  ankle–heel or heel–foot bone had both endpoints ok on a single
  frame, so there is NO r_ankle–r_heel CV to compare against v3's
  failing 0.831.** RTMW *detects* feet fine raw (ankles 163–182,
  heels 168–170, feet 160–169 of 207 frames) — they die in cleaning,
  not detection. Clean rejections: mask_rejected **2,243** (v3: 1,767)
  is the killer; jump 155 (v3: 458), bone 386 (v3: 484), out-of-frame
  18 (v3: 177), min-run dropped 644 (v3: 702). Joints ok 1,767/6,831
  vs v3's 2,542/6,831. Watched sheets: f0–14 kneeling NO skeleton;
  f45–59 all fours one thin arm line only; f90–104 lying side small
  hip fragment only; f120–134 lying back NO skeleton; f195–206 boot
  close-up no skeleton. Regions: hip_visible 20, buttock_visible 9
  (v3: 0/0) — the only place RTMW sees more than v3. Track took
  43.7 min at 12.66 s/f (contention); first attempt killed by the
  ~02:5x restart. Overlay `v895_overlay_v2.mp4` 9,671,689 B, SHA
  `4f0adebb…` (verified); gate `v895_gate_v2.json` SHA `17eb6e2b…`
  (verified: verdict FAIL, "pose ok-rate 0.228 < 0.60"). **Not a
  retarget source as-is.**
- **900: DONE 2026-11-08 ~04:44 — RTMW fixed 2 of v3's 3 fail reasons
  (verified files).** Gate FAIL on 1 reason only: ok-rate **0.659
  PASS** (v3: 0.553), worst 10.4 r_wrist PASS (v3: 21.7), knee
  flicker FIXED (r_knee 0.036, was 0.071; l_knee 4 flips, was 13).
  Only failure: **r_elbow flicker 0.056 (14 flips, limit 12) — 2
  toggles over.** Viewer FAIL on the same single reason. Raw
  teleports 80 (v3: 726). Pose detected 253/253 (v3: 246/253);
  first-second pose 30/30 (v3: 23/30); face 74/253 (v3: 72/253);
  hands 243/253 both. Clean: jump_rejected 88, bone_rejected 407,
  mask_rejected 638, joints_ok 5,464/8,349. Segment verdict PASS
  (ok 0.659, worst 10.4, teleports 0). **Foot-bone CV unmeasurable
  in BOTH tracks** — 0 frames where both ends of any foot pair are
  ok (RTMW ankles present 155/85 but ok 0; v3 foot joints present 246
  / ok 0); the clean stage rejects every foot joint, so no foot CV
  exists to compare. RTMW did not fix the feet. Watched 9 of 17
  sheets: skeleton sticks through both turns, never lands wrong;
  three 498 faults absent; back view thin (torso + one leg); facing
  stretch f75–139 fullest (torso, hip line, legs to knees, face mesh,
  hands); hands-up f100–139 shows the flicker visibly — hands there
  but arm bones drop out when raised; end f240+ thins to a lone hip
  line. Face piece unchanged from v3 (same MediaPipe): pucker still
  needs smoothing (four big jumps, same frames); synced blinks still
  there. Track: attempt 3 completed 253/253 in 2,726 s (10.775 s/f);
  attempts 1–2 OOM-killed (exit 137 at ~4.5 min; ~f90–110 after
  22 min). Attempt 3 used `OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
  MKL_NUM_THREADS=2` (same env the 898 pilot used) and survived once
  siblings exited — thread limiting is a survival observation, not a
  proven fix. Overlay `v900_overlay_v2.mp4` 17,597,409 B, SHA
  `093b15b0…` (verified); gate `v900_gate_v2.json` (verified: verdict
  FAIL, "flicker: r_elbow ok toggles 0.056 of frame pairs > 0.05").
  **Not a full-body retarget source as-is (feet unusable, legs stop
  at the knees); usable part is the facing stretch f75–139.**
- **890: DONE 2026-11-08 ~04:45 — gate PASS (narrowly), the first PASS
  (verified files).** Gate PASS, no fail reasons: ok-rate **0.607**
  (2,374/3,909) vs v3 0.408 — passes by 29 joints over the 0.60 bar;
  overall 0.341 (v3: 0.302). Pose detected 211/211 (v3: 195/211,
  129 raw). Worst cleaned median 9.6 l_wrist (v3: 12.1 l_foot). Raw
  teleports 64 (v3: 693), cleaned 0 both. Flicker worst 0.048 l_foot
  (10 toggles — exactly at the 10-toggle limit). Face/hands 42/47
  unchanged (still MediaPipe). First-second pose 30/30. Arm angle
  0.13 s — alive, not T-posed. **Foot-bone CV (viewer, bar 0.5):**
  worst r_heel–r_foot 0.423 (144 frames), l_heel–l_foot 0.272,
  r_ankle–r_heel 0.255; v3's worst was l_heel–l_foot 0.414 but over
  only 23 frames. RTMW did NOT make feet steadier; it made feet
  *exist* far more often at the same wobble. Feet remain the
  wobbliest bones. Viewer PASS, all 15 sheets watched: legs tracked
  solidly f0–119 (the part v3 had "almost no skeleton" in) with one
  thin dropout f85–94; torso enters f120–149, legs stay good, arms
  raised to her hair never drawn; f150–210 best part — torso box
  stable, face mesh from ~f158, hand dots on raised hands — but
  **arm bones (shoulder–elbow–wrist) essentially absent the whole
  clip** (left 15–20 frames, right 0) even with arms fully visible,
  spread wide. No jumps/teleports/flicker visible at sheet scale
  beyond the f85–94 dropout and minor ankle kinks. Track: run 2
  completed 04:32, 2,265.9 s, 10.74 s/f; run 1 died in the ~03:09
  restart, relaunch died silently ~03:52 at f120–150 (suspected OOM,
  6 tracks running). Overlay `v890_overlay_v2.mp4` 15,840,629 B, SHA
  `e0a256f5…` (verified); gate `v890_gate_v2.json` (verified: verdict
  PASS, fail_reasons []). **Legs/hips/torso usable; arms need
  completion (layering/donor) — not a full-body retarget source
  as-is. Pass is marginal on both headline numbers.**
- **902: DONE 2026-11-08 ~07:18 — gate FAIL, but a real 6.5×
  improvement (verified files).** Gate FAIL on 2 reasons: ok-rate
  **0.364** (v3: 0.056; 4,146 ok / 11,386 in-frame joints; 0.28
  overall), flicker l_ear 0.053. Worst cleaned median 9.5 r_heel
  (n=11 only; v3: 8.1 r_eye_out). Teleports clean 0 (1,525 raw, all
  cleaned out). Pose detected 448/450 (v3: 306/450); face 0/450
  both; hands 19 frames (v3: 47). Arm angles L med 60.3° / R 57.4°
  (v3: 74.9° / 80.0°), both-above-60 longest 0.6 s — not frozen.
  Regions hip/buttock visible 133/133 frames (v3: 0/0). First
  second pose 30/30 (locks immediately). Viewer FAIL, single
  reason: **flicker l_ear 24 toggles (limit 22)** — everything else
  passes (chest 0, zigzag 0, teleports 0, worst jitter 9.5 < 15,
  bone CVs ≤ 0.129). The flickering joint is a face joint on the
  back of her head; body joints toggle 8–14 times (all under the
  limit). **Foot-bone CV not measurable for either tracker** —
  viewer finds 7 torso/arm bones, all stable (max 0.129), but zero
  leg bones (no hip–knee / knee–ankle / ankle–heel / heel–foot pair
  ever ok together). Clean rejections: mask 2,856 + min-run dropped
  2,676 + jump 867 + bone 390; joints ok 6,946/14,850. Raw legs are
  wild (knees/ankles raw medians 116–181 px/frame, 142–176
  teleports each); at f300 raw knees sit above the hips (y
  0.57–0.60 vs hips 0.83–0.89, hip scores 1.07–1.33 < 2.0) —
  geometrically incoherent when bent double. Watched all 30 sheets
  + f100/f230 full-res: YES, a visible skeleton on her body now —
  arm bones track shoulders/elbows/wrists and stick while upright
  (f90–164 best: arms + torso + hip dots); **vanishes entirely
  when she bends forward (f225–314: bare frames)** and in the
  opening/close. No leg bones in any watched frame. Face-68 lands
  on the back of her head, geometrically coherent above the
  shoulders (f100 face y 0.326–0.413 vs shoulders 0.434) — better
  than v3's nose-on-mid-back, still a face on the back of the head;
  face joints are only 6 of 33 in ok-rate, nothing dropped. 147/450
  frames have a 2nd (near-duplicate) detection; identity stable, 0
  swaps. Overlay `v902_overlay_v2.mp4` 26,899,441 B, SHA
  `1a95cdb7…` (verified); gate (verified: FAIL, ok 0.364 +
  flicker l_ear 0.053); viewer gate (verified: FAIL, l_ear 24
  toggles). Track: attempt 4 completed in 55 min at 7.4 s/f once
  contention eased; attempts 1–3 killed (reboot ~03:09, silent
  death at f90 ~03:29 suspected OOM, reboot ~05:10 at f300/450).
  **Hardest clip in the set; RTMW does not clear it. A retarget
  would have arms + torso + hips for the upright stretch and
  nothing below the hips anywhere.**
- 894: v3 FAIL ok 0.406, face 354/2072, viewer PASS (thin). RTMW: run3 launched 05:10, reached f180/2072, died silently ~06:03 (NO restart — uptime 1:44; no agent watching; run3 predates the checkpoint patch, nothing salvaged). Run4 died before f30 in the ~07:09 restart. **Run5 launched ~07:13 by me** (checkpointed code, workspace log). 2072f — the long pole. [TO FILL]
- 507: v3 FAIL ok 0.569, worst 6.6 r_wrist, face 258/263, viewer PASS. RTMW: 4 attempts died under contention (max f60); serialized-slot agent's track died before f30 in the ~07:09 restart. **Relaunched ~07:14 by me** (checkpointed code, workspace log). [TO FILL]

## 6. Honest limits

- **KEY FINDING from 895 (first completed pilot): RTMW detects the
  body fine in the raw track, but the v3 person-mask check is now the
  binding constraint.** mask_rejected 2,243 vs v3's 1,767 — RTMW's
  joints land outside the MediaPipe person mask far more often in
  kneeling / all-fours / lying poses, so the unchanged mask check
  throws them out and the cleaned track ends up THINNER than
  MediaPipe's (ok 0.228 vs 0.329). The mask was tuned for MediaPipe
  geometry. Whether the mask check needs rethinking for RTMW tracks
  is a PARENT decision — it is a filter, not the bar, but changing it
  needs an explicit call; until then the other pilots may show the
  same pattern. The next question for the upgrade is the mask, not a
  better pose model.
- [TO FILL: what RTMW still fails on, per clip, watched in motion]
- RTMW is 2D — `_z` is 0.0 in the pose CSVs (same as the RTMO run). The
  3D lift (MotionBERT) still comes after the 2D stage improves.
- Face stays on MediaPipe (468 mesh + 52 blendshapes). RTMW's 68 face
  points only feed the pose CSV's eye/ear/mouth joints.
- SDPose + ViTPose-H remain the Colab-T4 second opinion for any clip
  RTMW still fails — not wired yet.
- **Glue fix 2026-11-08 ~04:00 (895 agent):** `run_rtmw.py` died on
  its first symlink with Errno 122 (quota flap); a `link_retry()`
  helper (30 attempts × 15 s) was added to `run_rtmw.py` only — no
  v3 pipeline files touched. Re-run completed clean.
- **Glue fix 2026-11-08 ~06:30 (898 agent, verified in the files):
  (1) `track_rtmw.py` — P2 could never initialize after frame 0.**
  The identity else-branch let two detections map to the same
  person, so with 1 detection on frame 0 P2 stayed `None` forever
  (0/60 in the f60 checkpoint). Fix: claim persons once per frame,
  then let an unclaimed detection initialize a never-seen person
  (claimed-set logic, "claimed initialises a person never seen
  yet"). Verified: P2 0/60 → 5/12 on a 12-frame test, then 284/334
  full run. **(2) `run_rtmw.py` — 2-person mode had no per-person
  video links.** `stage_recover`/`stage_regions`/`stage_overlay`
  read `v898_P1_h264.mp4` / `v898_P2_h264.mp4` but the driver only
  linked the base video — overlay wrote no file, regions came back
  all-zero, recover was blind. Fix: link per-person videos too.
  Both fixes in the glue scripts only; v3 untouched.
- **Checkpoint authorship correction (2026-11-08 ~07:20):** the
  902 agent's report claims it added checkpointing to
  `track_rtmw.py` after its third kill. That is WRONG — grep shows
  a SINGLE checkpoint implementation (mine: `write_checkpoint`,
  landed ~05:22, general, every 30 frames → `OUT/checkpoint/`).
  The 902 agent's attempt 4 ran on the already-patched script and
  misattributed it; there is no 902-only checkpoint code and no
  "fallback copy to the checkpoint dir" in the file. The agent's
  pilot numbers are verified against files and stand; only the
  authorship claim is corrected.
- **2-person identity stability is a separate blocker (898):** the
  detector merges two entangled bodies into one detection on
  302/334 frames, and the 0.6 swap rule fires 17 times, so labels
  hop bodies. Fixing it needs a parent decision (stricter swap
  rule, appearance/shape anchoring, or a different two-person
  strategy) — not redesigned mid-pilot.
- **903 split agent's separate RTMW script is UNCALIBRATED (audited
  2026-11-08 ~02:55, not mine — do not silently trust its numbers):**
  `video903/splits/track903_rtmw.py` uses balanced mode + SCORE_THR = 0.3.
  Balanced scores sit ~6x lower than performance (897 f0 body median
  0.55 vs 3.41), so 0.3 on balanced is a loose, unmeasured gate — it
  passes weak joints the calibrated 2.0-on-performance threshold would
  reject, and balanced is no faster anyway (10.27 vs 9.94 s/f). The
  903 batting re-track should be re-run (or at least its gate numbers
  re-checked) through the calibrated `track_rtmw.py` (performance,
  threshold 2.0) before its numbers are compared against v3.

## 7. Runtime restarts + silent track deaths (2026-11-08 ~02:45–03:05 UTC)

- **Restart ~02:45 killed all 7 first-round pilot agents** (no live
  runtime handle, no restart checkpoint). Their tracks died with no
  outputs saved — the track script only writes at the end. All 7
  re-spawned with the same briefs.
- **Full-897 track died silently ~02:54.** Log `/tmp/track897_full.log`
  ends 02:54:52, ten seconds after model load: no progress lines, no
  traceback, no error. Process gone. `dmesg` shows NO kernel OOM kill
  — the kill left no trace inside the VM (host-level / cgroup kill is
  the likely cause; not proven).
- **894's original track died silently too** — alive at 3:02 CPU, gone
  minutes later, same pattern (no log error).
- **Second-round spawns:** 890 + 507 errored within minutes on a
  runtime transport failure (`sqlx error: pool timed out while waiting
  for an open connection`) — infrastructure, not their work. Both
  re-spawned (third round for those two).
- **Orphaned tracks survive their agent's death.** 890's track
  (pid 50555, ~924 MB) kept running after its agent errored. 894's
  original track survived the first restart, then died later.
  Replacement agents are briefed to check `ps` first and TAKE OVER a
  running track, never start a second one.
- **Memory finding (measured ~03:03): each track process uses ~1 GB
  RSS** (895: 933 MB, 890: 924 MB, 898: 975 MB). VM total is 7.9 GB,
  with Blender (feet-end render), the 903 split, the recovery sweep
  and Western Heart agents also running. 8 concurrent 1 GB tracks
  will NOT fit — this is the most likely cause of the silent deaths.
  **Decision: 897 is SEQUENCED, not restarted yet.** It runs after the
  short pilots (890/895 ~35 min, 900/507 ~45 min) free memory, rather
  than risking another silent kill or killing a pilot track.
- **Running as of ~03:05:** tracks alive for 895, 890 (orphan),
  898. Agents for 900/902/894 running, tracks launching. 507
  re-spawned. Quota probe ~02:57 succeeded — writes working at that
  moment (the quota still flaps; see §5).

### 507 — BLOCKED on contention (report 2026-11-08 ~03:40, verified)

- Four genuine attempts, all died silently (SIGKILL signature, no
  traceback, no output): attempt 1 died before f30; attempt 2 killed
  by a runtime restart; attempt 3 reached **f60/263 (769 s,
  12.81 s/f)** then died ~03:26–03:27, within ~2 minutes of a Blender
  render starting (pid 8778, ~926 MB RSS); attempt 4 died before f30.
  No gate numbers, no overlay, no viewer verdict — nothing to compare
  against the v3 baseline yet (v3: FAIL ok 0.569, worst 6.6 r_wrist,
  face 258/263, viewer PASS).
- **/tmp is WIPED on a runtime restart — the "track outputs are safe
  in /tmp" fallback is FALSE.** Attempt 2's log is gone entirely, and
  the script only writes at the end, so a mid-run death loses
  everything. Real fix (owed before the serialized runs): checkpoint
  the track to home (periodic partial flush), not /tmp.
- Contention evidence: free memory 147–525 MB with swap in use during
  runs; load average 20–27 on 4 CPUs; VM uptime 33 min (the VM itself
  restarted recently). The pilot needs a SERIALIZED run — 507 alone,
  no other pilot track, no Blender render (~55 min at 12–13 s/f).
  A duplicate 507 agent was briefly live (spawn-order confusion, see
  below); it has been told to HOLD and not launch another track until
  a serialized slot opens.
- **CORRECTION to that report's claim:** the "full 897 pilot
  completed" line is WRONG. The 21 files in `video897/rtmw/` are the
  60-frame validation + driver-run artifacts, all dated 02:14–02:30
  (`v897_pose.csv` 83,502 B = 60 frames, not 852; `v897_rtmw_track.json`
  436 B is from the layout check). The full-897 track did NOT complete
  — it died silently ~02:54 (see above) and is still sequenced behind
  the short pilots.

### 894 — never actually started (corrected 2026-11-08 ~03:41)

- The agent previously believed to be 894's (fef772da) errored on the
  sqlx transport failure at spawn and never did anything; the 507
  report that arrived under agent 41fa012f was correctly 507's (that
  agent IS 507's first re-spawn). `video894/rtmw/` holds only the 5
  symlinks, no track, no outputs. Fresh 894 agent spawned ~03:41
  (926abf87) with the full brief + contention warnings.
- **Spawn-order lesson:** spawn-call return order does NOT match the
  agent→clip mapping. Verify which agent owns which clip from the
  prompt preview in `subagent.list`, never from spawn order.

### Running state ~03:41 (verified by ps)

- Tracks ALIVE: 895 (pid 2140, 8:20 CPU), 890 orphan (pid 3904,
  5:51 CPU), 898 two-person (pid 10977, 1:50 CPU), 900 (pid 11913,
  0:36 CPU). Agents for all four running.
- 902: agent running, NO track process — its track reached f60/450
  then died under contention; agent relaunching.
- 894: fresh agent spawned, track launching.
- 507: on HOLD for a serialized slot (see above).
- 897: still sequenced (see above).

### Update ~03:48–03:50

- **507 hold CONFIRMED:** the hold agent (a87e95f4) completed at
  03:48 reporting WAITING — no 507 track running, nothing launched
  by it, `video507/rtmw/` holds only symlinks. Its watcher had
  already fired `run_rtmw.py --vid 507` and failed harmlessly
  (FileNotFoundError, expected). No live 507 agent now — a serialized
  slot will need a fresh spawn when it opens.
- **898 track died ~03:43–03:50** (pid 10977 gone; it was alive at
  the 507 agent's 03:43 check). Agent 1725f99b showed as interrupted,
  resumed ~03:50, and was told NOT to relaunch into 4 running tracks
  — wait for one to finish and free ~1 GB first.
- **894 track LAUNCHED** (pid 13257, ~03:49) by the fresh agent.
- Tracks alive ~03:50: 895 (10:08 CPU), 890 (7:41 CPU), 900
  (2:21 CPU), 894 (0:16 CPU). Free memory 177 MB.

### Update ~04:10 — first pilot DONE (895), more silent deaths

- **895 DONE ~04:09 (agent fe750cdb): RTMW did NOT fix it — gate
  got worse (ok 0.228 vs v3 0.329), foot-bone test unmeasurable.**
  Files verified by me: overlay 9,671,689 B + SHA `4f0adebb…`
  match the agent's report exactly; gate JSON reads verdict FAIL,
  "pose ok-rate 0.228 < 0.60". Full numbers in the 895 pilot section
  above; key finding (mask check is the binding constraint) in §6.
- **890 track died and relaunched:** pid 3904 (orphan, 7:41 CPU at
  03:50) gone; new pid 15264 at 5:41 CPU ~04:10. Agent 1eb628e8
  monitoring + relaunching.
- **902 relaunched:** pid 16129 at 4:31 CPU ~04:10 (earlier track
  died at f60/450).
- **894 track died ~03:49–04:10** (pid 13257 gone 21 min after
  launch). Agent 926abf87 still running — may relaunch.
- Tracks alive ~04:10: 900 (10:23 CPU), 890 (relaunched), 902
  (relaunched). 898 agent waiting for a slot. 507 on hold. 897
  sequenced.

### Update ~04:45 — second pilot DONE (900), 890 outputs landed, 897 relaunched

- **900 DONE ~04:44 (agent db21f8d7): RTMW fixed 2 of v3's 3 fail
  reasons.** Gate FAIL on 1 reason only (r_elbow flicker 0.056, 14
  flips — 2 over the limit); ok-rate 0.659 PASS, worst 10.4 PASS,
  knee flicker fixed. Viewer FAIL on the same single reason. Files
  verified by me: overlay 17,597,409 B + SHA `093b15b0…` match
  exactly; gate JSON reads verdict FAIL, "flicker: r_elbow ok
  toggles 0.056 of frame pairs > 0.05". Full numbers in the 900
  pilot section above. Survival note: attempt 3 used
  `OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2` and
  survived once siblings exited — thread limiting recorded as a
  survival observation.
- **890 outputs LANDED ~04:37–04:39** (gate `v890_gate_v2.json`
  10,583 B, overlay `v890_overlay_v2.mp4` 15,840,629 B, viewer dir
  present) — track completed after its relaunch. Agent 1eb628e8's
  report owed; numbers not yet verified by me.
- **897 RELAUNCHED ~04:47 by me** (pid 37950, thread-limited env,
  log `/tmp/track897_full2.log`, "Wholebody loaded" confirmed).
  Memory had eased to 1 track running (902) with 2,876 MB
  available — the slot the sequencing was waiting for.
- **894: still only symlinks, no track, no outputs** (~04:45).
  Agent 926abf87 still running.
- **902 track running** (pid 16129, 15:42 CPU ~04:45), rtmw/ still
  empty (writes only at end — expected mid-track).
- **Quota — CORRECTED TWICE (parent-measured): flaky but REAL.**
  Agents keep hitting Errno 122 flaps, but the parent's probes
  right after the restart (1/5/10 MB writes, all succeeded) did NOT
  reproduce it. Then ~05:05 (other lane): the Redux ISO supply hit
  a REAL quota failure — part_ac failed "disk quota exceeded" at
  302,284,800 B, agent stopped as ordered, partial deleted (302 MB
  freed); on disk aa + ab only. df still shows 47 GB free — **the
  btrfs subvolume quota is the binding limit, not device free
  space**, and the ~4 GB Tekken 5 download was running at the same
  time. So the quota is real and load-dependent: it flaps with
  concurrent big writes. Do NOT tell Jay the disk is full, and do
  NOT ask him to delete anything — the parent's standing line.

### Update ~04:55 — third pilot DONE (890, first PASS), 898 relaunched

- **890 DONE ~04:45 (agent 1eb628e8): gate PASS, viewer PASS — the
  first PASS.** Files verified by me: overlay 15,840,629 B + SHA
  `e0a256f5…` match exactly; gate JSON reads verdict PASS,
  fail_reasons []. Full numbers in the 890 pilot section above.
  Tally so far: 895 FAIL (worse), 900 FAIL (1 reason, close), 890
  PASS (narrow). Pattern so far: RTMW fixes legs/torso/pose
  detection, does NOT fix feet (wobble persists, or unmeasurable),
  and arms vanish when raised.
- **898 track RELAUNCHED** (~04:55, pid 38934, 2-person mode) by
  the resumed agent — it took the slot 895 + 900 finishing opened.
- **897 running** (pid 37950, 0:34 CPU ~04:55); **902 running**
  (pid 16129, 17:02 CPU). Three tracks alive; free memory 246 MB,
  available 870 MB — tight again. 894's agent may still relaunch
  (4th track).
- 507 on hold for a serialized slot.

### Update ~05:05 — 894 agent errored on transport (again), re-spawned with wait order

- **894 agent 926abf87 ERRORED ~05:04 on the sqlx transport
  failure** (same runtime DB pool timeout that killed the 890/507
  agents) — no report delivered. Its track had already died
  ~03:49–04:10; `video894/rtmw/` still holds only symlinks. Two
  894 agents now lost to transport errors, zero 894 outputs.
- **894 re-spawned ~05:05 (agent e6b9e264)** with an explicit
  WAIT-FOR-SLOT order: 3 tracks running (902, 897, 898) at ~165 MB
  free — do NOT launch a 4th; wait for one to finish, then launch
  with the thread-limited env.
- **897 progressing** (log `/tmp/track897_full2.log`): f30/852
  (383 s, 12.78 s/f), f60/852 (821 s, 13.69 s/f), P1 detected.
  Slower than the ~10 s/f estimate — contention.
- Tracks alive ~05:05: 902 (21:12 CPU), 897 (4:25 CPU), 898
  (3:41 CPU). Free 165 MB, available 1,053 MB.

### Update ~05:22 — SECOND restart killed everything; checkpointing FIXED in the script

- **Runtime restart ~05:09 (uptime 1 min at 05:10) killed ALL
  tracks and wiped /tmp again.** Lost: 902 at 330/450 (73% done),
  897 at f60/852 (my pid 37950 — its log is gone with /tmp), 898
  at 60/334, plus other lanes' v3 pipelines (899/901/904/2112).
  Zero outputs from any of them — the script only wrote at the end.
- **894 run3 LAUNCHED 05:10 by agent e6b9e264 (progress report,
  not final):** pid 2160, f30/2072 at 377 s (12.55 s/f), P1
  detected, ETA ~7.2 h → done ~12:25 UTC. It followed the
  wait-for-slot order (0 tracks running at launch — the restart had
  killed the others) and logs to the WORKSPACE
  (`video894/RTMW894_TRACK3.log`), not /tmp. Agent is marked
  completed on its progress report — the track runs detached; if it
  dies, a fresh takeover agent is needed.
- **898 + 902 relaunched by their agents ~05:10** (pids 2014,
  2137). Machine back to 3 tracks. **897 HELD on the 894 agent's
  recommendation** (a 4th track at ~1 GB available is the exact
  condition that killed earlier runs) — relaunch when 902 finishes
  (~06:40; it restarts from frame 0, 450f ≈ 1.5 h).
- **CHECKPOINTING IMPLEMENTED + TESTED (~05:22, me):**
  `track_rtmw.py` now flushes accumulated rows to
  `OUT/checkpoint/` (home disk, NOT /tmp) every 30 frames, same
  filenames as the finals — a killed run leaves a salvageable
  snapshot (copy checkpoint/* over OUT/, run run_rtmw.py). The
  flush is wrapped so it can NEVER kill the track (any error is
  printed, tracking continues). Standalone test passed: all 8 files
  written correctly (pose CSV header + rows verified, track JSON
  frames 60 / checkpoint True); failure path verified (unwritable
  OUT prints and continues, no exception escapes). Syntax OK.
  Running tracks (898/902/894) already imported the old code and
  are unaffected; the 897 relaunch will be the first checkpointed
  run. No resume-from-checkpoint yet — salvage only.
- 507 still on hold for a serialized slot.

### Update ~06:53 — fourth pilot DONE (898), 902 outputs landed, 894 run3 died, all three remaining launched

- **898 DONE ~06:51 (agent 1725f99b): both FAIL.** P1 ok 0.261
  (worse), P2 ok 0.392 (2.6× up) — but jitter ~2× worse than v3
  and the P2 label hops bodies (17 swaps). Files verified by me:
  overlays 30,577,040 B + 31,556,447 B with SHAs matching exactly;
  gates read FAIL with the reported fail reasons. Full numbers in
  the 898 pilot section above; the two glue fixes (identity init,
  per-person video links) are verified present in the files and
  recorded in §6. Tally so far: 895 FAIL (worse), 900 FAIL (1
  reason), 890 PASS (narrow), 898 FAIL (both). **Checkpointing
  proven in production:** the 898 run used the checkpointed code;
  checkpoints landed from f90 on (f30/f60 writes failed on quota).
- **902 outputs LANDED ~06:50** (gate + overlay). Gate verified
  from file: FAIL, ok-rate 0.364 (v3: 0.056) + flicker l_ear 0.053.
  Agent's full report + viewer verdict still owed.
- **894 run3 DIED ~06:03** (log mtime, last line f180/2072) —
  NO restart (uptime 1:44 at 06:52), silent kill, no agent
  watching, run3 predates the checkpoint patch so nothing was
  salvaged. **Run4 agent spawned ~06:53** (checkpointed code,
  workspace log).
- **897 RELAUNCHED ~06:53 by me** (pid 26436, thread-limited,
  checkpointed code, workspace log
  `video897/RTMW897_TRACK2.log`) — machine was empty, the slot the
  sequencing waited for.
- **507 serialized-slot agent spawned ~06:53** (checkpointed code,
  workspace log). Three tracks now launching (897, 894, 507) — the
  working set that has survived before.

### Update ~06:57 — 894 run4 + 507 launched; 897 flying; a 4th track appeared

- **894 run4 LAUNCHED ~06:54 (agent a091fe10, progress report,
  track runs detached):** pid 27087, performance mode, workspace
  log `RTMW894_TRACK4.log`. Agent confirmed checkpointing + the
  898 identity fix are present in the script, threshold unchanged.
  ETA 7–9 h; first checkpoint f30 expected ~07:00–07:02.
- **507 LAUNCHED ~06:54** (pid 27149) by its agent (76e0642d,
  still running).
- **897 at f30/852 in 64 s (2.13 s/f)** — far faster than the
  12–13 s/f measured under contention. Whether it holds as the
  other tracks load is unproven; watch the next checkpoint lines.
  (Log: `RTMW897_TRACK2.log`, workspace.)
- **A FOURTH track appeared: video 2504** (pid 27809, 416 MB and
  growing, `--persons` mode) — another lane's job (new Mum Liam
  reel), not mine to stop. Memory at launch of the three: 134 MB
  free, 392 MB available, swap in use. Four ~1 GB tracks on this
  box is the exact condition that has killed tracks before — the
  three pilot agents have their report-and-relaunch-once orders.

### Update ~07:15 — THIRD restart; spawning broken; running the last three pilots myself

- **THIRD runtime restart ~07:09 (uptime 1 min at 07:10) killed
  all four tracks and wiped /tmp.** 507's agent errored on the
  sqlx transport failure at 07:04:57 as the restart began. Lost:
  897 at f30+ (only the f30 checkpoint survived), 894 run4 before
  f30, 507 before f30, 2504 early.
- **Checkpointing PROVEN by the restart: 897's f30 checkpoint
  survived intact** (8 files in `video897/rtmw/checkpoint/`,
  track JSON frames 30, checkpoint True). 894/507 had no
  checkpoint (died before f30). The checkpoint system works; the
  gap is only that a run dying before its first f30 flush still
  loses everything.
- **Agent spawning is BROKEN post-restart:** both re-spawns
  (894 run5, 507) failed twice with "database error: subagent
  reservation owner is terminal or structurally invalid:
  parent=716fc458-…". My session can still act (exec, files) but
  cannot spawn children. **Fallback: I am running the remaining
  pilots directly via nohup, as I already run 897** — tracks
  launched by me, downstream stages + viewer + report sections
  done by me in follow-up turns.
- **897 relaunched ~07:10 by me** (pid 2155, thread-limited,
  checkpointed code, workspace log `RTMW897_TRACK3.log`).
- **894 run5 launched ~07:13 by me** (pid 2421, thread-limited,
  workspace log `RTMW894_TRACK5.log`).
- **507 launched ~07:14 by me** (pid 2645, thread-limited,
  workspace log `RTMW507_TRACK2.log`) — first launch failed on my
  own bug (wrong working directory: python couldn't find
  `track_rtmw.py` under /home/hatch); relaunched with the correct
  cd, model loading confirmed in the log.
- **Four tracks running ~07:15:** 2504 (other lane, 862 MB), 897
  (993 MB), 894 (865 MB), 507 (523 MB and growing). Free 278 MB,
  available 649 MB. 897's s/f is back to ~12 s/f under 4-track
  contention (no f30 line yet at ~4 min in) — the 2.13 s/f was the
  low-contention rate.
- **902's agent (ad66eb39) still running** — its full report +
  viewer verdict on 902 still owed. Tally: 895 FAIL (worse), 900
  FAIL (1 reason), 890 PASS (narrow), 898 FAIL (both), 902 gate
  FAIL (viewer owed).

### Update ~07:22 — fifth pilot DONE (902), all four tracks alive, 897 slow

- **902 DONE ~07:18 (agent ad66eb39): gate FAIL, viewer FAIL —
  but a real 6.5× improvement.** ok 0.364 (v3: 0.056); viewer FAIL
  on l_ear flicker 24 toggles (limit 22) only. A visible skeleton
  exists and sticks while upright; vanishes when bent forward;
  legs never usable. Full numbers in the 902 pilot section above.
  Gate + overlay verified by me earlier; viewer gate verified now
  (FAIL, l_ear 24 toggles). Tally: 5 of 8 done — 895 FAIL (worse),
  900 FAIL (1 reason), 890 PASS (narrow), 898 FAIL (both), 902
  FAIL (improved). Remaining: 897, 894, 507, all tracking now.
- **All four tracks alive ~07:20:** 2504 (3:43 CPU), 897 (3:00),
  894 (2:21), 507 (1:42). Free 228 MB, available 977 MB.
- **897 at f30/852 in 468 s (15.61 s/f)** under 4-track
  contention — at this rate ~3.7 h. 894/507 have no f30 line yet
  (on pace, slow). 894 run5 + 507 are the first runs on the
  checkpointed code from launch, so a death now loses at most 30
  frames.
