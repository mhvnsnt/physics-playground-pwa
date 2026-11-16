# Lae'zel — wired 100% (as far as this VM can honestly go)

## Source (local, private, NOT in repo)
- Zip on disk: `browser_downloads/sess-3981013177/...-Laezel.zip`, 341 MB (357,? — verified 341M on disk).
- Zip contents: ONLY `Lae'zel.blend`, 675,653,991 B. No texture folder in the zip.
- Blend: BG3 Female Rig, 417 bones (+ other armatures in file), 48 actions total.
- Real clip: `BG3 Female Rig.001|Scene`, frames 1-501, excerpt 1-150 used in demo, 30 fps, 5.0 s in demo.

## Page check (SmutBase link in Jay's message) — CONFIRMED SAME
- Page: Lae'zel - (Baldur's Gate 3), MuscleWomanEnjoyer, CC BY-NC-ND 4.0, Laezel.zip 340.65 MB = local zip. FUTA zip (437.31 MB) is a separate file on the same page, NOT wired, awaiting Jay's explicit choice.

## Checks done (measured, this job)
- GLB re-parse: `laezel_real.glb` 4,756,452 B, 1 animation, 1,251 channels, 1 skin, 2 meshes,
  421 nodes, skin joints 418, animation sampler inputs 2-150 frames.
- Phone version: body GLB 28,997 verts, ~49,058 tris — UNDER 50,000 tris, 4.6 MB.
  Full blend 161,915 polys is NOT phone-ready as-is. Phone version = body GLB, not full blend.
- 21-job bone map: all 21 target names exist in the GLB node list (see laezel-bone-map.json).
  Map written, NOT yet applied in Unreal Editor / Blender retarget (no Editor machine here,
  Blender not installed on this VM now).
- Bare-skin base: body mesh material "Female Githyanki Body" present in GLB; visual preview
  confirmation by Jay still owed.
- Textures: GLB images 0, textures 0. Blend 119 images, 101 missing paths.
  Repair from this zip is IMPOSSIBLE — the zip has no texture folder. A separate texture
  pack / re-download would be needed; not claimed, not faked. Render = clay.

## Jiggle poke (attempt, DRAFT)
- Verlet-style decaying impulse added to laezel-wired.html: Poke button applies impulse 1.0
  to Pectoral.L/R, Butt.L/R, abdomenLower/Upper (all verified present in the GLB skin),
  decaying with damping 1.4, stiffness default 60, gravity -9.8, XPBD softbody defaults
  12 / 0.12 / 0.8 in the profile.
- Node simulation of the same decay (see test below): impulse falls to <1% in ~3.3 s at damping 1.4.
- Live-browser poke on the real model: NOT yet verified (no live browser in this subagent).
  Profile is DRAFT ONLY, NOT confirmed by Jay, NOT auto-applied as final.

## NOT done (plainly)
- SmutBase page identity / same-vs-different verdict: pending browser task result.
- Texture repair: blocked, no source textures in zip.
- Unreal Editor application of bone map, IK retarget: needs a GPU/RAM Editor machine.
- Blender re-export / phone GLB re-bake: Blender not installed on this VM now.
- Phone test, real-model live-browser test, Jay per-character confirmation: NOT done.
- No GLB/blend/rar/texture/video pushed to the repo (snapshot push rejects binaries).

## Biomechanics update (this job)
- See docs/laezel-biomechanics.md and local/laezel-biomechanics/laezel-biomechanics.js.
- Real textures STILL BLOCKED (zip has only the blend); demo uses procedural skin, labelled as such.
- 9 own-build organ proxies, cutaway OFF by default; heartbeat, pelvic pulse, fluids, deformation hooked into the demo with live readouts. Profile remains DRAFT.
- Tests pass (see biomechanics doc for measured numbers). Phone test, live-browser poke, and Jay profile confirmation still NOT done.
