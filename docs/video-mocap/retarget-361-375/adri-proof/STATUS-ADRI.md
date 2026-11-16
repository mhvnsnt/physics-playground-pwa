# Adri visual proof pack — STATUS-ADRI.md

Side-chat Adri lane, 2026-11-05. One character (Adri), one lane.
Main chat's Adri-100% coordinator, Kimiko fix, Pond coordinator, Colab
image route, video batches, body-mocap backfill: NOT touched.
No repo push in this job. Nothing here is delivered to Jay as finished
until the GPU test video is watched frame by frame.

## 1. Back / front classification — verified from each clip's own REPORT.md

Checked 2026-11-05 from `~/workspace/video-mocap/videoNNN/REPORT.md`.
Where a report's content section was still PENDING, the clip's own
check frame was viewed (not guessed). "Back/front" = which side of the
woman the SOURCE camera sees — the render camera is placed to match.

| clip | frames keyed | class | evidence |
|---|---|---|---|
| v362 whole | 397 | MIXED (back → front) | REPORT: "bent-over back-to-camera posing then standing facing camera and walking" |
| v363 segA | 180 | FRONT | REPORT content pending; check_0.jpg viewed: woman facing camera, posing/turning indoors |
| v365 whole | 535 | BACK | REPORT: "crouched and kneeling back-to-camera posing… face away/profile throughout", face 0/556 |
| v366 whole | 448 | FRONT | REPORT: "full-body dance in a bathroom… close-up to camera at the end" |
| v367 whole | 578 | FRONT | REPORT content pending; check_288.jpg viewed: mirror selfie, restroom, phone in hand |
| v368 whole | 661 | MIXED (front → back) | REPORT: "gym dumbbell squat + overhead press, front camera then back camera"; face is front segment only |
| v369 whole | 184 | BACK | REPORT: "back-to-camera squat hold indoors. Face NOT VISIBLE, hands NOT DETECTED" |
| v370 s01 | 36 | FRONT (near-static) | SHOTS.md: mirror selfie, front, phone in hand |
| v370 s02 | 28 | FRONT (near-static) | SHOTS.md: mirror selfie, second take |
| v370 s03 | 18 | FRONT (near-static) | SHOTS.md: mirror selfie, third take |
| v370 s04 | 26 | BACK | SHOTS.md: outdoor street walk, back view, walking away |
| v370 s08 | 21 | BACK | SHOTS.md: back view placing sticky notes on a wall (keyed 21 of 44 pose rows) |
| v370 s10 | 39 | BACK (shadow proxy) | SHOTS.md: shadow walk outdoors; pose rows track the shadow figure |
| v371 whole | 363 | FRONT | REPORT: "walking toward camera, turning, posing"; face away at start/end, visible mid-clip |
| v372 whole | 451 | FRONT | REPORT content pending; check_225.jpg viewed: facing camera, full-body dance indoors |
| v374 whole | 226 | MIXED (back throw → walk) | REPORT: "back-to-camera throw at target, then walk to target"; face front segment at start only |
| v375 part1 | 938 | BACK | REPORT: "living-room dance, mostly back-to-camera"; face 0/1879 |
| v375 part2 | 939 | BACK | same clip, frames 940–1878, chunked — never presented as one whole clip |

Render order per the redirect: BACK first (365, 369, 375 part1+part2),
then FRONT (363 segA, 366, 367, 371, 372), then MIXED (362, 368, 374),
then 370 shots last (s01/s02/s03 near-static, labelled so).

## 2. MEASURED DIAGNOSIS — the baked retargets do not do the source motion

Measured 2026-11-05 straight from the baked GLBs' RETARGETED animation
data (script `/tmp/bone_motion.py`, quaternion→matrix, sign-invariant,
so quaternion sign flips cannot fake motion). Checked on v369 (back
squat hold), v372 (dance), v366 (dance) — same pattern in all three.

- **Only 12 of 727 bones rotate more than 1 degree from frame 0.**
  The other ~715 bones are frozen. The 12 are: one upper arm, one
  forearm, one thigh, one shin per side (mixed), spine.001/.003,
  neck, head. No other bone moves.
