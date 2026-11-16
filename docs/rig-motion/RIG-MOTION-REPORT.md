# Rig-motion pass — Job 2 (STAGED ONLY, nothing pushed, no cache bump)

Private only. No original `.blend` was overwritten: every character below
has a staged working copy in its own folder, copied from the source named.
Proof renders are **PENDING, not done** — see the blocker at the top.
Nothing in this report is claimed as rendered or landed until the runner
has actually produced and ffprobe-verified it.

## Blocker: proof renders queued, not run (honest status)

At the time of this job, **two other Blender jobs were already running**
on this VM, and free memory was ~196 MB:

- PID 7345 — video 143 Adri face-test render
  (`video-mocap/video143/animation/adri/adri_face.blend`, 153 frames,
  still at 0 frames rendered when checked)
- PID 7864 — a Qhala proof job (`proof_drive_qhala.py -- combo`)

The task's own rule is one Blender job at a time — parallel Blender
OOM-kills renders. Starting a third Blender would risk killing both
running jobs, so this job did **not** start Blender at all. What is
finished and verified here: staged working copies (sizes + SHA-256
below), a generic own-rig pose/idle script (syntax-checked), and a
runner that waits for competing Blender jobs before it renders.

**To finish the proof, run after both competing jobs exit:**

```bash
bash ~/workspace/rig-motion-pass/run_rigmotion.sh
```

The runner waits up to 60 minutes for competing Blender processes,
aborts rather than running in parallel if one is still going, then
renders characters in order (Adri, Kiriko, Qhala, Jessy, Daldri, Pond,
Kasumi), assembles each `motion.mp4` with ffmpeg, and writes
`ffprobe.txt` per character. A follow-up turn should run it and then
update this report with the real picture/video paths and the real
bone/key logs — the per-character sections below say exactly what the
runner will measure, not what has been measured yet.

## What the script does (same for every character, own rig only)

Script: [pose_idle.py](pose_idle.py) — run by [run_rigmotion.sh](run_rigmotion.sh).

