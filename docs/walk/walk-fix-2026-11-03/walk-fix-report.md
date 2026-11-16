# Walk fix + Jessy arms fix + Kiriko inhuman relabel — 2026-11-03

Plain summary: Adri's rejected zombie walk is replaced by a real motion-capture
walk. Jessy's arms no longer stick up in a T-pose while she walks. Kiriko's old
authored motion is saved as an "inhuman walk" and is no longer counted as her
normal walk; she gets the same real walk instead. All walks come from the same
real capture, re-tuned per character, never from a dance, never from a game file.

## Source (all characters)

- CMU Graphics Lab Motion Capture Database, subject 07 trial 01, file
  `07_01.bvh`, BVH frames 172–300, downsampled every 4 frames to 33 keys at
  30 fps, in-place loop (forward travel stripped, bob/sway kept).
- Licence: CMU — free for all uses, may be copied/modified/redistributed,
  may NOT be resold as motion data directly. Attribution on publication:
  "The data used in this project was obtained from mocap.cs.cmu.edu.
  The database was created with funding from NSF EIA-0196217."
  Use here is private, non-commercial, not resold, not published as data.
- Loop check (all characters, same cycle): max 0.0647 rad, mean 0.0206 rad
  between first and last pose. Arms: real capture swing, opposite legs,
  relaxed elbows, hands not stiff. Legs: real gait cycle, feet near the floor
  in an in-place loop (travelling foot-plant lock is NOT claimed).
- No tracked study video on disk contained a usable walk (videos 1–14 and
  15–58 are dance, exercise, talking-head, cooking, cleaning, etc.), so no
  dance was retargeted as a walk, and the old authored keys were NOT sped up
  to fake a walk.

## Adri — RETARGETED walk, video done (body-only proof)

- Video: `walk-fix-2026-11-03/adri-glb/adri_walk_retargeted.mp4`
  (480x480, 10 fps, 30 frames, 3.0 s — 10 sampled frames looped x3).
  Sampled frames 1, 4, 7, 10, 13, 16, 19, 25, 28, 31; frame 22 missing
  (OOM-killed twice, to be filled in a quiet window, NOT faked by duplication).
- Keyed walk: `walk-fix-2026-11-03/adri/adri_walk.blend` (33 frames, full
  textured Adri with hair/clothes, loop as above). Full-blend textured
  renders are still owed when RAM allows — the video is body-only GLB proof
  (no hair/clothes in that GLB), stated plainly, not a full showcase.
- What changed vs the rejected AUTHORED_LIFE walk: arms are real capture
  swing (relaxed, down at sides, opposite legs) instead of zombie-stiff;
  legs are a real gait cycle instead of authored steps.
- Arms-down note: Adri's .blend rest pose is a T-pose, so the .blend walk
  needs the same base arm-down offset as Jessy (1.2 rad) before it is
  rendered. Script ready: `walk-fix-2026-11-03/adri/key_adri_armsdown.py`
  (includes lagged pectoral jiggle keys). The GLB video did NOT need the
  offset because that GLB's rest arms are already down.
- Jiggle: Adri's new set as delivered so far has NO jiggle bake in the GLB
  video. The arms-down .blend script adds lagged pectoral keys (lag 2
  frames, max 0.12 rad) — lag/settle keys, NOT a Wiggle Bones bake.
  A real Wiggle bake is still owed.

## Jessy 2.0 — T-pose arms FIXED, walk video rendering

- Order: Jay 2026-11-03 ~12:03 — "she's moving a lot better, but her arms
  are up in T-pose — fix that."