- **The moving bones mostly TWIST around their own long axis.**
  v369 thigh: two alternating quaternions 137.5 deg apart, rotation
  axis (-0.09, 0.996, 0.015) = the bone's own long axis (child offset
  direction (0,1,0)). The knee joint does not move at all from the
  twist. Max single-step jumps 100–180 deg frame-to-frame (1/15 s) —
  physically impossible as smooth motion; these are 2D-angle flips,
  not performed movement.
- **v369, measured (184 keys): knee bend 4.6 deg, constant, all frames
  (0 = straight leg). Arm angle from vertical 41.8 deg, constant, all
  frames (the rest A-pose angle). Hip height 1.022–1.123 m (0.101 m
  range — the hips bob/slide, they do not squat). Hip X travel
  -0.086…+0.070 m. Spine/neck/head twist up to ~70 deg.**
- **The source DOES squat.** v369 pose CSV, 184 detected rows: hip_y
  0.661 → 0.73 (hips drop ~0.10 of frame height), hip–knee vertical
  gap min -0.105 (hips below knees = deep squat). The retarget kept
  the hip drop as root translation but never bent the knees or flexed
  the hips — the 2D-plane proxy maps the motion to twist + slide,
  not to swing/flexion.
- **Kiriko's v369 is the same motion, same numbers.** Same 12 bones,
  same angles (137.5 / 95.0 / 82.8 / 70.8 / 69.8…), same means. The
  pixel-diff gap in the old demos (Adri 0.5–1.1 vs Kiriko 1.7–2.6) is
  a rendering/silhouette difference, not different bone motion.
- **What the model actually does in these 18 clips:** hips slide and
  bob (0.10–0.29 m), spine/head twist (up to ~70 deg), limbs twist
  around their long axes with frame-to-frame flips. Legs stay
  straight, arms stay at rest angle. A squat renders as a standing
  woman turning; a dance renders as a standing woman twisting.

