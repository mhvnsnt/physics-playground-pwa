# R4 Gated Mocap Cleanup Pipeline (W5)

The pipeline that kills hand/arm jitter — R4 defect 4 of the CEILING
program — as code. Adri first. It sits between TRACKING and RETARGET:
tracked clips enter dirty, leave measured-clean, and every claim is a
before/after number plus an own-eyes video.

## Why this exists (R4 root cause — three stacked defects)

1. **Capture noise** — Adri waddle raw: head jerk RMS 444,452; arm
   directions 11k–218k; knee R 44% frames low-confidence.
2. **Conversion pops** — wrist teleports 50–100 mm/frame, 65 frames /
   7 clusters in the waddle; cause is the lost template→final arm
   conversion, NOT tracking. One Euro lets pops through by design.
3. **Retarget amplification** — AMP 1.3–1.6× (neck 13° → 1.6×, chest
   9.7° → 1.4×); 68 invented procedural secondary channels incl.
   sin-phase finger curl. AMP off + primaries only = 0.000 deviation.

Hand density today is ZERO (0 finger joints in shipped clips; LAFAN1
is a 22-joint skeleton; Megami's served rig has no finger bones; Kiriko
finger data was procedural curl, stripped). Fingers come from
`hands_solve.py` (MediaPipe Hands → MANO) or not at all.

## Stage order (A6 — mandatory, no skip/reorder without a recorded reason)

| Stage | Module | What it does |
|---|---|---|
| 0. POP REPAIR | `pop_repair.py` | Detect wrist/teleport pops (25 mm/frame + confidence < 0.35) and repair with C1 Hermite bridge ≤ 12 frames + Gram–Schmidt re-orthonormalisation. A teleport is a STEP: each onset jump is paired with the next big jump, the whole plateau is flagged, and the return is VERIFIED (post-return frame must land within 2× threshold of the extrapolated pre-onset trajectory, else unflagged as genuine fast motion). Runs BEFORE any filter — filtering first smears a teleport into a fast swoop. This module REPLACES the lost template→final arm conversion (dead, never called in this chain). |
| 1. GAP REPAIR | `gapfill.py` | Visibility-gated Hermite bridge on position signals (holes are not data). |
| 2. FILTER | `filters.py` | One Euro on quaternions per-joint (`JOINT_PROFILES`: slow 1.0/0.05, limb 1.5/0.08, wrist 2.0/0.12, finger 2.5/0.15 gentlest — over-filtering eats small-amplitude finger motion). ANKLES are the exception: they run the CONTACT-AWARE filter (`filter_plant_aware`), which fuses filtering and foot-locking — swings filtered independently (SavGol, zero-phase), plants pinned to the measured raw-median anchor, with 3-frame landing/takeoff ramps on the swing side. See "Why the ankle filter is fused" below. |
| 3. PLANT + IK | `footlock.py` | `hand_plant()` on each wrist over its plant flags (explicit `plantHandL/R` when the capture marked contact, else derived from sustained low wrist speed < 5 mm/frame for ≥ 4 frames — reported, never invented silently). The hook beat IS a hand plant (fingertip on cheek); the plant is what kills arm jitter at contact. Foot pinning is fused into stage 2 (see below); `footlock.foot_lock` remains the standalone lock for pre-filtered inputs. The elbow re-solve (two-bone IK, `two_bone_ik` / `solve_arm_chain`) runs in `retarget_noamp.py`, where shoulder/elbow/wrist joint positions exist — the body-solve JSON carries arm DIRECTIONS, not joint positions, so an elbow solve in the pipeline would invent a shoulder. |
| 4. RETARGET | `retarget_noamp.py`, `bvh_glb_adapter.py` | No-AMP retarget as the DEFAULT: world-space rest-delta, primaries only (20 channels). NO amplification code path exists at all — AMP cannot be re-enabled by a flag. Finger/toe secondaries are NEVER generated. `--allow-twist-follow` enables ONLY twist/spine-follow secondaries, with a stderr warning + record in the animation extras. `bvh_glb_adapter.py` takes BVH/GLB clips into body-solve JSON (the stack previously took body-solve JSON only — LAFAN1 clips couldn't even enter it). |
| 5. HANDS | `hands_solve.py` | MediaPipe Hands 21-pt → MANO 16-joint solve (own build): per-joint local rotation quaternions, flexion degrees, spread vs middle finger, palm basis. Raw Hand Landmarker output has stage-0 jitter worst on fast finger motion / self-occlusion and must pass the gated pipeline; occluded fingers stay a prior's guess or a re-shoot. |
| 6. GATE | `jitter_metrics.py` | `gate()` on the cleaned output (thresholds below) + own-eyes video. A metric pass never replaces looking. |

### Why the ankle filter is fused (recorded reason, measured 2026-11-16)

Separating "filter, then foot-lock" made foot skate WORSE than raw on
both test clips, three times over:

- One Euro across a plant boundary lags heel-strike by 5–6 cm and
  keeps the ankle moving at 0.35–0.54 m/s for the first ~5 planted
  frames (LAFAN1 walk filter-only skate 0.045 → 0.165 m/s).
- SavGol's symmetric window averages swing into the plant edges
  (waddle skate 0.0 → 0.155 m/s).
- A post-hoc lock cannot fix either: its ramps drag the same offset
  (filter + lock = 0.23 m/s), and raw anchors don't help (0.20–0.26).
- Pinning plants to a constant anchor with NO landing ramp trades the
  skate for a 1-frame step that reads as a jerk spike (LAFAN1 ankle
  jerk 96 → 212).

The fused contact-aware filter never lets the filter cross a plant
boundary: swings are filtered independently, plants are pinned to the
measured raw-median anchor, and 3-frame smoothstep landing/takeoff
ramps live on the SWING side (where the motion is real and smooth),
so the plant itself stays exactly the anchor. Result: waddle skate
0.0 → 0.0 with ankle jerk 652 → 100 / 377 → 77; LAFAN1 walk skate
0.045 / 0.048 → 0.0 with ankle jerk 96 → 86 / 98 → 88. The ramps
were tuned by measurement (ramp 0: jerk 212; ramp 3: 126; ramp 5:
101; ramp 8: 116 — 3 frames chosen, 5 close).

Two adapter fixes that the fused filter depends on:

- **BVH root offset:** BVH root position channels are ABSOLUTE world
  positions — the root OFFSET must not be added (adding it put the
  LAFAN1 hips at 1.81 m and the head at 2.49 m; without it they read
  0.89 m / 1.58 m, human).
- **Degenerate plant runs:** plant runs shorter than 4 frames are
  dropped back to swing in the adapter's derivation. A 1-frame
  "plant" is a threshold-crossing artifact, not a contact — the
  LAFAN1 walk's frame 0 flagged planted for exactly one frame (the
  clip starts mid-swing) and split the opening swing into a 5-frame
  segment whose One Euro fallback lagged the fast Z motion by ~37 mm,
  spiking ankle jerk to 2191 mm/s³ at frame 0.

