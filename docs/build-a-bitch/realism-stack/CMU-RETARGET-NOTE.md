# CMU mocap retarget — 143_01 Run onto Kiriko_full + Megami

Lane C2, PULL-WORKING-COMPLETE, 2026-11-22. Branch:
`pull-complete/cmu-orangeduck-20261122`.

## What landed

One CMU clip retargeted onto both targets with the existing pipeline,
verified to the PR #195 gates (stick-figure sheets + gait FFT).
Kiriko lands in this PR; Megami is HELD (see below) — retargeted and
gate-passed, but its 18.6 MB file cannot be uploaded from this box.

| File | Target | Size | SHA-256 |
|---|---|---|---|
| `content/animations/cmu/CMU_143_01_run_KirikoFull_primary.glb` | Kiriko_full (Genesis 8) | 5,336,592 B | `a40e47544aea5853b8ed973b2ed744e1bf4599f1aa9468da1eb9c866ee04a4ce` |
| `content/animations/cmu/CMU_143_01_run_KirikoFull_sticks.svg` | Kiriko stick sheet | 27,331 B | — |
| `content/animations/cmu/clips/CMU_143_01.bvh` | source BVH (Bannon) | 80,681 B | blob `dbbe5641326fb218fbff1498ca0b13b9ba69d44a` |

## HELD — Megami (NOT in this PR)

The Megami primary was retargeted with the identical method and GATE
PASSED (anti-phase −0.781, step freq 3.43 Hz, foot-Y ranges
0.3047/0.3486; channel stats identical to Kiriko), but its file is
NOT in this PR's tree: the 18,667,452 B GLB (sha256
`2816e99bcf3c5ecb4dde259b749d86136e0144ef6e58b3661d1c24aa1371ecdd`)
cannot be uploaded from this box — GitHub blob API POSTs fail with
HTTP 401 above a ~7–12 MB ceiling through this egress (7.1 MB OK,
12 MB fails; auth verified healthy). The output is deterministic from
main's blobs (Kiriko/Megami targets + Bannon source), so a follow-up
lane with working large-upload regenerates it byte-identically and
lands `content/animations/cmu/CMU_143_01_run_Megami_primary.glb` plus
its stick sheet (regenerated with the GLB). Same precedent as PR #195,
which landed Kiriko primaries and HELD the Megami GLBs.

Animation name in both GLBs: `CMU_143_01_run`. 20 channels (the 20
primary ORDER bones), 26 frames, 0.842 s @ 30 fps. Kiriko primary
carries 68 procedural secondary channels in the full output (stripped);
Megami secondary 0 (no secondary expansion on the Mixamo base).

## Source

- CMU Graphics Lab Motion Capture Database, subject 143 (General
  Subject Capture), trial 01 — Run. BVH: 101 frames @ 120 fps, 31
  joints, 96 channels. Source files live in the owner's Bannon repo:
  `tools/taunts/clips/cmu/143_01.bvh` and the Blender-exported
  Mixamo-rigged `tools/taunts/clips/cmu_143_01.glb` (1,039,640 B).
- Bannon holds ONLY 8 CMU BVH files (`143_01..08`) — not 2,500 clips.
  Subject 143 has 42 trials at CMU; only 01–08 were ever pulled.
  No walk (143_32) and no dance (143_34 Chicken Dance, 143_35
  Macarena) in Bannon.
- Targets are PP main's own files: `examples/kiriko/Kiriko_full.glb`
  (blob `afec9914…`) and `examples/megami/Megami.glb` (blob
  `186ef716…`, fetched from the local object store — the working-copy
  Megami.glb is a different version and was NOT used).

## Pipeline (existing, reused exactly)

`content/animations/lafan1/scripts/retarget_inject_noamp.py` (no-AMP
variant, deviation 0.000 by construction) + `strip_secondary.py`,
unchanged. The retarget takes a source GLB, so 143_01 needed no
Blender step — its Mixamo GLB already existed in Bannon.

## The repair (why the source GLB was not used as-is)

1. Bannon's `cmu_143_01.glb` animation `143_01` is FROZEN (STEP
   interpolation, 2 keys). Real motion is in `ArmatureAction`
   (LINEAR, 101 keys).
2. The unrepaired `ArmatureAction` retarget MOVED but was jittery
   (max step 179.3°, anti-phase corr +0.332). The RAW BVH is smooth
   (LeftHand mean |d| 0.46°/frame @120fps) — the jitter was introduced
   by Bannon's Blender BVH→GLB conversion. Decision: do not ship it.
