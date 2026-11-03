# Lae'zel — wired 100% (as far as this VM can honestly go)

## Source (local, private, NOT in repo)
- Zip on disk: `browser_downloads/sess-3981013177/...-Laezel.zip`, 341 MB (357,? — verified 341M on disk).
- Zip contents: ONLY `Lae'zel.blend`, 675,653,991 B. No texture folder in the zip.
- Blend: BG3 Female Rig, 417 bones (+ other armatures in file), 48 actions total.
- Real clip: `BG3 Female Rig.001|Scene`, frames 1-501, excerpt 1-150 used in demo, 30 fps, 5.0 s in demo.

## Page check (SmutBase link in Jay's message) — CONFIRMED SAME
- Page (read-only, no download, 2026-11-02 21:29-21:33 CST): "Lae'zel - (Baldur's Gate 3)",
  creator/uploader MuscleWomanEnjoyer, Adult/NSFW 18+, Models > Character > Female,
  posted Aug 16 2026, updated Aug 19 2026, views 7567, downloads 452 total.
- Licence shown: CC BY-NC-ND 4.0 (licence picked by uploader, not verified by moderators).
- Files shown, NOT downloaded: Laezel.zip 340.65 MB, 283 downloads, contents Lae'zel.blend;
  Laezel_FUTA.zip 437.31 MB, 169 downloads, contents Lae'zel FUTA.blend.
- VERDICT: Laezel.zip 340.65 MB MATCHES local Lae'zel.zip ~340.6 MB / Lae'zel.blend already held
  (creator MuscleWomanEnjoyer also matches the earlier inventory). SAME version — do NOT
  re-download, do NOT overwrite the local file.
- SEPARATE FILE FLAGGED, NOT WIRED: Laezel_FUTA.zip is a second file on the same page.
  It is NOT auto-wired here. Jay's rule is female or double-gendered only, so this needs
  Jay's explicit choice before any wiring — flagged to parent, not decided here.
- Description summary (page): a little more muscular than in-game, shapekeys to adjust size,
  githyanki underwear with two versions, one for a pants-and-boots camp outfit, initially
  female-only, later edit added the second version (uploader notes a possible colour-matching
  issue), made with Nyl's Baldur's Gate 3 pack, next considered Jaheira or Orin.
  Tags: Baldur's Gate, Blender, Blender 5.2, Fantasy, Female, Muscular.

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