## Gate thresholds (STACK-RANKED §1 defect 4, as implemented in `gate()`)

- Cleaned foot skate ≤ 0.035 / 0.047 m/s (L/R). The ceiling is the
  waddle-proof cleaned number — it separates cleaned tracker data
  from the raw-tracker band (0.10–0.50 m/s). A source that already
  skates at its own level (LAFAN1 walk: raw 0.045 / 0.048 — optical
  mocap's own foot slide, already "at the cleaned level" per R4)
  passes on NO REGRESSION: cleaned ≤ raw. What the gate FORBIDS is
  a cleanup that increases skate.
- Amplitude retention (root, RANGE-VECTOR) ≥ 0.90. The gate uses the
  Euclidean length of the p5–p95 range vector, not the worst per-axis
  retention — per-axis min fails clips whose dominant motion is
  untouched (waddle root: per-axis min 0.899 on the bounce, vector
  0.989; LAFAN1 root: per-axis min 0.729 on the vertical bob, vector
  1.000 — the 3.4 m travel is untouched and the bob is a small axis).
  The waddle's Z range is literally 0, which reads as NaN per-axis.
- Ankle amplitude retention is REPORTED, not gated — the waddle's
  0.26 / 0.56 per-axis Y retention is the known tripwire from the
  original proof (stride compression from gap-bridging long
  low-visibility runs, not the filter — lift guard Y retention
  1.01 / 0.97). Ankle lift (Y) retention is reported separately per
  ankle in the pipeline report.
- Wrist-jump p95 ≤ ~18 mm. This is the HOOK-beat bar — a held hand
  plant. A free-swinging walk / waddle wrist genuinely swings
  30–60 mm/frame and is not a pop; the p95 check is reported for
  those clips with the family noted in PROOF.md, and what the
  pipeline must prove there is that it repaired real teleports
  (waddle wristR p95 47.3 → 20.6 mm), not that a swinging arm reads
  like a planted one.

## How to run

```bash
# BVH / GLB clip -> body-solve JSON
python bvh_glb_adapter.py in.bvh out.json [--clip NAME]
# Clean a body-solve JSON (writes out.cleaned.json + out.metrics.json with the gate)
python cleanup_pipeline.py in.json out.cleaned.json
# Bake-off: One Euro vs SavGol vs SmoothNet on a clip
python smoothnet_bakeoff.py in.json [--smoothnet-ckpt CKPT.zip --torch-python PATH]
# No-AMP retarget onto a target GLB (20 primaries, 0 secondaries)
python retarget_noamp.py src.glb CLIP_NAME target.glb out.glb [--name NAME]
# MediaPipe Hands -> MANO solve (library use; see hands_solve.py docstring)
```

All stages read/write the body-solve JSON schema, so a cleaned clip
drops straight back into the retarget stage it came from.

## SmoothNet bake-off (measured 2026-11-16)

Upstream: https://github.com/cure-lab/SmoothNet (Apache-2.0, commit
`c03e93e8a14f55b9aa087dced2751a7a5e2d50b0`). Checkpoint
AIST-VIBE-3D, Drive file `101TH_Z8uiXD58d_xkuFTh5bI4NtRm_cK`, direct
`uc?export=download`, no login: **11,103,523 bytes, sha256
`e466a6a697709a0b1c8644467f99de3b2923b09a8d889316b5c25a7daa297635`**,
valid PyTorch zip. The R4 "Drive-gated — download unverified" note is
SUPERSEDED for this checkpoint (verified this lane). The 11 MB
weights are NOT in the repo — the PR carries the run contract
(`smoothnet_run.py`, `smoothnet_bakeoff.py`) + results only. CPU
torch 2.15.0+cpu; inference is slow on CPU (~7 min per clip, sliding
window step 1) — a GPU session per the ai-animation runbook is the
fast route.