**Consequence, stated plainly:** bright textured GPU re-renders of
these GLBs will be bright, textured videos of a model who mostly
stands, twists and slides — NOT of Adri doing the source motion.
They are honest proof of what the retarget actually contains, and
visual evidence of this diagnosis. They must NOT be presented to Jay
as "Adri doing the squat / the dance" until the retarget pipeline is
fixed to drive swing/flexion instead of twist (that fix is NOT this
lane — do not re-bake retargets here; it belongs to the retarget
pipeline / main's coordinator). The full 18-clip GPU run waits on
the parent's call after the v369 test.

## 3. GPU test package — READY, sign-in needed (parent runs the browser)

Job 1 is proven: Adri 143 face video, Colab, `device_used:
"GPU:CUDA"`, 153/153 frames, 384x384, 24 samples, 3710 s total,
24.25 s/frame, mp4 on disk (`video143/animation/adri/adri_face_test.mp4`,
153 frames, 6.375 s, ffprobe-clean). Surgery "none" won; full surgery
died exit 137 nine times. No GPU job is running from this VM right now
(no Blender running at package time; main's v301 Blender finished);
the browser-side Kaggle/Colab session state must be confirmed by the
parent before starting — one GPU job at a time, do not fight main's
GPU coordinator.

**Test job: v369 BACK view, 12 frames, 480x480, Cycles GPU, 24 samples,
denoise, bright white world + sun, back camera (+Y side).**

Files (all staged, nothing uploaded by this job):
- `~/workspace/free-gpu-work/render_retarget_gpu.py` — NEW GLB render
  script (import GLB → RETARGETED action → bright world → full-body
  camera front/back → Cycles GPU probe → honest GPU_RENDER_LOG).
  Smoke-tested locally, 1 frame, CPU, 8 samples, 12.6 s: import 8.6 s,
  action `RETARGETED_v369_whole_adri` range (1.6, 294.4), camera back
  at (0.0, 4.492, 1.105), frame saved. That 1 frame is a script
  validation only, NOT a render and NOT the deliverable.
- `~/workspace/free-gpu-work/kaggle_adri_retarget_v369.ipynb` — Kaggle
  notebook, 9 cells (7 code), same structure as proven Job 1.
- `~/workspace/free-gpu-work/colab_adri_retarget_v369.ipynb` — Colab
  twin, /content paths.
- `~/workspace/free-gpu-work/kaggle-upload/adri-retarget-v369/` —
  v369 GLB split into 9 parts of 10 MB (part_aa…part_ai).
  GLB: `v369_whole-adri-retarget.glb`, 90,974,092 B,
  SHA-256 `b02f573a55218793f4508fb64217d393c13e76fabaf03c46b54ce01462efa57f`.
  Reassembly verified locally (cat parts → same SHA).
- Smoke frame (CPU, 1 frame, back view, bright, textured):
  `adri-proof/v369_back_smoke_cpu_1frame.png` — viewed: her BACK,
  bright plain background, skin texture (not clay), full body in
  frame — and STANDING, not squatting, at action frame 92 (midpoint).
  This is the visual confirmation of section 2.

**Exact sign-in step for the parent (browser, Jay's sign-in via secure
flow — never a password in chat, never store codes):** sign in to
Kaggle as Mars FMMG (the verified account from Job 1; Kaggle first,
Colab second), open a NEW Private notebook, Settings → Accelerator
GPU, Internet ON, upload `kaggle_adri_retarget_v369.ipynb`, the 9
parts, `render_retarget_gpu.py`, `assemble_video.py` into
`/kaggle/working/`, run cells top to bottom. Cell 1 must show an
NVIDIA GPU in nvidia-smi; the render log must say
`device_used: "GPU:CUDA"` (or OPTIX). Download `render.mp4` +
`render_log.json` into `adri-proof/` as `v369_back_gpu_test.mp4` +
`v369_back_gpu_test_render_log.json`, THEN run the cleanup cell and
confirm the deletion. If Kaggle queues or fails, use the Colab twin.

**Expected GPU time (estimate only, never a claim):** Job 1 measured
24.25 s/frame at 384px/24 samples on Colab T4. 12 frames at 480px/24
samples ≈ 6–10 min. Report the real number from render_log.json.

## 4. What is NOT done (owed, in order)

1. GPU test run of v369 back view (blocked on the browser sign-in above).
2. Watch the test video frame by frame before calling it proof.
3. Parent's call: render the other 17 as-is (honestly labelled as
   twist/slide motion, not the source motion) or hold for a retarget fix.
4. Amplitude check (item 2 of the original brief) — waits until item 1's
   back+front videos are done. The section-2 measurements above are its
   raw material, not the finished check: per-clip arm-angle ranges,
   moving-parts lists, and the Adri-vs-Kiriko verdict still have to be
   tabulated for all 18.
5. Bright textured re-renders of the remaining 17 clips (back, then
   front, then mixed, then 370 shots last).

## 3. WHY the proxy twists instead of bending — root cause + fix design (prep, not started)

Read 2026-11-05 from `~/workspace/video-mocap/retarget.py` (150 lines, `RETARGETED_2D_PROXY`):

- `seg_angle()` returns ONE 2D angle per limb segment (atan2(dx, dy) in the image plane).
- `set_rot(job, val, axis=1)` writes that single angle to `rotation_euler[1]` (the Y axis) of every limb bone, clamped to ±1.2 rad. Only the 17 bones in MAPS are ever keyed — that is why only ~12 of 727 move.
- On Adri's DEF rig the thigh/shin long axis IS the local Y axis (child offset (0,1,0)), so the 2D angle lands as twist around the bone's long axis, never as swing/flexion. Knee flexion needs rotation around the bone's TRANSVERSE axis, which this script never writes. Same for elbows. The spine bend uses axis=0, which is why the spine does bend a little.
- Hip drop goes to root location only, never to hip flexion.

Fix design (owed, NOT started — needs Jay's call between "render as-is" and "fix first"):
1. Compute true joint angles from the pose landmarks per frame: knee = hip–knee–ankle angle, elbow = shoulder–elbow–wrist angle, hip flexion = torso–thigh angle, shoulder swing = torso–upper-arm angle.
2. Map each angle to the CORRECT local rotation axis per bone, determined from that model's rest pose / bone roll and verified per model (Adri DEF vs Kiriko Genesis have different axes — never assume one mapping fits both).
3. Drive swing/flexion on the transverse axis; drive twist only where the source actually twists (measured, not assumed).
4. Validate per the motion-validation skill before any re-render: knee-bend range vs the source CSV, arm angle from vertical, per-part motion named, first second frame by frame. A re-baked v369 must show the knee bending through the squat before it counts as fixed.
5. Re-bake from the original pose CSVs (already on disk) — no new tracking needed. One Blender at a time, same as before.

## 4. AMPLITUDE CHECK — verdict (measured 2026-11-05, all 18 pairs, `AMPLITUDE-CHECK.json`)

Method: `bone_motion.py` (quaternion→matrix, sign-invariant) run over all 18
baked Adri GLBs vs their Kiriko counterparts (v375 part1/part2 each vs
Kiriko whole; canonical `v371-kiriko-retarget.glb` used, not the duplicate).
Meter: bones rotating >1 deg from frame 0, max single-step angle, mean of
max-angles over keyed bones.

| clip | Adri moving | Kiriko moving | max angle (both) | max step (both) |
|---|---|---|---|---|
| v362 whole | 12/727 | 12/246 | 139.3 | 180.0 / 179.9 |
| v363 segA | 12/727 | 12/246 | 137.5 | 180.0 / 179.8 |
| v365 whole | 12/727 | 12/246 | 124.0 | 180.0 / 180.0 |
| v366 whole | 12/727 | 12/246 | 137.5 | 180.0 / 179.9 |
| v367 whole | 12/727 | 12/246 | 99.9 | 180.0 / 179.9 |
| v368 whole | 12/727 | 12/246 | 137.5 | 180.0 / 179.9 |
| v369 whole | 12/727 | 12/246 | 137.5 | 180.0 / 179.8 |
| v370 s01 | 12/727 | 12/246 | 11.3 | 180.0 / 179.8 |
| v370 s02 | 12/727 | 12/246 | 19.2 | 180.0 / 179.8 |
| v370 s03 | 10/727 | 10/246 | 16.0 | 180.0 / 179.8 |
| v370 s04 | 12/727 | 12/246 | 98.8 | 180.0 / 179.8 |
| v370 s08 | 12/727 | 12/246 | 137.5 | 180.0 / 179.8 |
| v370 s10 | 12/727 | 12/246 | 127.7 | 180.0 / 179.8 |
| v371 whole | 12/727 | 12/246 | 137.5 | 180.0 / 179.8 |
| v372 whole | 12/727 | 12/246 | 100.2 | 180.0 / 179.9 |
| v374 whole | 12/727 | 12/246 | 137.5 | 180.0 / 179.8 |
| v375 part1 | 12/727 | 12/246 | 137.5 | 180.0 / 180.0 |
| v375 part2 | 12/727 | 12/246 | 137.5 | 180.0 / 180.0 |

Verdict:
- **Adri does NOT move less than Kiriko — same 12 bones, same angles, every
  clip.** Max angle is identical per pair to 0.1 deg. The old pixel-diff gap
  (Adri 0.5–1.1 vs Kiriko 1.7–2.6) is fully explained: mean max-angle is
  diluted by bone count (727 vs 246, ratio 2.95 — Kiriko/Adri mean ratio is
  2.95 on every pair, e.g. v362 5.31/1.80, v371 5.14/1.74), plus silhouette.
  It was never different bone motion.
- **Every clip has 180 deg single-step flips** — the twist flips are in all
  18, not just v369.
- **v370 s01/s02/s03 barely move** (max 11–19 deg) — near-static, as labelled.
  Everything else peaks at 99–139 deg of twist.
- What the amplitude check does NOT do: it cannot fix the motion. Both
  models carry the same twist-only motion; the fix in section 3 is still the
  only route to real swing/flexion.
