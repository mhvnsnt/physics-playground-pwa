# Blender lane — pull-in item 5, RUN RESULT (not a claim of a finished simulation)

Blender used: ~/workspace/blender/blender-5.2.0-linux-x64/blender,
Blender 5.2.0 LTS, headless (`--background`), 2026-11-02.
Recipe: blend-physics-playground scripts/setup_jiggle_bones.py
(stiffness 800 -> 60, damping 3.0 -> 0.4 root -> tip, base locked).
Addon: blend-physics-playground addons/wiggle_2_ultimate.py
(Wiggle 2, version 3.2.0, bl_info says Blender 4.0.0).

## What was actually run

1. Created a test armature in Blender, 5 bones tail_01..tail_05,
   connected root -> tip, 0.3 m per bone.
2. Installed the Wiggle 2 addon file, enabled it, selected the chain
   in Pose Mode, ran setup_jiggle_bones.py main().

## What actually happened

- SETUP_OK. Bone values, read back from the pose bones:
  - tail_01: stiff 800.0, damp 3.00
  - tail_02: stiff 677.9, damp 2.35
  - tail_03: stiff 499.5, damp 1.70
  - tail_04: stiff 290.9, damp 1.05
  - tail_05: stiff 60.0, damp 0.40
  These match the recipe ramp exactly (power curve t**1.3 for stiffness,
  linear for damping).
- WARNING, not hidden: during addon enable, Blender printed KeyError
  traces for 'wiggle_gravity' and 'wiggle_chain' (addon update_prop),
  and "addon_utils.disable: wiggle_2_ultimate not loaded". The addon
  is written for Blender 4.0, not 5.2. The recipe values are set on
  the bones, but that alone does NOT prove the Wiggle 2 simulation
  itself runs correctly in Blender 5.2.

## What was NOT verified (so item 5 is PARTIAL, not DONE)

- No timeline scrub, no baked keyframes, no rendered motion: the tip
  swinging vs the base holding was NOT measured in this run.
- Gravity Collider (blend-physics-playground tools/bone-physics/):
  documented step only in this task, NOT run — no verified addon
  file was loaded for it in this run.
- No real model: the test armature is 5 procedural bones, NOT Adri,
  Kiriko, Qhala, or any downloaded character.

## Documented Blender steps (from the recipe, for the real run)

1. Blender 5.2, open the character .blend, Pose Mode.
2. Install + enable Wiggle 2 (expect the 5.2 warnings above; test
   the simulation on one chain before trusting it on a full character).
3. Select one chain root -> tip, run setup_jiggle_bones.py.
4. Scrub the timeline: base must hold, tip must swing. If the tip
   does not swing in 5.2, fall back to Blender 4.x for the Wiggle 2
   step, or to the PWA jiggle lab (Verlet rope, stiffness 60,
   damping 1.4) and bake that motion — do not present the set values
   as a finished simulation.
5. One chain at a time, never stacked, per the universal-skeleton
   pipeline. User confirms the feel per character in preview before
   any profile is final.