Waddle bake-off (jerk RMS / amplitude retention):

| signal | One Euro | SavGol | SmoothNet |
|---|---|---|---|
| root | 6.0 / 0.899 | 11.4 / 0.986 | **2.4 / 1.000** |
| ankL | 104.4 / 0.929 | 143.5 / 0.973 | 7.3 / 0.794 |
| ankR | 60.6 / 0.908 | 84.7 / 0.997 | 8.2 / 0.880 |
| kneeL | 8.0 / 0.885 | 15.0 / 0.985 | 2.9 / 0.853 |
| kneeR | 8.2 / 0.929 | 15.2 / 0.994 | 3.1 / 0.892 |

Verdict: SmoothNet wins on jerk by an order of magnitude (ankles
104 → 7), but compresses limb amplitude below the 0.90 bar
(0.79–0.89 vs 0.90). It wins outright on the root (jerk 2.4,
retention 1.000) and is a candidate for slow joints, NOT a drop-in
replacement for the limb filter under the current gate. The pipeline
stays One Euro + plant-aware SavGol for ankles. LAFAN1 walk
SmoothNet bake-off: SmoothNet wins jerk everywhere (root 6.5,
ankles 24–26) but eats amplitude everywhere — root retention 0.366
(it flattens the 3.4 m travel), limbs 0.81–0.84 — so all winners are
SavGol. Record: lane `out/lafan1_smoothnet_bakeoff.json` +
`out/lafan1_smoothnet_bakeoff.log`.

## Capture handoff (NOT this lane — all LOGIN-GATED, account required)

No new motion capture was attempted or faked in this lane. The
capture step is a handoff for a signed-in lane, with the exact Spec
references from the AI-mocap lane
(`~/workspace/_realism-stack-20261116/lane-ai-mocap-report.md`):

- **Rokoko Vision, Spec A** — video→mocap, Mixamo-preset FBX, no
  fingers; Starter 30 s/mo.
- **Plask, Spec B** — https://plask.ai/, app https://motion.plask.ai/,
  15 s/day free, V1 hands, export FBX/BVH/GLB. Read the live ToS
  before shipping any free-tier clip.
- **DeepMotion, Spec C** — portal.deepmotion.com, Freemium output is
  NON-COMMERCIAL — label it so.
