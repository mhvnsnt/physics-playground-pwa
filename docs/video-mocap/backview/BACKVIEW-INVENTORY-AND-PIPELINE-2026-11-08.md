# Back-view mocap — inventory + stronger pipeline (2026-11-08)

Jay's order, replying to the video 2505 overlay: get a stronger back-view mocap
pipeline from the top industry standard and redo all the back-view clips that fail.

## STEP 1 — Inventory (read from each clip's own gate JSON + rollout, 2026-11-08)

Every clip below is gate FAIL on the v3 MediaPipe pipeline. `nose n=` is the
cleaned-track count of pose-nose detections — on a back-to-camera clip a high
nose count IS the face-hallucination defect (the nose is drawn onto the back).

### The back-view FAIL queue (11 clips)

| Clip | Frames | Gate FAIL reason | ok-rate | Pose | Face | The failure, exactly |
|---|---|---|---|---|---|---|
| **2505** | 262 | flicker l_elbow 0.069 | 0.659 | 255/262 | 0/262 | PROOF CLIP. Pure back, whole clip. Nose n=242 (hallucinated onto back, y 0.31–0.38 shoulder-blade level). Legs: l_knee n=34 only; no r_knee, no ankles/heels/feet. Hip/buttock regions visible 28f. |
| **902** | 450 | ok-rate 0.056 | 0.056 | 306 | 0 | Pure back, dim bedroom, extreme close-up, low angle. Skeleton barely ever "ok". Nose n=58. |
| **2110** | 341 | ok 0.429 + l_ear flicker 0.059 | 0.429 | 297 | 51 | Pure back, close-up hip/twerk. Nose n=191. Real face zigzag in 51 frames f47–121. |
| **2111** | 1338 | ok-rate 0.313 | 0.313 | 1162 | 77 | Pure back, extreme close-up, low angle. Longest clip (44.6 s). Nose n=711. Knees n=40/10, heels ~10. |
| **888** | 380 | ok-rate 0.18 | 0.18 | 99/380 | 0 | Pure back, kneeling on bed, buttocks fill frame. Pose detected only 99 frames. Nose n=43. |
| **2503** | 568 | ok-rate 0.321 | 0.321 | 488 | 0 | Pure back, full-body walking/dancing outdoors. BEST leg presence of the thin ones (knees ~200, ankles ~100, heels ~80). Nose n=118. |
| **904** | 214 | flicker r_pinky 0.052 only | 0.828 | 214 | 214 | Back f11–213 (face over shoulder). CLOSEST TO PASSING. Legs end at knees (ankle n=10). |
| **2112** | 278 | flicker l_heel 0.061 only | 0.628 | 277 | 10 | Mixed views — back only f65–157. Legs well tracked (knees 246/229, ankles 240/243). Second-closest. |
| **900** | 253 | worst-joint median 21.7 + ok 0.553 + r_knee flicker 0.071 | 0.553 | 246 | 72 | Mixed. Back-view windows draw almost nothing; front window draws face + arm. Knees flicker. |
| **898** | 334 | P1 ok 0.306 / P2 ok 0.152 (+ worst-joint median 17.6/21.6) | — | P1 267 / P2 172 | P1 102 / P2 0 | Two-person carry. Back-view bed stretch: both skeletons near-absent. Multi-person — needs per-person RTMW, not a single track. |
| **893** | 1642 | ok-rate 0.532 | 0.532 | 1630 | 1093 | Mixed. Split-screen defect is the main fault (tracker locks the RIGHT panel, never the left). Back-view sections f240 + f1320 only. Needs per-panel re-tracking first. |
| **899** | 450 | ok-rate 0.357 | 0.357 | 364 | 218 | Partial back — turns back to camera near the end only. Mostly extreme low-angle front close-up. Knees n=14, heels ~20. |

### Checked and EXCLUDED from the back-view queue

- **2113** — NOT back-view. Three-shot montage: Shot A woman walks TOWARD camera (front), Shot B a man, Shot C men doing push-ups. Different failure (missed cuts + montage), not a back-view tracker problem.
- **895** — NOT back-view. Kneeling wrapping a gift → on all fours → lying on her back → hip close-up. Folded/occluded-pose failure, not back-view.

### The three failure families (measured, not guessed)

1. **Legs dropped (the content itself).** On pure-back clips MediaPipe loses
   knees/ankles/heels/feet: 2505 has no r_knee and no feet at all; 888's pose
   is detected in only 99/380 frames; 2111's heels appear in ~10 frames.
   The hip/twerk motion — the actual content — is what goes untracked.
