# Blender lane — top-3 run result (Physique Lab)

Run date: 2026-11-02. Blender run headless (`--background`) from
`~/workspace/blender/blender-5.2.0-linux-x64/blender`.
No GitHub push made. No paid assets used. No model file left this workspace.
Plain version first: Blender itself works, a full human rig generates fine,
but the rig does NOT fit this little base mesh yet, and the jiggle add-on
does NOT actually swing in Blender 5.2 — the numbers are set, the motion
is not. Details and exact numbers below; nothing here is faked.

## Step 1 — Blender version: DONE

- `Blender 5.2.0 LTS`, build date 2026-07-14, build hash `fbe6228777e7`,
  branch `blender-v5.2-release`, Linux, Release build.
- Verified by running `blender --version` in this run, not copied from an
  earlier note.

## Step 2 — GoldenThumbs base + Rigify: PARTIAL (rig generates, fit is not done)

Source file: `~/workspace/local-models/primaries/golden-thumbs-feminine-humanoid-base-mesh.blend`
(CC0).

What the source file actually contains (measured in this run):

- Mesh `Character`: 623 verts, 609 faces (= 1,218 tris when triangulated),
  size 0.915 × 0.366 × 1.317 m. No armature, 0 bones, 0 vertex groups.
- Extra objects in the file: `Ground` plane (4 verts), Sun light,
  Thumbnail + Turntable cameras, Turntable Root empty.

What Rigify did in Blender 5.2 (built-in add-on, enabled OK):

- Human metarig added: **159 bones** (e.g. `spine`, `spine.001` … `face`,
  `nose`).
- `rigify_generate` succeeded: generated rig **`rig` with 706 pose/data
  bones**, including deform bones such as `DEF-spine`, `DEF-spine.001` …
  `DEF-pelvis.L`, `DEF-thigh.L`, `DEF-shin.L`.
- Saved as `blender-top3-work/golden-thumbs-rigified.blend`.

Why this is only PARTIAL, not a finished rigged character:

- The metarig was generated at its default size and was NOT fitted to
  this mesh: metarig is 1.98 m tall, the mesh is 1.317 m tall. Bone
  positions do not line up with the mesh's arms, legs, or head.
- Automatic weights were tried (`parent_set` type `ARMATURE_AUTO`) and
  technically ran: mesh parented to `rig`, 160 vertex groups created,
  all 623 verts got some weight — but only **16 groups are non-empty**,
  and the weights are wrong for an unfitted rig. Worst examples:
  `DEF-thigh.L` on 375 verts, `DEF-thumb.03.L` on 280 verts,
  `DEF-f_middle.03.L` on 271 verts (finger bones weighting most of the
  body). That mesh will NOT deform sensibly if posed.
- Saved skinned copy: `blender-top3-work/golden-thumbs-skinned.blend`
  (same warning applies — it carries these bad weights).

Still needed before this base is usable: fit the metarig to the mesh
proportions in Edit Mode, regenerate, re-do weights, and check a pose
by eye. That fitting step was not done in this run.

## Step 3 — Wiggle 2 jiggle recipe: BLOCKED (values set, no swing measured)

