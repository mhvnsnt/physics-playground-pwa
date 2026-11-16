# No-Regeneration Pipeline — if the original loads perfect, DO NOT regenerate it

Plain words first. This is Jay's correction, written down as a rule so
nobody re-does it by accident:

> Models come over perfect when downloaded and loaded directly —
> textured, no issues, just fine. Muse's own start/conversion pipeline
> is what broke them (rig / texture / T-pose loss in Muse's handling),
> NOT the original downloads. Do NOT blame the source files.

A full model file regeneration — re-rigging a model that already has a
rig, re-skinning it, rebuilding its materials — does not make sense
when the original already loads perfect. It is slower, lower quality,
and it is where the losses happened. This pipeline replaces it.

## The gate — check this first, every time

**If the original loads perfect, DO NOT regenerate — link it, verify
it, derive a phone copy, done.**

1. Load the original as-is. Blender `.blend` in Blender, no delete,
   no decimate, no strip, no re-rig before the check.
2. Measure: armatures + bone counts, meshes + verts/polys, materials,
   images packed / present / missing, shapekeys, actions/clips.
   Script: `tools/blender5/no_regen_check.py` (same check as
   `tools/blender5/original_first_check.py`, kept generic).
3. If rig + textures + shapekeys are present, the original PASSES.
   Stop. The original is now the source of truth. Everything after
   this is a *derived copy*, never a replacement.
4. If something is genuinely missing (0 bones, no skin, no materials
   at all), only THEN does a rig/skin step start — and it is logged
   as "original was unrigged", never as "original was broken".

## Step 1 — Link and Append, not regenerate (Blender, free, built in)

- Keep the original `.blend` as the source of truth, local only —
  model files are NEVER pushed to a public repo; this repo is private
  and snapshot pushes reject binaries anyway.
- In a new work file, use File > Link (or Append) to bring in the
  original collections / armatures / meshes. Linking keeps one
  source: fix the original once, every linked file sees it.
  Appending copies it into the work file — use it only when the work
  file must travel alone.
- Never edit the linked original in place to "fix" a phone copy.
  Phone changes (decimation, LOD, texture compression) go on the
  phone copy only.
- Rigify / Genesis controls, IK, drivers and constraints live in the
  `.blend`. A GLB phone copy will NEVER contain them (see Step 3).
  That is normal, not a failure — the `.blend` is the rig.

## Step 2 — Diffeomorphic: Daz Genesis into Blender without re-rigging (free)

Diffeomorphic is the free, industry-standard bridge for Daz Genesis
figures into Blender. It is NOT a re-rigger: it imports the Genesis
figure with its own rig, poses, morphs and materials intact.

- Rig choice on import: MHX (better for importing Daz poses and
  animations) or Rigify (better for original Blender animation).
  Morphs cannot be added after rig conversion — decide before.
- What it preserves: Genesis rig, Daz poses / animations, morphs /
  shapekeys, materials as far as Blender can read them.
- What it does NOT do: it does not create a Genesis figure from
  nothing, and it does not licence Daz content. Only import figures
  Jay legally owns, private use only.
- Status in this job: Diffeomorphic was NOT installed and NOT tested
  with a fresh Daz import here — there is no Daz Studio / Daz content
  library on this VM, and Daz ownership was not confirmed. The steps
  above are the documented path; do NOT claim a Diffeomorphic import
  was proven until one actually runs and its bone / morph / texture
  counts are measured. Kiriko in this job is already a Blender
  Genesis figure (Genesis 246 + Rigify 624), so she proves the
  *result* of that kind of import, not a fresh Diffeomorphic run.

## Step 3 — glTF / USD interchange: phone copy only, and what it drops

- Phone copy format: glTF 2.0 / GLB, embedded textures, DEF bones +
  skin + baked clip only. That is all a phone needs, and all glTF
  can carry from a Rigify/Genesis rig.
- What glTF DROPS, always: CTRL / MCH / ORG control bones, IK
  chains, drivers, constraints, Rigify widgets, and (in practice on
  Daz materials — see Kiriko reference) texture links that are not
  in a plain Principled BSDF node tree. Never present a GLB as "the
  rig". The rig is the `.blend`.
- USD (Universal Scene Description) is the other industry-standard
  interchange format, used by Unreal / Pixar pipelines, and it keeps
  more scene structure than glTF — but it is NOT a phone format
  here, and it was NOT tested in this job. Use glTF for the phone,
  USD only if a desktop / Unreal lane asks for it and proves it.
- Proven gap, Kiriko 2026-11-03: a full body+hair+brows+lashes GLB
  exported at 140,996,100 bytes, 4 meshes, 629 nodes, 1 skin,
  624 joints, 29 materials — but 0 textures / 0 images in the GLB,
  while the .blend loads with 74 images, 0 missing. Fix the texture
  step (pack, bake to Principled BSDF, re-export and re-measure) —
  do NOT re-rig to fix a texture-export gap.

## Step 4 — Retargeting tools: ONLY when the original is unrigged or the clip is foreign

These are retargeting / new-rig tools, NOT a default step for an
already-rigged model. Use them only in these cases:

| Tool | Free / paid | Use it ONLY when |
|---|---|---|
| Rigify (Blender, built in) | Free | Model is unrigged, or a new original rig is wanted in Blender. 706-bone generated rig, DEF/ORG/MCH + controls. See docs/rigify-workflow.md. |
| Auto-Rig Pro (Blender add-on) | Paid (price varies by store, check live — do NOT quote a stale price) | Unrigged model, or retargeting Mixamo / CC / Daz / VRoid skeletons while keeping weights (Quick Rig). |
| AccuRIG (Reallusion) | Free | Unrigged humanoid, good fingers, FBX/USD out, no face rig reported. |
| Mixamo auto-rigger (Adobe) | Free with Adobe ID | Clean unrigged humanoid, or free generic motion clips (FBX) to retarget onto an existing rig. Bipedal humanoids only. |
| Unreal IK Rig + Retargeter (UE 5.8) | Free with Unreal | Retargeting a clip onto a different Unreal skeleton via chains (spine/arms/legs/head). |
| Blender Retarget extension (5.0+) / Rokoko retargeter | Free / freemium | Retargeting a foreign FBX/BVH clip onto the existing rig. |

Retargeting rule: bone-name + rest-pose + scale map first (the
21-job universal bone map, WH-Canonical-22), copy rotations for all
bones, location only for root/hip, bake to DEF bones, keep the source
clip separate, label the result RETARGETED — never embedded.

## Step 5 — Optimise the phone copy ONLY, never the original

- LOD / decimation: phone copy only. Kiriko hair alone is 153,025
  polys — that is the phone problem, not a reason to touch the
  original. Decimate the phone hair mesh, keep the original hair.
- Texture compression: phone copy only — JPEG / KTX2 / Basis for
  the GLB, original textures stay full size beside the .blend.
- Mesh compression: Blender's glTF exporter ships Draco and meshopt
  libraries. Draco export FAILED on Kiriko in Blender 5.2 (exporter
  error, no file produced) and meshopt was NOT proven on this file.
  Do NOT claim a compressed phone GLB until one exports and parses.
- Shapekey preservation check: count shapekeys in the original
  (Kiriko Mesh: 415) and in the phone copy, and report the difference.
  A phone copy that silently drops all shapekeys is not "the same
  model, smaller" — it is a different, lesser copy, and must be
  labelled as such.
- Bone map reuse: the 21-job universal map lets one animation work
  across rigs (Genesis, Rigify, Unreal Manny/Quinn) without
  re-rigging any of them. That is the optimisation that replaces
  regeneration: reuse the animation, keep the rig.

## Checklist — the no-regeneration gate, in order

- [ ] Original loaded as-is, measured (bones, verts, materials,
      images, shapekeys, actions) — numbers in a JSON, not adjectives.
- [ ] Gate passed? Rig + textures present = DO NOT REGENERATE.
- [ ] Original linked (not copied-and-edited) as source of truth.
- [ ] Phone copy derived, measured against the original, texture
      gap (if any) named, not hidden.
- [ ] Phone copy optimised (LOD / texture / compression) on the copy
      only, original untouched.
- [ ] Animations: embedded, retargeted, or authored — labelled
      exactly, never mixed up.
- [ ] Nothing pushed to the repo except text/code/docs. Model files
      stay local / private.

## What is still NOT done

- Phone live test of a Kiriko phone copy, phone in Jay's hand.
- Jay per-character profile confirmation (drafts only, never
  auto-applied).
- Pages live URL (repo has no Pages deploy job; that Settings step
  remains Jay's, link never guessed).
- A textured Kiriko phone GLB (GLB texture-export gap above, fix and
  re-measure owed).
- A proven compressed (Draco/meshopt) phone GLB.
- A proven fresh Diffeomorphic import (steps documented, run owed).
- USD interchange test (not a phone format here, not tested).