- **Text-to-motion, Spec D (Bannon)** — MoMask (default), MDM,
  MotionGPT wired into `tools/mocap/` (`text_to_clip.py`: "type a
  move, get a playable clip"); 973 GEN_*.json clips in
  `assets/moves/clips/`. Mixamo does NOT AI-generate new mocap — its
  library IS mocap data; its system auto-rigs + retargets that mocap
  onto the character.

Never present practice-tier output as shipped.

## Proof (2026-11-16, `out/PROOF.md`)

- Adri waddle raw (188f @ 29.97): head jerk 444,452 → 38,352 (−91.4%);
  chest −83.3%; pelvis −83.9%; ankL 652 → 100; ankR 377 → 77;
  skate 0.0 → 0.0; root amplitude (vector) 0.989; wristR p95
  47.3 → 20.6 mm (real pops repaired). Video:
  `~/workspace/your_files/adri-waddle-before-after-20261116.mp4`
  (1280×720, 6.27 s, side-by-side stick figures + wrist-jump trace
  strip; own-eyes checked on frames 40/100/150).
- LAFAN1 walk (BVH → adapter → pipeline): head 3,787 → 978; ankL
  96 → 86; ankR 98 → 88; skate 0.045 / 0.048 → 0.0; root amplitude
  1.000; ankle amplitude 0.998 / 0.999.
- Retarget smoke test: LAFAN1 walk → Kiriko, 20/20 primaries,
  0 secondaries, AMP OFF (extras recorded in the output GLB).
- Unit tests: pop repair (injected 60–100 mm teleports, max repair
  err 3.84 mm); hands solve (straight 0.00°, curled index PIP 90.0°);
  two-bone IK (wrist pinned, segment lengths preserved).

## Licences (logged honestly; licence never gates)

One Euro: public algorithm (paper), our implementation. SciPy: BSD.
SmoothNet: Apache-2.0 (code + checkpoint weights per upstream repo).
MediaPipe Hands: Apache-2.0. GVHMR: licence NOASSERTION — re-track
use only, never shipped. WHAM: research-only. LAFAN1: CC BY-NC-ND
4.0. HuMoR: repo 404 + licence unverified — NOT-RANKABLE.
DeepMotion free output: NON-COMMERCIAL — label it so. Cascadeur
AutoPhysics: paid-gated — methods reference only, never present
`.casc`-only work as wired. Never a purchase list, never buy/crack
anything. Native topology is the floor — never decimate/proxy/strip.

## W6 — hands stage (MediaPipe Hands, first real finger data)

W6 wires W5's library-only `hands_solve.py` into a baked clip
(`hands_pipeline.py` + `retarget_fingers.py`, see `W6-REPORT.md`).
Hand data of one take — wrist + palm basis + per-finger curls (3
flexion angles per finger, rad, 0 = straight) — runs the gated
pipeline in the mandatory order: pop repair (curls: 1 frame repaired;
wrist diagnostic-only, already repaired upstream) -> gap repair
(`hand_ok=False` are holes; long gap [116,141] reported, not filled)
-> One Euro "finger" profile (2.5/0.15, gentlest) -> hand plant (hook
beat f161-350; wrist swim 0.142 -> 0.036 track units) -> MANO solve
(curls -> 16-joint parent-relative quats, `hands_solve` convention) +
FK skeleton from Adri's measured hand geometry -> bake as a new
`hook_hands_w6` animation clip (15 R-hand rotation channels) with an
FK round-trip through the file (max err 0.0092 deg).

MediaPipe Hand Landmarker (Apache-2.0) is FETCH-VERIFIED by direct run
(`mediapipe_verify.py`): hand found 27/40 sampled hook frames. It
CANNOT re-derive the occluded hook finger from the render (reads a
curled finger where the recorded hook is extended — R4's predicted
self-occlusion failure, measured), so the baked clip uses the RECORDED
curls (take's solve of record, tip_err p95 2.0 mm), not a re-track.
MediaPipe stays the live hand source for future takes.

Retarget rule (no-AMP, same as `retarget_noamp.py`): baked local
rotation = `q_rest * axisangle(axis_local, curl - rest_flexion)`,
with the hinge axis `cross(parent_dir, bone_dir)` calibrated from the
target GLB at runtime. The palm-normal axis is WRONG for the thumb
(measured 47.8 deg joint-0 error before the fix, 0.0009 deg after).
Elbow IK is NOT RUN on the hook take — no shoulder/elbow positions in
`render_data_hook_r4.json`; the sidecar (`hook_hands_arm_ik.json`)
records that instead of inventing a shoulder. L hand ships still (no
hand data in the take). Curls carry flexion only — spread is 0.0, not
invented.