1. Opens only that character's staged working copy. Lists every
   armature in that file and picks the largest as the drive rig,
   logging the others (Qhala's dual rig is the known judgement item).
2. Sets Rigify-style `IK_FK` props to FK where present (same pattern
   as the prior walk-fix scripts), then poses the arms down:
   upper-arm Z is tried at +1.2 / −1.2 / +0.6 / −0.6 and the sign that
   points the upper-arm direction most downward is kept and logged
   with its before/after direction vector. Forearm gets a 0.30 rad
   slight bend, hand 0.05 — the relaxed-arms base for opposite swing.
3. Keys a new action `RIGMOTION_idle_48` (48 frames at 24 fps, frame 49
   duplicates frame 1 so the loop closes; the script logs the
   frame-1-vs-49 rotation difference): breathing on chest/spine,
   hip sway/bob (small, feet planted — this is **not** a walk),
   opposite arm swing with forearm/hand follow, pectoral lag where
   pectoral bones exist, tiny leg sway only, head sway, gaze on
   eyeball bones where they exist, blink pulses (frames 12 and 36)
   and a smile ramp (frames 20–40) on shapekeys where the file has
   blink/smile/jaw/brow keys. Bones/keys that do not exist in that
   file are logged under `still_needs_authored_motion` — never faked.
4. Renders bright, plain white background, sun light, Cycles CPU
   only, 384×384, 24 samples, denoising: `relaxed_arms.png`
   (frame 1, full body), `idle.png` (frame 17, full body),
   `expression.png` (frame 33, head close-up), plus `motion_frames/`
   f0001–f0048 assembled by the runner into `motion.mp4`.
5. Writes `rigmotion_log.json` per character: armatures, arm bones
   changed by name, bones keyed per category, shapekeys keyed,
   still/needs list, loop check, render paths.

**Motion source/licence for this pass:** AUTHORED sine idle, made in
this script — no external clip is claimed. The prior CMU 07 walk
retargets for Adri/Jessy/Kiriko already exist in
`walk-fix-2026-11-03/` (CMU motion-capture data, free for all uses,
not resold as motion data) and are **not** re-claimed here; this pass
fixes what those walks lacked (arms out of T-pose, idle/breathing,
blink/gaze, face). No Quaternius clip was located or used in this
job. No Mixamo, no commercial game file, no other character's rig.
Wiggle Bones is present in the user addons
(`~/.config/blender/5.2/scripts/addons/wiggle_bones`); the script
enables it and logs the result but does **not** bake a wiggle pass —
wiggle needs per-bone tuning and a second bake pass, and baking it
blind across seven different rigs would be faked jiggle. It is a
named next step for jiggle bones only, after Jay sees the base idle.

## Per-character status

All working copies below are copies; sources are untouched (spot
check: source sizes/dates unchanged after copying).

### 1. Adri — STAGED, proof pending (first in order)

- Source: staged face-applied copy
  `video-mocap/video143/animation/adri/adri_face.blend` (252 MB,
  video 143 face work already applied — this pass builds on it
  rather than redoing face). Original:
  `real-model-demo-v2/_adri/Adrii_v5.2.blend` (340 MB, LARGE-LOAD —
  not opened by this job).
- Working copy: [adri/working_copy.blend](adri/working_copy.blend),
  252 MB, SHA-256
  `e1ca3c6fa5f542dd5979bc639334b40cb9679e8cc16e40f6dd3fa57e67046f11`.
- Rig (from prior inspect, not re-measured here): `Adri Rig`,
  **727 bones**. FK arm bones verified by name in the prior bone
  list: `upper_arm_fk.L/R`, `forearm_fk.L/R`, `hand_fk.L/R`,
  plus `shoulder.L/R`, `chest`, `spine_fk`, `neck`, `head`, `hips`,
  `pectoral.L/R`, `thigh_fk/shin_fk/foot_fk.L/R`. Face: FACS-style
  shapekeys in the face-applied copy (blink/smile keys expected —
  the runner's log will name the exact keys found).
- Already in the file: `AUTHORED_idle_60` and a CMU 07 walk retarget
  (walk-fix). This pass adds the arms-down base + the new
  `RIGMOTION_idle_48` on top; it does not delete the old actions.
- Still / to verify in the Blender run: exact blink/smile key names
  in this copy, finger bones (none found by the name grep in the
  prior list — fingers are expected STILL unless the run finds
  them), and whether the 252 MB copy renders without OOM at
  384 px (if it OOMs, the next step is the low-memory strip used
  by the video 143 render, not a claim of success).
- Proof (pending): `adri/relaxed_arms.png`, `adri/idle.png`,
  `adri/expression.png`, `adri/motion.mp4`, `adri/rigmotion_log.json`,
  `adri/ffprobe.txt` — none exist yet.

### 2. Kiriko (original, SultryRenders — NOT the curvy version) — STAGED, proof pending

- Source: staged face-applied copy
  `video-mocap/video143/animation/kiriko/kiriko_face.blend` (28 MB).
  Original: `real-model-demo-v2/_kiriko/Kiriko blacked/Kiriko Blacked.blend`
  (28,463,254 B).
- Working copy: [kiriko/working_copy.blend](kiriko/working_copy.blend),
  28 MB, SHA-256
  `e5aef8cbad65cf5b23e4c25d2c06330be4f85178b03671d7b415f1defe737763`.
- Rig (prior audit): `Kiriko`, **246 bones**, exact match to the
  original. Prior walk script used the same Rigify FK names
  (`upper_arm_fk.L/R`, `forearm_fk.L/R`, `hand_fk.L/R`, `chest`,
  `neck`, `head`, `hips`, `thigh_fk/shin_fk/foot_fk`) with a
  ±0.6 arm-down base — the new script re-measures the sign and
  magnitude instead of copying 0.6 blindly, and logs what it chose.
- Original actions: **0**. So Kiriko's idle in this pass is fully
  AUTHORED — Jay should judge it as new motion, not original motion.
  Original shapekeys (415 on the body mesh per the audit) are the
  face route; the runner's log will name which blink/smile keys it
  actually found and keyed.
- Proof (pending): same five files under `kiriko/` — none exist yet.

### 3. Qhala — STAGED, proof pending — JUDGEMENT ITEM: dual rig

- Source: staged face-applied copy
  `video-mocap/video143/animation/qhala/qhala_face.blend` (114 MB).
  Original: `browser_downloads/sess-730209713/...-Qhala_Upgrade_Version_1.1_XiMddxB.blend`
  (117,072,476 B).
- Working copy: [qhala/working_copy.blend](qhala/working_copy.blend),
  114 MB, SHA-256
  `61fcf0501774d13543ba5b3a5673d0fcca5bff18262923e50a322b810c1785b6`.
- Rigs (prior audit): **`qhala_rig` 1,463 bones + `cobra_girl_metarig`
  774 bones**. The script picks the largest (`qhala_rig`) as drive
  and logs the other. **If the proof shows the mesh does not follow
  the posed bones, the drive rig is wrong and the run must be
  redone on the other armature — do not land Qhala until the proof
  visibly moves.** This is the main Qhala judgement item.
- Already in the file: 3 AUTHORED life animations
  (`QHala_AUTHORED_LIFE_v01`, lash and head shapekey anims). Face
  route per the audit: brow shapekeys on `Cube` (7), lash shapekeys
  on `Cube.002` (40), `Tiny Eye` (15) — the runner's log will name
  which of these it keyed for blink/expression.
- Proof (pending): same five files under `qhala/` — none exist yet.

### 4. Jessy — STAGED, proof pending

- Source: mesh-fixed original copy
  `mesh-fix-2026-11-03/jessy_FIXED.blend` (27 MB). Original:
  `browser_downloads/sess-3768164200/...-Jessy_v2.blend` (27,588,506 B).
- Working copy: [jessy/working_copy.blend](jessy/working_copy.blend),
  27 MB, SHA-256
  `2f8030924ec5ae028146fba60e885cd40d39d8bee8e78a5e17cef647b15becc3`.
- Rigs (prior audit): `Rig.BloodySussy` **526 bones** +
  `Rig.Base.BloodySussy` 104 bones. Prior walk script used the same
  Rigify FK names as Adri with a ±1.2 arm-down base; the new script
  re-measures. Already in the file: 4 `Esfera_acción` actions plus
  the walk-fix work — this pass adds arms-down + idle, deletes nothing.
- Proof (pending): same five files under `jessy/` — none exist yet.

### 5. Daldri — STAGED, proof pending

- Source: original copy (copied, not moved)
  `browser_downloads/sess-730209713/...-Daldri_Final_2.02_H9dlq2G.blend`
  (108,735,384 B, CC BY-NC-ND 4.0 per the prior report).
- Working copy: [daldri/working_copy.blend](daldri/working_copy.blend),
  104 MB, SHA-256
  `296a75dbaa0dd5ffda0141da0fae4ae0cc6d47bf0fa470f1d44b071e96f747a2`.
  Note: the SHA matches the prior report's recorded original hash
  prefix `296a75db…`, consistent with a straight copy.
- Rig (prior bone list): `Daldri Rig`, **1,046 pose bones**
  (the phone-GLB audit records the skin as 1,047 joints — a
  one-count difference to resolve in the Blender run's log, not
  papered over here). FK arm bones verified by name:
  `upper_arm_fk.L/R`, `forearm_fk.L/R`, `hand_fk.L/R`, plus
  `eye_master.L/R`, `ORG-eye.L/R`, jaw/brow/lid bone sets for
  face — the runner's log will name which gaze/face bones it keyed.
- Original actions: **0**, so Daldri's idle is AUTHORED. Prior
  Pass 2 motion exists Blender-side in `daldri-work/` but is not
  in the phone file; this pass does not claim it.
- Proof (pending): same five files under `daldri/` — none exist yet.

### 6. Pond — STAGED, proof pending — IK rig, arm method may differ

- Source: boots-fixed working copy
  `pond-boots-work/pond_boots_work.blend` (14 MB) — the Pond-method
  file with black thigh boots, gold trim, green frog feet, dark
  green hair and brown goggles restored. Intake original
  (`pond-boots-work/wh-source/intake/Tsuyu Asui IK.blend`,
  14,248,117 B) untouched.
- Working copy: [pond/working_copy.blend](pond/working_copy.blend),
  14 MB, SHA-256
  `a0f4f1477a8e9f0086e92591515d7ad600b195cce41b42207d5bf187251cb7a5`.
- Rig (boots report): `tsuyu rig`, **224 bones**, with
  `foot.L/R`, `toe.L/R`, `shin.L/R`, `thigh.L/R`, `Knee.L/R`.
  This is **not** a Rigify FK rig, so the script's FK candidates
  may not match: it falls back to generic `upper_arm.L/R` /
  `shoulder.L/R` names and logs whatever it finds. **If no arm
  bone matches, Pond's arms are recorded STILL in the run log and
  the next step is a hand-posed IK pass on her own rig — not a
  substituted rig and not a faked pose.**
- Proof (pending): same five files under `pond/` — none exist yet.
  Pond is the smallest file (14 MB) and the best first render once
  the competing jobs clear, if the order needs re-sequencing.

### 7. Kasumi — STAGED, proof pending — LARGE-LOAD RISK, last in order

- Source: original copy (copied, not moved)
  `browser_downloads/sess-730209713/...-DOA_-_Kasumi.blend`
  (335 MB — LARGE-LOAD, same class as Adri's original).
- Working copy: [kasumi/working_copy.blend](kasumi/working_copy.blend),
  335 MB, SHA-256
  `fa618bedc1679bcd66974d8c55bafd4cb8fd334122fdc17dcc47f24cfda4b73e`.
- Rig (prior inspect): `Kasumi_rig`, **875 bones**. The prior
  `rig_check.json` bone-name list appears truncated (only ~200
  names readable in it), so Kasumi's FK arm-bone names are **not**
  verified from that file — the script's candidate/fallback search
  plus its run log are the verification, and the proof picture is
  the check. Face bones seen in the partial list: `head eyeball
  left/right`, `head eyelid upper/lower left/right`, `head jaw`,
  brow/lid sets — gaze/blink routes are plausible but unproven
  until the run.
- Risk: a 335 MB blend plus Cycles frames may OOM on this 7.7 GB
  VM even running alone. If Kasumi fails on memory, the honest
  next step is the low-memory route (strip to the body mesh,
  downscale images to ≤1024, 384 px — as the video 143 render
  does) or the free-GPU pipeline in `free-gpu-work/` (Kaggle
  first, Colab second, no paid GPU without Jay; a GPU job needing
  Jay's sign-in goes through the browser's secure sign-in flow,
  which this subagent cannot do). Kasumi is last in order, so the
  other six are not held up by it.
- Proof (pending): same five files under `kasumi/` — none exist yet.

## What is still T-posed or still (before the Blender run)

Honest pre-run list — the run log will replace this with measured
results, and anything still on this list after the run stays on it:

- All seven: no new proof exists yet, so **no character is
  certified out of T-pose by this job yet**. Prior T-pose/arm
  states are unchanged until the runner produces pictures.
- Fingers: no finger/thumb bone was found by name in the Adri
  prior list; fingers are expected STILL in this idle pass for all
  characters unless the run log finds and keys them (the script
  does not key fingers — it reports them).
- Legs: sway only by design in this pass (feet planted). A real
  walk is separate work; the existing CMU 07 walks for
  Adri/Jessy/Kiriko are the walk route, with their own arm fixes
  still owed in the walk job's terms (zombie arms rejected).
- Face where a file has neither blink/smile keys nor face bones:
  recorded STILL in the run log, needs authored morphs — the
  script invents none.
- Wiggle/jiggle: not baked in this pass (see above).

## What needs Jay's judgement before anything lands

1. **See the proof first.** Nothing from this pass lands until
   `relaxed_arms.png` / `idle.png` / `expression.png` /
   `motion.mp4` exist per character and Jay has seen them. The
   arms-down angle is measured in-script but unproven on screen.
2. **Qhala's drive rig** (1,463-bone `qhala_rig` vs 774-bone
   metarig) — land only the version whose proof visibly moves.
3. **Authored vs original motion:** Kiriko and Daldri have 0
   original actions, so their idle here is authored. Jay decides
   whether authored idle is acceptable as their life set or
   whether a CMU/Quaternius retarget is owed next.
4. **Pond's IK arms:** if the run finds no matching arm bones,
   Jay decides whether to author an IK arm pose or leave Pond's
   arms as-is.
5. **Kasumi memory risk:** if the 335 MB blend OOMs, Jay decides
   between the low-memory local route and the free-GPU route
   (which needs his browser sign-in).
6. **Not this job, do not confuse with it:** Adri's missing hair
   in the phone GLB, Kiriko's missing Mask/panty meshes and
   EyeMoisture texture, Qhala's missing morph targets, Jessy's
   missing normal maps, and Daldri's face-texture issue are
   all-models-fix items, not fixed here. This pass only adds
   arms-down + idle motion on staged copies.

## Files produced by this job (staged only)

- [RIG-MOTION-REPORT.md](RIG-MOTION-REPORT.md) (this file)
- [pose_idle.py](pose_idle.py) (Blender script, syntax-checked)
- [run_rigmotion.sh](run_rigmotion.sh) (sequential runner, syntax-checked)
- Per-character folders, each currently holding only its staged
  working copy (proof files to be added by the runner):
  [adri/](adri/) · [kiriko/](kiriko/) · [qhala/](qhala/) ·
  [jessy/](jessy/) · [daldri/](daldri/) · [pond/](pond/) ·
  [kasumi/](kasumi/)
- Nothing pushed, nothing landed, no live file touched, no cache bump.