2. **Face hallucinated onto the back (the 902/2505 defect).** MediaPipe Pose
   always outputs 33 landmarks, so it puts a nose/ears on the torso:
   2505 nose n=242/262 at shoulder-blade height, 902 face landmarks on her
   back, 2110 face zigzag. These points must never enter a retarget.
3. **Flicker-only near-misses.** 904 (r_pinky 0.052 vs bar 0.05) and 2112
   (l_heel 0.061) fail on ONE toggle — the body is mostly there, the
   tracker just can't hold one joint steady.

## STEP 2 — The stronger pipeline: RTMW-X-L, performance mode (already wired)

### Verdict

**RTMW (OpenMMLab, rtmlib 0.0.16 Wholebody, mode=performance = RTMW-X-L)
is the strongest back-view tracker available free — and it is already wired
in this repo.** No new tool needs buying or building; the work is running
the clips already tracked by MediaPipe through the RTMW route, with one
pipeline-level face rule added (below). Our own code stays thin glue.

### Evidence

| Model | Whole-body AP | Licence | Runs here | Back-view verdict |
|---|---|---|---|---|
| **RTMW-X-L (chosen)** | **70.2** (COCO-WholeBody V1.0, 384×288) | Apache 2.0 | CPU ONNX (wired) + Colab T4 | Best free whole-body tracker. Foot AP 79.6. Detector-first: no person box → no skeleton. |
| DWPose-l | 66.5 (same benchmark) | Apache 2.0 | CPU ONNX (one flag away, mode=balanced) | Faster, less accurate. Practitioners: RTMW-x better on arms/hands/feet — exactly the failing joints. Fast alternative only. |
| ViTPose-H | body 79.1; whole-body ~60 | Apache 2.0 | GPU only (2–8 fps CPU) | Better on COCO body, worse on whole-body 133, unusable on this CPU box. Second opinion on free GPU only. |
| SDPose (2025) | whole-body 71.5–72.8 | MIT code, weights OpenRAIL-M caveat | GPU only (~1B params) | Close to RTMW, not decisive; weight-licence caveat. Second opinion on free GPU only. |
| Sapiens / Sapiens2 | best dense face | CC BY-NC 4.0 | — | BLOCKED (licence). |
| YOLO26-pose | 17 pts | AGPL-3.0 | — | BLOCKED (licence). |
| OpenPose | 18/25 | non-commercial | — | REJECTED already. |
| MediaPipe Pose (v3 baseline) | 33 pts | Apache 2.0 | CPU | Kept for face/hands only. The failure: it MUST output 33 landmarks, so it hallucinates them onto the body from behind. |

Sources: RTMW paper (COCO-WholeBody table — RTMW-x 70.2, RTMW-l 70.1,
DWPose-l 66.5, same input size); local TRACKER-UPGRADE-REPORT-2026-11-07
(measured score survey + 60-frame validation on this VM); 2026-11-08 web
check (RTMPose/DWPose comparisons, forasoft 2026 guide, alphaxiv RTMW page).
No back-view-only benchmark exists in the field — COCO-WholeBody's 14
training datasets include rear views, and no vendor publishes a rear-view AP.

### Why RTMW fixes the back-view failures (mechanism, not marketing)

1. **Detector-first kills the hallucination family.** RTMW runs a person
   detector (YOLOX-m) first and estimates pose only inside a detected box.
   MediaPipe Pose is a tracker that always returns 33 points — on 902 it
   drew a face on her back; on 2505 it drew a nose on her shoulder blades
   in 242/262 frames. When RTMW finds no person, it draws nothing — which
   is the honest answer for an empty/occluded frame.
2. **Feet are a strength, and feet are the missing content.** RTMW foot AP
   79.6; the 897 GPU proof is the measured case: MediaPipe viewer FAIL on
   foot-bone cv 0.645 → RTMW viewer PASS at 0.386, skeleton held on her
   feet through the whole headstand straddle.
3. **SimCC confidence is the real gate (measured locally, not guessed).**
   RTMW scores are raw SimCC logits, NOT probabilities. Local survey
   (19 sampled frames): present body joints ≥2.0; threshold set to
   **SimCC ≥ 2.0** for every joint. Balanced mode is NOT usable
   uncalibrated — its scores sit ~6x lower and the 2.0 threshold kills
   every detection. Proof runs in **performance mode only**.
