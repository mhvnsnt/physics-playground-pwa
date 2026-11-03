# Blender Original-First Pipeline — the loaders that get it right first time

Plain words first. This is the pipeline Physique Lab now uses, in this order,
and it replaces the old broken-GLB-first order.

## The rule

**Original first, phone copy second.**

1. Load the original file the way it was downloaded — a Blender `.blend`
   loaded in Blender, or a rigged model loaded on a phone viewer that reads
   it as-is. That is how a model comes over perfect: textured, rigged,
   moving, no issues.
2. Prove the original works, with numbers, before anything is converted.
3. Only then make a phone copy (GLB). Check that copy against the original,
   number by number. If a step loses texture, rig, or movement, that step
   is wrong — not the download.

Do NOT blame a download for a loss this pipeline creates. User correction
2026-11-02: models come over perfect when downloaded and loaded up
directly. Muse's start/conversion pipeline is what broke them. Fix the
pipeline, do not argue with the download.

## The two loaders that get it right

### 1. Blender, loading the original `.blend` directly

Blender reads a `.blend` as the artist saved it: Rigify controls, IK
chains, drivers, constraints, shapekeys, and texture links. Nothing is
re-exported on load. That is why it works first time.

Blender lane in this repo, text/code only, no model files pushed:

- Script: `tools/blender5/original_first_check.py`
- Run it in Blender 5.2 (it needs Blender; it cannot run on a machine
  with no Blender installed — say so, do not fake a run):
  `blender --background --python tools/blender5/original_first_check.py -- <blend> <outdir>`
- What it does, in order, and it does NOT delete objects, decimate, or
  strip meshes before the check:
  1. Opens the original `.blend` as-is.
  2. Counts armatures and bones, split into Rigify groups: DEF- (deform),
     CTRL- (control), MCH- (mechanism), and other. The full Rigify rig
     stays in the `.blend` — it is the main rig lane.
  3. Counts actions/clips, and names the main clip.
  4. Counts images: packed images, and image paths that are present on
     disk vs missing. It then packs textures (File > External Data >
     Pack Resources, `bpy.ops.file.pack_all()`) and recounts. A missing
     texture is reported as a count, never hidden.
  5. Counts meshes, vertices, triangles, materials, and shapekeys.
  6. Writes `original_first_check.json` and prints it.
- Pass/fail gates, before any GLB may be called "wired":
  - PASS: original opens, at least one armature, at least one clip
    (or an explicit "no clip in source" note — then movement must come
    from a retarget, labelled as such, not claimed as embedded).
  - TEXTURE gate: if missing images > 0 after packing, the phone copy
    must be labelled clay/procedural, never "textured". Real textures
    are only claimed when the GLB check below shows images > 0.
  - Only after those gates does the script export a phone GLB, with
    animations on, force sampling on, frame range on, and image format
    AUTO (embedded when present). The GLB is a phone copy, not the rig.

### 2. Prisma-like phone viewer (public UX patterns only)

Do NOT reverse-engineer or copy Prisma 3D proprietary code. This viewer
is built from public UX patterns only, and it is Jay's own Prisma
experience that proves the pattern: a rigged model loaded as-is, tap to
select, drag to rotate/orbit, pinch to zoom, and it moves.

Served lab in this repo: `lab/lab-original-viewer.js`, lab name
`originalviewer`, title "Original Viewer". It runs inside the Lab tab,
on the model already loaded there. It does not load a model file itself
and it does not re-export anything.

- Model-first: the Lab tab viewport is the view. Slim hint only.
- Tap / drag to rotate/orbit, pinch/scroll to zoom — OrbitControls
  owns the camera, the lab never claims the pointer
  (`onPointerDown` returns false).
- Lights are checked on enter (hemisphere + key + rim, added only if
  the scene has none), so a clay model is never black on a dark
  background for a missing-light reason.
- Camera is fitted to the loaded model on enter
  (`ctx.frameObject(model)`), not a guessed position.
- Clip auto-plays on load: first clip, preferring a clip with "Scene"
  in its name, on LoopRepeat. Pause is a button. If there is no clip,
  the lab says "No clip in this model" plainly — it never sits in
  T-pose and pretends to be moving, and it never claims a retargeted
  clip is embedded.
- Controls, simple labels only: Play / Pause, Reset view, status
  (Playing / Paused / No clip). No formulas, no bone names, no test
  numbers in the toolbar. Technical detail lives in docs, not the view.

## GLB matching check (phone copy vs original)

- Script: `tools/glb_match_check.py` (standard library only, no Blender).
- It parses a GLB's JSON chunk and compares it to
  `original_first_check.json`: skin joints, animation channels and
  duration, images/textures, meshes, nodes, triangles.
- A GLB is MATCH only when: skin joints > 0, animation channels > 0
  and duration > 0 (so it is not just a rest T-pose), and images match
  the packed-image count. Otherwise it is MISMATCH, with the exact
  field that differs, and it must not be called wired.

## Lae'zel, original-first proof (see docs/laezel-original-first-check.md)

- Original: `Lae'zel.blend`, BG3 Female Rig, 417 bones (prior Blender
  5.2 measurement), clip `BG3 Female Rig.001|Scene`, frames 1-501.
- Local copy difference, stated plainly: the local zip on this VM
  contains ONLY `Lae'zel.blend` (675,653,991 B), no texture folder and
  no texture files. That local copy therefore cannot prove real
  textures here. Jay's direct download, loaded directly, is the perfect
  reference — if the local copy differs from it, re-load from Jay's
  perfect copy; do not fake textures onto the local copy.
- Phone copy measured here (no Blender run on this VM, Blender is not
  installed here now): `laezel_real.glb`, 4,756,452 B, 1 animation,
  1,251 channels, 418 skin joints, 2 meshes, 421 nodes, 0 images,
  0 textures. So the phone copy is MATCH on rig/clip, MISMATCH on
  texture — clay/procedural only, never "textured". That is a pipeline
  result to fix by re-loading the perfect original, not a property
  of Jay's download.

## What is NOT done

- Blender lane script run on Lae'zel on this VM: NOT run (no Blender
  here now). The script is wired and documented; run it on a Blender
  5.2 machine and land the resulting `original_first_check.json`.
- Phone live test, live-browser poke, Jay per-character profile
  confirmation: NOT done.
- Deployable Pages live URL: NOT verified (see docs/deployable-build-laezel.md
  for the exact Pages Settings step). Local route:
  `python3 -m http.server`, then `http://127.0.0.1:8000/`.
- No GLB/blend/rar/texture/video is pushed via snapshot push.
