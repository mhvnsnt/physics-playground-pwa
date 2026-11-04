# Rigify finish — GoldenThumbs + heavy model + Wiggle 2

Plain language, measured only. This finishes the partial-skin gap from the first Rigify proof.

## Root cause found (GoldenThumbs)

The base mesh ships with a Mirror modifier and only one side of the body in its base vertices
(623 verts, x 0..0.458). The first Rigify run parented the half mesh, so only left-side
groups got weights: 16/160 groups, all .L.

Fix, in order:
1. Apply the Mirror modifier first. Mirrored mesh: 1,220 verts, 1,218 polys, width 0.9152, height 1.3168, x -0.4576..0.4576, z -0.0237..1.2931.
2. Per-bone landmark fit in EDIT mode: spine chain made continuous (spine, spine.001, spine.002, spine.003, spine.004, neck, head — a first version broke at spine.004 "Cannot connect chain", fixed by making head/tail share endpoints exactly), legs at x +/-0.09, arms outward to the mesh arm span, anchored to head top 1.293 and feet -0.024.
3. Regenerate Rigify, parent with automatic weights, normalize weights (drop <0.01, scale to sum 1 per vert).

## GoldenThumbs finished measurements

- Rig: 706 bones — 160 DEF, 159 ORG, 167 MCH, 384 with constraints, 44 IK.
- Skinning: 1,220 / 1,220 verts weighted. Groups non-empty: 30 / 160.
  - Both sides now: 12 .L + 12 .R + 6 central (spine/head).
  - Top groups: DEF-forearm.L/R.001 282 each, DEF-hand.L/R 281 each, DEF-shin.L/R.001 166 each, DEF-foot.L/R 151 each, DEF-spine 132, DEF-spine.001 120, DEF-pelvis.L/R 113 each, DEF-thigh.L/R 96 each, DEF-upper_arm.L/R 71 each.
- Pose test: PASS. Controls posed: upper_arm_fk.L/R, thigh_fk.L/R, spine_fk, head.
  - Evaluated verts (Subsurf on): 5,198 moved >0.01, max displacement 0.1451.
  - Joint mean displacement: DEF-upper_arm.L/R 0.0108 (37 verts each, weight >0.1), DEF-thigh.L/R 0.0382 (63 each), DEF-spine 0.0391 (89).
- Phone GLB copy: golden-thumbs-rigify-finished.glb, 397,612 bytes (local only, not pushed).

## What 30/160 means — honestly

The remaining 130 DEF bones are finger-segment and face-detail bones. This 609-poly stylised base
has no separate finger or face vertices for them to weight to, so automatic weights cannot fill
them — that is a mesh limit, not a rig failure. Body rig (torso, arms, legs, hands, feet, head)
is finished and symmetric. Finger/face detail bones are present in the rig and will activate on
a detailed mesh; they are NOT claimed as weighted here.

## Heavy model — Lae'zel body, Rigify generated

- Source: laezel_real.glb, body mesh only (NOT the 645 MB blend — full-blend Rigify was not run, OOM risk at 7.7 GB RAM, stated plainly).
- Imported mesh: BG3 Female, 26,879 verts, 47,138 polys, dims 1.2424 x 0.2943 x 1.8215.
- Rigify generated: 706 bones, 160 DEF.
- Skinning: 578 vertex groups total (original BG3 groups retained + Rigify groups), 204 non-empty, 26,879 / 26,879 verts weighted.
- Saved locally: laezel-body-rigify.blend (not pushed — binary).
- Verdict: heavy-model Rigify generation WORKS on body-mesh-only. Full-blend Rigify is still NOT run.

## Wiggle 2 — installed, free, Blender 5.2

- Source: github.com/shteeve3d/blender-wiggle-2, free, Blender Extensions Platform for 4.2+.
- Installed: wiggle_2.py into Blender 5.2 scripts/addons, enabled — `wiggle_2 in addons` = True.
- Activation tested: on the generated rig, wiggle_tail set on DEF-spine, DEF-spine.001, DEF-thigh.L, DEF-thigh.R. Scene has a wiggle collection.
- NOT claimed: a full jiggle bake / rendered wiggle animation. That needs frame playback in Blender, which is a UI/animation step, not done headless here. Physique Lab's own Verlet/XPBD jiggle remains the served-lab jiggle; Wiggle 2 is the Blender-side jiggle option.

## Still not done

- Full-blend Lae'zel Rigify (OOM risk, not run).
- Finger/face weight painting on GoldenThumbs is impossible on this mesh (no separate verts) — needs a detailed mesh, not more painting on this base.
- Phone live test in Jay's hand, Jay profile confirmation, Pages live link — see docs/phone-viewport-smoke.md, docs/profile-preview.md, docs/pages-ready.md.