4. **Face-from-behind: reduced, not eliminated by threshold alone —
   measured caveat.** On 902 (face absent the whole clip) RTMW face-68
   median scores 1.5–2.9 OVERLAP 897's present-face scores (1.3–2.1), so
   no threshold separates present from absent face points. BUT the RTMW
   face points on 902 sit on the back of her head, geometrically coherent
   above the shoulders — far better than MediaPipe's nose-on-mid-back.
   So the pipeline adds a **face-suppression rule** (thin glue, in the
   driver, not a new tracker):
   - MediaPipe FaceLandmarker stays the face-presence authority: face 0
     frames (2505: 0/262, 902: 0/450, 888: 0/380, 2503: 0/568) means no
     frontal face exists in the clip.
   - When face-mesh is 0 AND RTMW pose-face points sit below the
     confidence bar, drop pose nose/ears/eyes/mouth from the drawn
     skeleton AND from the ok-rate — they are not body evidence.
   - Never run face-recovery on a back-facing clip: recovery invents a
     face where none is visible. Face joints are measured, never gated,
     so a face hallucination can neither pass nor fail the body verdict
     silently.
   - The gate's face presence still comes from MediaPipe (0 in the pure
     back clips), and face joints are only 6 of 33 in the ok-rate.

### What is NOT the answer

- **DWPose as the daily driver:** faster, but 66.5 vs 70.2 whole-body AP,
  and weaker exactly on arms/hands/feet. Stays one flag away.
- **A "back-view prior" or SMPL-based fitting:** no free back-view prior
  exists, and SMPL/FLAME/BFM are BANNED (licence bans porn use) — no
  SMPL-based fitting anywhere in this pipeline.
- **Lowering a bar:** the 0.6 ok-rate bar, the 0.05 flicker bar and the
  0.5 bone-cv bar stand. 904 and 2112 are flicker-only fails — they pass
  only if the stronger tracker actually holds the joint, never by
  moving the bar.
- **Hand-building a tracker:** banned by Jay's rule. RTMW is the best
  existing version, wired in fully; our code is the wrapper, the
  threshold, and the face rule only.

### CPU cost + queue state (2026-11-08 ~10:47 CST)

- Performance mode on this VM, measured contended: **9.94 s/frame**.
  2505 (262f, 1 person) ≈ 45 min contended, less uncontended.
- **The CPU slot is TAKEN right now:** the 2504 group track resumed on
  CPU at ~10:46 (pid 77780, `--device cpu --persons 4 --resume
  checkpoint-repaired-f171`, 1800 frames left, ~11 h). ONE CPU track at
  a time — the 2505 proof queues behind it and takes the slot the moment
  2504's process exits. A proof worker is spawned to wait, claim, run,
  and report; it must not fight 2504 for CPU.
- RAM is 499 MB available — marginal. The proof worker runs the track
  with checkpointing, so a reboot/OOM resumes instead of restarting.

## STEP 3 — Proof plan (2505 first, then the queue one at a time)

**Proof command (fresh track, 1 person, CPU):**

```
~/workspace/video-mocap/venv/bin/python track_rtmw.py --vid 2505 \
  --mode performance --device cpu --persons 1 --max-frames 262 \
  --out-dir /home/hatch/workspace/video-mocap/video2505/rtmw
LD_LIBRARY_PATH=~/workspace/video-mocap/lib
```

Then `run_rtmw.py --vid 2505` (clean → recover → regions → overlay →
gate; pose_recover skipped — it would re-run MediaPipe pose and corrupt
the RTMW track), then the 60 Hz viewer, then WATCH the overlay end to
end. Deliverable: `ROLLOUT-2505-RTMW-2026-11-08.md` + INDEX-UPDATE.md.

**Pass bar for the proof (same bars, no lowering):** legs held
(knees/ankles/heels present through the clip, not just dots), no
face-on-back in the watched overlay (nose/ears absent or on the head,
never on the torso/buttocks), flicker under 0.05, gate + viewer both
PASS. If 2505 does not genuinely improve, the rollout stops and the
report says so — the second opinion is then SDPose/ViTPose-H on free
GPU when the Colab quota resets, not a bar change.

**Rollout order after a passing proof** (closest-first, one clip at a
time, each with gate + overlay + viewer + watched verdict):

1. 904 (flicker-only, ok 0.828) — 2. 2112 (flicker-only, ok 0.628) —
3. 2503 (best legs) — 4. 2110 — 5. 888 — 6. 902 — 7. 2111 (longest) —
8. 900 — 9. 899 — 10. 898 (multi-person, per-person RTMW) —
11. 893 (per-panel re-track first — split-screen defect is separate).

**Proof worker:** spawned 2026-11-08 ~10:47. Brief: poll for the CPU
slot every 5 min; claim it with `~/workspace/video-mocap/CPU-TRACK-CLAIM.txt`;
run the 2505 proof above; resume from checkpoint on any death; gate +
overlay + viewer + watched verdict; report back with the numbers and
what was seen. It does NOT start while 2504 (pid 77780) is running.
