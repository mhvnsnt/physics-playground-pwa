# W6 — MediaPipe Hands: first real finger data (CEILING Phase 3, defect 4)

Lane: W6 build · Date: 2026-11-16 · Program: CEILING-100, R4 #1 pipeline,
hands stage · Model: Adri first, on her workhorse GLB
`_three-bodies-20261109/glb/Adri.glb` (727 joints).
Builds on W5 (PR #203): pop repair BEFORE filtering (mandatory), One Euro
on quaternions, hand plant + two-bone IK, retarget AMP-off + primary-only,
`hands_solve.py` (MediaPipe 21-pt -> MANO 16-joint, library-only until now).

## D-MAP §7 format

### Pulled in (with licence)

| Item | Licence | Status | What it does here |
|---|---|---|---|
| **MediaPipe Hand Landmarker** (google-ai-edge/mediapipe, v1.2.3 wheel + `hand_landmarker.task` float16, 7,819,105 B, sha256 `fbc2a30080c3c557093b5ddfc334698132eb341044ccee322ccf8bcf3607cde1`) | **Apache-2.0** | **FETCH-VERIFIED by direct run this lane** (`mediapipe_verify.py`) | The top free hand-accuracy standard (R4 §3): 21 landmarks/hand, 3D in metres. Ran on 40 sampled frames of the rendered hook take: hand detected **27/40 (67.5%)**, handedness Right, scores 0.79–0.999. Needs the vendored EGL on this VM (`LD_LIBRARY_PATH=~/workspace/vendor/egl/usr/lib/x86_64-linux-gnu` — libEGL.so.1 missing system-wide, same as the Blender fix). |
| One Euro filter, "finger" profile (2.5/0.15) | Public algorithm (paper); our code | In repo (W5) | Gentlest profile — over-filtering eats small-amplitude finger motion. |
| `pop_repair.py`, `gapfill.py`, `footlock.py`, `jitter_metrics.py` | Our code (W5 / repo stack) | In repo (W5) | Pop repair, Hermite gap repair, hand plant, gate metrics. |
| Blender 5.2.3 (proof stills only) | GPL | On disk | Workbench renders of the baked clip on the real mesh. |

The 7.8 MB `.task` model weights are NOT in the repo (same rule as the
SmoothNet weights in W5): the PR carries the run script + the hash + the
download URL, not the weights.

### Built ourselves (and why)

| Item | Why no free pull reaches it |
|---|---|
| **`hands_pipeline.py`** (NEW) — hook-take hand series (wrist + palm basis + per-finger curls) through the gated pipeline: pop repair -> gap repair -> One Euro "finger" -> hand plant -> MANO solve + FK skeleton | R4 §5 own-build item 2, extended: W5's `hands_solve.py` solved ONE hand's landmarks; nothing ran a hand SERIES through the gate, and nothing produced finger-joint quaternions + an FK skeleton per frame. The curls->MANO solve (axis-angle about the per-finger bend axis, parent-relative chaining in `hands_solve`'s exact convention) is original code. |
| **`retarget_fingers.py`** (NEW) — MANO 16-joint -> Adri's 30 DEF finger bones, baked as a new `hook_hands_w6` animation clip in the GLB | No free tool maps MANO curls onto a Rigify DEF rig. Calibrated from the target GLB itself at runtime (rest flexion per joint, hinge axis per bone). The hinge-axis fix is the lane's main technical finding (below). |
| **`mediapipe_verify.py`** (NEW) — Hand Landmarker run + cross-check vs the recorded curls | Verification harness; nothing to pull. |
| **`test_hands_pipeline.py`** (NEW) — unit tests, synthetic ground truth | Own tests (W5 pattern). |
| **`render_proof_video.py`** (NEW) — before/after hand-skeleton video | Own proof renderer (W5 `render_proof_video.py` pattern, cv2 + ffmpeg). |
| **`blender_stills.py`** (NEW) — Blender Workbench stills of the baked clip on the real mesh | Own proof script. |

### The hinge-axis fix (measured, twice)

First bake used the palm-normal axis `cross(bone_dir, Z_palm)` as the
bend axis. FK round-trip through the baked file: joint-0 max err
**47.8 deg** (thumb, f10: got 50.2 deg vs want 2.4 deg) — the thumb's
parent (ORG-palm.01) sits 41 deg off the flexion plane, so a
palm-normal rotation swings the thumb out of plane instead of flexing
it. Fix: the hinge axis is `cross(parent_dir, bone_dir)` — perpendicular
to the plane containing the parent segment and the bone, so rotation
about it changes the parent-child angle 1:1. After the fix: joint-0
max err **0.0009 deg**, joints 1–2 max err **0.0092 deg** (worst: pinky
DIP, f150). The baked file was re-read and FK-checked; the numbers
below are through the file, not through memory.

A second, smaller fix in the same round: the verification itself
measured joint 2 against the vector to the fingertip, which mixes the
.02 and .03 directions — now measured against the .03 bone's own
direction. And a flexion-sign fix in `hands_pipeline.py`: an early
distance-to-a-point test picked -1 for thumb/pinky — wrong (the test
point was dominated by the base's X offset); replaced by the analytic
sign (+rotation about `cross(base_dir, +Z)` moves segments toward +Z,
and +Z is the palmar side: all rest finger directions tilt +Z, thumb
CMC sits +7.6 mm on the +Z side).

### What shipped (numbers)

- **First MOCAP clip with real finger joints.** The shipped idle
  (`AUTHORED_idle_60`, 2,183 channels) already animates all 30 DEF
  finger bones — so "0 finger joints" was the MOCAP-clip state, not the
  authored state. The baked clip `hook_hands_w6` (391 frames @ 30 fps,
  **15 rotation channels**, R hand only) is the first mocap clip with
  finger joints driven by measured data. The idle is untouched
  (verified: still 2,183 channels after the bake). Baked GLB:
  `out/Adri_hook_hands_w6.glb`, 14,608,596 B, sha256
  `119a4293e7837492bf70d0794507f8071101ed577ea0fe87cc0d0a942d339ea4`
  (code + metrics in this PR; the 14.6 MB GLB is staged at the lane
  workdir, same as W5's GLB output — not in the PR).
- **Gate: PASS.** Amplitude retention (range-vector) per finger
  0.974–1.003 (bar 0.90). Curl jerk RMS -32% to -50% (thumb -50.5%,
  index -32.1%, middle -32.4%, ring -34.0%, pinky -37.0% — gentle by
  design: the "finger" profile must not eat small-amplitude motion).
  MANO round-trip max err ~4e-13 deg. FK round-trip through the baked
  file max err 0.0092 deg.
- **Hand plant (hook beat f161–350):** wrist swim std 0.142 -> 0.036
  track units (-74.6%), anchor recorded in `hook_hands_arm_ik.json`.
- **Pop repair:** 1 curl frame repaired (f145–146). Gap repair: 35
  `hand_ok=False` frames, 10 filled, long gap [116,141] (26 frames)
  reported, NOT filled (≤12-frame rule). Wrist detector ran
  diagnostic-only: 21 flagged frames in 19 clusters, NOT re-repaired
  (already repaired upstream in solve_hook run 4; track-space scale
  unconfirmed for the 25 mm bar — W5 PROOF §4).
- **MediaPipe cross-check (honest):** the live detector CANNOT
  re-derive the occluded hook finger from the render — during the hook
  beat it reads a curled finger (world PIP ~80 deg, DIP ~112 deg) vs
  the recorded extended hook (PIP ~21–26 deg, DIP ~35–49 deg); free
  hand (f0–40, f380–390) agrees within ~10 deg. That is R4's predicted
  self-occlusion failure, measured. So W6 bakes the RECORDED curls
  (take's solve of record, fingertip seated to cheek, tip_err p95
  2.0 mm), not a re-track. MediaPipe stays the live hand source for
  future takes, where the hand is visible.

### Proof (own-eyes video — the verdict, not the metrics)

- **Video:** `~/workspace/your_files/adri-hook-hands-before-after-20261116.mp4`
  (1280×720, 13.03 s, 391 frames @ 30 fps, 587,006 B). Left BEFORE:
  fingers frozen at frame-0 curls (the shipped mocap state). Right
  AFTER: the gated curls. Bottom strip: index total flexion
  (MCP+PIP+DIP, deg; before flat at 98 deg, after 73–191 deg, peak
  f143). Own-eyes checked on frames 0 / 150 / 210 / 300 / 390.
- **Blender stills (real mesh):** `out/blender_stills/` — f210 AFTER
  shows the index extended and hooked with middle/ring/pinky curled
  into the palm; f210 BEFORE (rest pose) shows the open hand, all
  fingers straight. f000 AFTER shows the looser opening curl. The
  skeleton video and the mesh stills agree.
- **Own-eyes verdict: PASS.** The fingers visibly move — frozen vs
  live is night-and-day, and the hook shape reads on both the skeleton
  video and the real mesh. (First Blender run rendered f210_before
  identical to f210_after — removing the action does not reset
  already-evaluated pose transforms in-session; fixed with an explicit
  pose reset, re-rendered, mean abs diff 9.147.)

### Gaps / not done (exact — never presented as done)

1. **Elbow IK NOT RUN on this take.** `render_data_hook_r4.json`
   carries no shoulder/elbow joint positions, so
   `footlock.solve_arm_chain` (two-bone IK, unit-tested in W5) has no
   inputs here. The hand plant IS wired and measured; the IK runs when
   a take carries shoulder/elbow data. Never invent a shoulder.
   Recorded in `hook_hands_arm_ik.json`.
2. **L hand ships still.** No hand data for the left hand in this take;
   the baked clip has R-hand channels only (15, not 30). Honest, not
   procedural.
3. **Long gap [116,141] (26 frames) unfilled** in the curls — the
   `hand_ok=False` stretch. The raw curls stand there, flagged, not
   invented. Needs a re-track or a diffusion fill (BAMDI-class
   adapter, W5 pick 8) on a future lane.
4. **MediaPipe re-track of the hook beat is a known failure** (above) —
   future takes need the hand visible, or the recorded solve stays the
   source.
5. **Curls carry flexion only** — no abduction/spread is invented
   (spread 0.0). A future take with 21-pt landmarks drives spread
   through `hands_solve.py` directly.
6. **Wrist numbers are track units, not mm** — no mm claim is made for
   the hook wrist (W5 PROOF §4).

### Files in this PR (additive, under `docs/build-a-bitch/tools/mocap-cleanup/`)

- `hands_pipeline.py` (NEW) — hands stage of the gated pipeline.
- `retarget_fingers.py` (NEW) — MANO -> DEF bake + file round-trip verify.
- `mediapipe_verify.py` (NEW) — Hand Landmarker fetch-verify + cross-check.
- `test_hands_pipeline.py` (NEW) — unit tests (all pass).
- `render_proof_video.py` (NEW) — before/after proof renderer.
- `blender_stills.py` (NEW) — Blender mesh-still proof script.
- `hook_hands_metrics.json` (NEW) — gate numbers.
- `hook_hands_arm_ik.json` (NEW) — plant + arm-IK sidecar.
- `PIPELINE.md` (append §W6 only) + `README.md` (append §W6 only).
- `W6-REPORT.md` (NEW, this file).

### PR

- PR #___ (to fill on merge) — branch `w6-hands-20261116`.
- Proof video: `~/workspace/your_files/adri-hook-hands-before-after-20261116.mp4`.
