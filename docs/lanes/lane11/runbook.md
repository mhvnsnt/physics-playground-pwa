# Lane 11 runbook — one Blender job at a time, -t 1, Cycles 8, simplify 1

Order: Jessy (rendering) → Kiriko → Adri → Lae'zel female → FUTA.
Per character: inspect → build → validate (walk 7 + sit 37, arms check) →
full render → assemble videos → export GLB → verify GLB → set report.
Never run two Blender jobs at once in this lane. If a job is OOM-killed
(exit 137), retry in a quieter window; do NOT raise threads above 1 for
big blends (FUTA 803 MB, Adri 355 MB, Lae'zel 675 MB).

## Jessy 2.0 — RENDERING (render3.log, -t 1)

- Work: `lane11-work/jessy/jessy_work.blend`, config `lane11-work/jessy/config.json`
- After render: `python3 lane11-work/scripts/assemble.py lane11-work/jessy jessy`
  then export: `bash lane11-work/scripts/export_all.sh lane11-work/jessy`
  (fix: export_all currently passes `*_src.blend` glob — verify it resolves).
  Then `python3 lane11-work/scripts/verify_glb.py <glb> lane11-work/jessy/glb_verify.json`.
- Known Jessy facts: FK switch repair (14 ORG bones), arm baseline L -0.9 / R +0.9,
  1 skin normal map missing (author path), textures capped 1024, simplify 1.

## Kiriko (original, SultryRenders, NOT curvy) — NEXT

- Source copy: `lane11-work/kiriko/kiriko_src.blend` (28,463,254 B)
- Inspect: blender -b -t 1 --python lane11-work/scripts/inspect.py --
  lane11-work/kiriko/kiriko_src.blend lane11-work/out/kiriko_inspect.json
- Build: build_set.py build → kiriko_work.blend (auto rig = max bones;
  watch for FK/IK switch: Kiriko rig is NOT Rigify-FK style (lCollar/lShldrBend
  + abdomenLower/chestUpper) — the FK fix only applies to ORG- bones, so it
  should no-op; verify FK_SWITCH_FIXED count in the log).
- Arm signs: Kiriko bone local axes differ from Jessy's — validate walk 7 +
  sit 37 and CHECK arm height visually; if arms are T-posed or raised, flip
  the arm-z baseline signs for Kiriko in build_set.py via a per-character
  config value (add "arm_z": [left, right] support if needed — do NOT silently
  ship T-posed arms).
- Existing Kiriko material to keep listed (not double-counted): AUTHORED_LIFE
  demo → relabel "inhuman walk" (staged patch), RETARGETED_v01 (432f, NOT
  loop-clean, spine/hips/legs only), AUTHORED_idle_60 (root-bob only),
  canonical phone GLB 39,333,284 B (superseded by the new set GLB when measured).

## Adri — AFTER Kiriko

- Source copy: `lane11-work/adri/adri_src.blend` (355,696,902 B)
- Same pipeline. Adri rig: 727 bones ("Adri Rig"), FK-style chains
  (upper_arm_fk.L etc. per adri_bones.json) — FK switch repair may apply;
  check the log count. Adri blend is heavy: expect slow loads; -t 1 only.
- Old AUTHORED_LIFE demo → relabel "zombie walk / Frankenstein mummy walk"
  (staged patch, NOT counted as normal walk). Walk-fix job's mocap retarget,
  when it lands, replaces/extends this lane's AUTHORED walk — do not claim
  mocap here.

## Lae'zel female (default) — AFTER Adri

- Source copy: `lane11-work/laezel/laezel_src.blend` (675,653,991 B)
- Inspect FIRST: confirm which armature owns `BG3 Female Rig.001|Scene`
  (1–501) vs the main skinned rig; author the 9 AUTHORED clips on the rig
  that owns the REAL action if it is the main rig, else report the split
  and keep REAL in its own export path.
- Build set (9 AUTHORED) → validate → full render (bright, plain).
- REAL: `real_render.py` — pure REAL render step 5 (101 frames) + REAL_JIGGLE
  bake (amplitude 0.06 rad, period 48f, lag 0.8 rad) + arm diagnosis report.
  Video delivered = jiggle version ONLY if its label says
  REAL+AUTHORED-jiggle; pure REAL stays in the GLB untouched.
- GLB must contain: 9 AUTHORED + REAL full 1–501 + REAL_JIGGLE. Verify by
  re-parse (animation names, time ranges 0–16.7 s for REAL at 30 fps).

## Lae'zel FUTA (switchable mode only) — LAST

- Extract done. Inspect retry (OOM before): -t 1, quiet window.
- Same 9-clip pipeline on the FUTA rig ONLY. Staged doc at
  `lane11-work/futa/staged-futa-doc.md`. NO repo flag set by this lane.

## Qhala — COORDINATION ONLY, do not duplicate

- Fixed Pass 1: `missing-favorites-work/qhala/qhala_pass1_fixed.png`
  (720×960, Cycles 128, 810,421 B). Phone: `qhala_phone_fixed.glb`
  (29,317,240 B). Still owed by the separate Qhala job: Pass 2 motion,
  bone map/profile, live mini; eyes flat colours; head glTF warning status
  per that job (a later interim note says resolved — report per the Qhala
  job's own record, not this lane's). Headed viewer check still owed.