- Root cause found and fixed: Jessy's Rigify rest pose IS a T-pose
  (upper arm direction 0.995, 0.028, 0.092 — almost perfectly sideways).
  The BVH delta alone is small at cycle start, so arms stayed at rest.
  Fix: base arm-down offset (L -1.2 rad, R +1.2 rad, forearm base 0.3 for
  relaxed elbows) added to the walk delta, plus IK_FK=1 on all limb parents
  so the FK controls actually drive the mesh. Posed from the ORIGINAL blend
  (`Jessy_v2.blend`), NOT the rejected phone GLB (Rigify FK does not move
  that GLB's mesh, torso rotation tore clothing).
- Measured arms after fix: frame 1 L (0.269, -0.138, -0.953), R (-0.415,
  -0.175, -0.893); frame 16 L (0.446, -0.357, -0.821), R (-0.261, -0.148,
  -0.954) — all mostly down, never horizontal. Verified on screen at
  frame 1 and frame 10: arms down at sides, swinging opposite legs.
- Keyed walk: `walk-fix-2026-11-03/jessy/jessy_walk.blend` (33 frames,
  WALK_RETARGETED_CMU07_01, loop as above).
- Jiggle: lagged keys on 6 bones (breast.L/R, breast.L.001/R.001,
  Butt.L.000/R.000), lag 2 frames, max 0.050 rad — lag/settle keys, NOT a
  Wiggle Bones bake. A real Wiggle bake is still owed.
- Video: DONE — `walk-fix-2026-11-03/jessy/jessy_walk_retargeted.mp4`
  (480x480, 10 fps, 33 frames, 3.3 s — 11 sampled frames looped x3).
  All 11 sampled frames rendered (1, 4, 7, 10, 13, 16, 19, 22, 25, 28, 31);
  frame 16 was OOM-killed once and retried alone successfully.
  Verified on screen at frames 1, 10, and 16: arms down and swinging
  opposite legs through the whole stride, never back up in T-pose.

## Kiriko (original, SultryRenders, NOT curvy) — inhuman relabel + new walk

- Order: Jay 2026-11-03 ~12:05 — "she is moving very weird and inhuman like
  as well — save that as inhuman walk, and get her walking sexier and any
  real animations that would fit her attached."
- Relabel: old motion kept unchanged at
  `fullbody-demos/kiriko/kiriko_pass2_motion.mp4` (AUTHORED_LIFE, frames
  0001–0091), relabelled **INHUMAN_WALK** — kept for reference, never
  presented as her normal walk, never counted in her walk total. Record:
  `walk-fix-2026-11-03/kiriko/kiriko_inhuman_walk.md`.
- New walk: same CMU 07_01 cycle, posed through `Kiriko_RIGIFY` FK only
  (Daz `Kiriko` bones only copy them, never keyed directly).
  Arms: Kiriko_RIGIFY rest arms are an A-pose (0.672, 0.025, -0.741, about
  48 degrees out), so her base arm-down offset is 0.6 rad (L -0.6, R +0.6),
  not Jessy's 1.2. Measured after fix: frame 1 L (0.061, 0.034, -0.998),
  R (-0.240, 0.013, -0.971); frame 16 L (0.260, -0.187, -0.947),
  R (-0.062, 0.033, -0.998) — all down.
- Keyed walk: `walk-fix-2026-11-03/kiriko/kiriko_walk.blend` (33 frames,
  WALK_RETARGETED_CMU07_01, loop as above).
- Lighting: source file has NO camera and NO lights, so the render adds
  bright studio lighting (grey world, SUN + AREA) — bright lighting, no
  dark lighting unless Jay asks.
- Jiggle: NOT baked in this walk. Kiriko's pectoral bones (`lPectoral`,
  `rPectoral`) carry COPY_TRANSFORMS constraints, so direct jiggle keys
  would be overridden, and there is no named butt bone in the Genesis rig
  — none invented. Kiriko jiggle is still owed (Wiggle bake route).
- Real animations attached to Kiriko (no dance as a walk, no game file):
  1. WALK_RETARGETED_CMU07_01 — this walk (CMU, licence above).
  2. kiriko_retarget_v01_spine_stretch — earlier retarget, a stretch, not a walk.
  3. kiriko_authored_idle_60 — authored idle, not a walk.
- Video: NOT complete — keyed walk saved, frame 1 Workbench bright proof
  verified on screen (arms down, walk step, bright grey background,
  flat shading), but frames 4–31 are NOT rendered. Blockers, plainly:
  Cycles OOM-kills (exit 137) on Kiriko's file even alone (hair 153,025
  polys + 74 images + sibling load); Workbench MATERIAL succeeded once
  (frame 1), then Workbench started aborting on startup (exit 134, EGL
  surface error) for frames 4, 7, 10, 13, including with software GL;
  a sibling job is currently rendering Kiriko Cycles frames itself
  (deformation-work/kiriko/render_v3.py), so the machine is saturated.
  Retry plan: run the Workbench loop (render_wb.py + bright composite,
  one frame at a time) in a quiet window after that sibling job finishes,
  then assemble `walk-fix-2026-11-03/kiriko/kiriko_walk_retargeted.mp4`.
  Do NOT claim a Kiriko walk video until those frames exist.
  Textured Cycles renders for Kiriko remain owed (Workbench proof is
  flat shading, same as her portrait sets).

## Qhala — still owed

- Cycle JSON copied to her folder. Full `bip_` FK map NOT yet inspected —
  the Adri/Jessy Rigify FK names must NOT be assumed for her. No Qhala
  walk frames yet. She comes after Kiriko, same walk re-tuned per rig.

## Same arms rule, every model after

- Rigify .blend rest arms are a T-pose (Jessy) or A-pose (Kiriko) — never
  assume arms are down at rest. Measure the rest arm direction, add the
  base arm-down offset that brings arms to ~15 degrees out, then add the
  walk delta. Verify on screen at frame 1 AND mid-walk before calling
  arms fixed.
- Originals untouched; working copies only. No repo push from this job;
  docs staged for parent push from a re-verified HEAD. No deployed URL
  and no real-phone test are claimed.