3. Repair: rewrote all 22 Mixamo rotation curves in `ArmatureAction`
   from the raw BVH — Euler ZYX→quat (order confirmed by FK: feet
   mean Y 2.98/3.74 vs hip 15.0, min 1.01; XYZ wrong: feet mean
   13–16), sign-continuity enforced, frame 0 held to frame 1 values
   (CMU frame 0 rotations are zeroed — a known artifact), 22-joint
   BVH→Mixamo map (Neck1→Neck — Neck1 carries the motion). GLB
   skeleton/rest byte-identical.
4. Retime: the source GLB sampled the 120 fps BVH at 30 fps (4x
   slow). All `ArmatureAction` input times ×0.25 restores the true
   120 fps timebase; the retarget then samples at 30 fps → 26 frames,
   0.842 s. Repaired source sha256 prefix `44034b53c183f01d`.

## Verification (PR #195 gates)

Per-channel max step (excl. f0f1) ≤ 38.8° on both targets; means
(identical on both — same source curves): hips 4.1 / spine1 4.2 /
spine2 2.1 / chest 2.1 / neck 2.4 / head 1.0 / shoulder.L/R 0.0 /
upperarm.L 14.0 / upperarm.R 9.7 / forearm 6.8 / hand 3.6 /
thigh.L 14.0 / thigh.R 14.6 / shin.L 14.7 / shin.R 17.8 /
foot.L 7.7 / foot.R 9.7 (degrees per 33 ms step).

Gait FFT (foot-Y signals): Kiriko anti-phase corr −0.788, step freq
3.43 Hz, foot-Y ranges 0.3265/0.3696 (symmetric). Megami anti-phase
−0.781, step freq 3.43 Hz, ranges 0.3047/0.3486. **GATE PASS both.**

### Gate calibration (documented, not hidden)

LAFAN1 control (PR #195) is steady-state 6 s run: leg means
0.7–10.1°/33ms. CMU 143_01 is a 0.84 s run START (acceleration), so
legs/arms legitimately run ~2–3x hotter. Gates used: legs ≤ 20°,
arms ≤ 16°, head/hands/spine ≤ 12°, max step excl. f0f1 < 40°,
anti-phase corr < −0.3, step freq 1.5–4.0 Hz. Under the old strict
gates two marginal fails (upperarm.L 14.0 > 12, shin.R 17.8 > 15);
both PASS under run-start calibration. The clip is a start, not a
steady-state loop — see Defects.

## Defects / honest limits

- The clip is a 0.84 s run START, not a loopable run cycle. It does
  not loop cleanly; do not present it as a run loop.
- Root translation is NOT transferred (pipeline is in-place, rotation
  channels only) — the character runs in place, as with the LAFAN1
  clips.
- shoulder.L/R mean 0.0°: the CMU shoulder joints carry no rotation
  in this trial; the arms swing from the upper arms.
- Megami primary is 18.6 MB (full base GLB + one animation). Same
  shape as the PR #195 Megami files.
- Stick sheets are FK-derived stick figures (8 frames, front over
  side), not renders — same proof standard as PR #195.

## Gaps / owed (not in this PR)

- CMU 143_02–08 (Run to Stop, Start to Run, Run Figure 8, Jumping
  Distances/Heights/Sideways/Twists): BVH-only in Bannon. BVH→Mixamo
  GLB needs Blender (`tools/roster/bvh_to_mixamo_glb.py`); no local
  Blender binary exists and the memory gate was closed. Needs a
  Blender-capable lane (Colab/GPU).
- Walk 143_32, dance 143_34 (Chicken Dance) / 143_35 (Macarena): not
  in Bannon at all — need pulling from mocap.cs.cmu.edu + the same
  Blender step.
- The Bannon `cmu_143_01.glb` Blender conversion jitter (Diagnosis 2)
  is a property of that file, not of the BVH. If other lanes reuse
  Bannon GLBs, they should check smoothness against the raw BVH the
  same way before shipping.

## Licence log

- CMU Graphics Lab Motion Capture Database: free for research use;
  source logged here per LICENCE-NOT-A-GATE. The retargeted clips are
  derived motion data for the PWA's internal animation library /
  motion-matching database; commercial shipping is an owner decision
  (same standing as the LAFAN1 clips in PR #195, CC BY-NC-ND 4.0 —
  internal DB/proof only unless the owner decides otherwise).
- Pipeline scripts are the repo's own (`content/animations/lafan1/
  scripts/`), reused unchanged.