Recipe (from the blend-physics-playground script, same file as the
earlier pull-in run): stiffness 800 → 60 root → tip, damping 3.0 → 0.4,
base locked. Test chain: 5 bones `tail_01` … `tail_05`, 0.3 m each.
Add-on file used: `blender-top3-work/wiggle_2_ultimate.py`, Wiggle 2
version 3.2.0, `bl_info` says Blender 4.0.0 (copied from the prior
pull-in run's working copy, not re-downloaded here).

Values read back from the pose bones — set exactly as the recipe says:

| Bone | Stiffness | Damping |
| ---- | --------: | ------: |
| tail_01 (base) | 800.0 | 3.00 |
| tail_02 | 677.9 | 2.35 |
| tail_03 | 499.5 | 1.70 |
| tail_04 | 290.9 | 1.05 |
| tail_05 (tip) | 60.0 | 0.40 |

Whether the simulation actually swings — NO, not in Blender 5.2 headless:

- Test: root bone keyframed 0° at frame 1 → 40° at frame 20, held to
  frame 60. Tip position recorded every frame, once with Wiggle off
  (rigid control) and once with Wiggle on.
- Result: Wiggle-on tip = rigid tip to 4 decimal places at every frame
  (e.g. frame 60 tip `(0.0, -0.9642, 1.1491)` in both cases).
  **Maximum tip difference after the root stops: 0.0 m. No swing.**
- Why (two compounding breaks, both seen in the logs):
  1. 70 `KeyError` traces from the add-on's `update_prop`
     (`wiggle_2_ultimate.py` line 168, `b[prop] = self[prop]`):
     in Blender 5.2 the RNA property value is not found as an
     ID-property key, so the update aborts before `build_list()` runs
     and the add-on's simulation list stays empty — frame handlers
     then have nothing to simulate.
  2. Calling `build_list()` by hand does fill the list (1 object,
     5 bones) and the frame handlers do fire, but `wiggle_post` then
     throws `TypeError: vector[index] = x: assigned value not a
     number` every frame in `unflatten(parent.wiggle.matrix)` — the
     stored bone matrix contains NaN — and the tip still never moves.
- Documented fallback (NOT verified in this run): run the Wiggle 2
  step in Blender 4.x, matching the add-on's stated Blender 4.0.0
  target — Blender 4.x is not installed in this workspace, so this
  fallback is a plan, not a tested result. Alternative: bake the
  motion from the PWA jiggle lab (Verlet rope) instead.
- Do NOT present the stiffness/damping values above as a finished
  simulation. They are settings on bones, not motion.

## Step 4 — FBX + GLB export: PARTIAL (files exist, GLB is clean, FBX is bloated)

Exported from the skinned state (Character + `rig` selected only;
widget meshes, Ground, cameras and the metarig template excluded):

- FBX: `blender-top3-work/exports/golden-thumbs-rigified.fbx`,
  6,338,092 bytes (6.1 MB).
- GLB: `blender-top3-work/exports/golden-thumbs-rigified.glb`,
  254,632 bytes (249 KB).

Re-import check (fresh Blender, files read back in):

- GLB re-import: `Character` 668 verts / 1,218 tris (matches the source
  1,218 tris; vert count differs because export splits verts),
  `rig` 706 bones. One extra mesh rides along: `Icosphere`,
  42 verts / 80 tris (a Rigify widget shape leaking into the export).
- FBX re-import: `Character` 19,490 verts / 38,976 tris — 32× the
  source tri count — and `rig` 1,052 bones (vs 706 in Blender).
  Cause not yet diagnosed; **do not use this FBX as a phone asset
  until that bloat is investigated**. The GLB is the cleaner of the two.
- Both exports carry the bad automatic weights from Step 2, so both
  are experimental/unfitted, not a finished character.

Note on an earlier misread in this run: the first export script's
weight-counting loop crashed (`Vertex not in group`, then a tuple
unpack error) — that was a bug in my counting code, NOT in the
parenting itself. The corrected check (reading `.group` / `.weight`
on each vertex-group element) is what produced the 160-group /
16-non-empty result above.

## MPFB: NOT RUN (not claimed)

- The MPFB add-on itself is NOT local. `mpfb-system-assets-cc0.zip`
  (268 MB) contains only system assets — 517 files of skins, eyes and
  similar data, no add-on code — confirmed by listing the zip in this
  run. So MPFB did not run here, and no MPFB result is claimed.
- Also present but not used in this run:
  `human-base-meshes-bundle-v1.4.1.zip` (49 MB, contains
  `human_base_meshes_bundle.blend` plus thumbnails).

## Verdict per step

1. Blender version — DONE: 5.2.0 LTS, build 2026-07-14, verified live.
2. Rigify rig — PARTIAL: 159-bone metarig → 706-bone rig generates in
   5.2, but unfitted (1.98 m rig vs 1.317 m mesh) and automatic weights
   are wrong (16/160 groups non-empty, finger bones on 270+ verts).
3. Wiggle 2 swing — BLOCKED: recipe values set exactly, but tip motion
   vs rigid control is 0.0 m in 5.2 headless; KeyError + NaN-matrix
   breaks documented; Blender 4.x fallback is untested here.
4. FBX + GLB export — PARTIAL: FBX 6.1 MB (re-imports bloated at
   38,976 tris / 1,052 bones, do not ship), GLB 249 KB (re-imports
   clean at 1,218 tris / 706 bones, plus a stray 42-vert Icosphere);
   both carry unfitted weights.
5. This report — DONE.

## Landing list (all under ~/workspace, nothing pushed)

- Report: `~/workspace/blender-top3-run.md` (this file)
- Rigified base: `~/workspace/blender-top3-work/golden-thumbs-rigified.blend`
- Skinned copy (bad weights, experimental only):
  `~/workspace/blender-top3-work/golden-thumbs-skinned.blend`
- FBX export (bloated on re-import, do not ship):
  `~/workspace/blender-top3-work/exports/golden-thumbs-rigified.fbx`
- GLB export (cleaner, plus stray Icosphere):
  `~/workspace/blender-top3-work/exports/golden-thumbs-rigified.glb`
- Work scripts + measured JSON (inspect, Rigify, Wiggle swing tests 1–2,
  export, re-import verification):
  `~/workspace/blender-top3-work/inspect_and_rigify.py`,
  `~/workspace/blender-top3-work/wiggle_swing_test.py`,
  `~/workspace/blender-top3-work/wiggle_swing_test2.py`,
  `~/workspace/blender-top3-work/export_rigged2.py`,
  `~/workspace/blender-top3-work/verify_exports.py`,
  `~/workspace/blender-top3-work/inspect_result.json`,
  `~/workspace/blender-top3-work/wiggle_swing_result.json`,
  `~/workspace/blender-top3-work/wiggle_swing_result2.json`,
  `~/workspace/blender-top3-work/export_result2.json`,
  `~/workspace/blender-top3-work/verify_exports.json`
- Wiggle 2 add-on + recipe copies used (from the prior pull-in run,
  not re-downloaded):
  `~/workspace/blender-top3-work/wiggle_2_ultimate.py`,
  `~/workspace/blender-top3-work/setup_jiggle_bones.py`

## Next steps (not done, for the parent to schedule)

1. Fit the metarig to the 1.317 m mesh, regenerate, redo weights, pose-check.
2. Install Blender 4.x (or test Wiggle 2 in the 5.2 GUI) and re-run the
   swing test until the tip actually moves; only then bake a chain.
3. Diagnose the FBX 32× tri bloat before any FBX ships; prefer the GLB
   meanwhile, minus the stray Icosphere.
4. Install a version-checked MPFB add-on before claiming any MPFB result.
