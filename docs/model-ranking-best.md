# Model ranking — most textured, rigged, skinned, best moving, jiggle

Saved 2026-11-02 at Jay's order ("Save that in the repo and land it. Then show me number 1").
All numbers below are measured facts from local files, not page claims.
No model is claimed to jiggle best — jiggle is NOT proven on any real model yet (see below).

## 1. Moves best — real movement only

| Rank | Model | Evidence |
|---|---|---|
| 1 | Lae'zel | ONLY model with a real embedded full-body clip: `BG3 Female Rig.001|Scene`, frames 1–501, demo excerpt frames 1–150 at 30 fps, 417 bones (BG3 Female rig), 1,251 animation channels in the exported body GLB, 1 skin. Clip content type (walk/dance/etc.) is NOT named in the file, so it is not named here. |
| 2 | Yeah!-Chan (gal) | 12-frame action only — a tiny clip, not a full-body performance. |
| — | All others | 0 animations, or 0-frame actions only. Any movement from them must be retargeted (e.g. Mixamo, lawful, needs Jay's Adobe ID sign-in) or authored and labelled AUTHORED, never REAL. |

## 2. Most rigged / skinned

| Model | Rig | Size note |
|---|---|---|
| Scarlett (Western Heart) | Rigify 1,111 bones | ~145,000 tris |
| Astra | Rigify 1,099 bones (1,413 total with extras) | Body 16,188 verts / 32,314 tris; full file 54,379 verts / 86,900 tris |
| Rahkasa | Rig 975 + rig_deform 133 | — |
| Adri | 727 bones | 204,249 polys — heavy for phone |
| Kiriko Blacked | Rigify 624 + 246 | 184,364 polys — heavy for phone |
| Jessy 2.0 | Rigify 525 + metarig 104 | 18,658 polys; 7 actions, all 0 frames |
| Build-A-Bod Female | 174 bones | 21,556 polys — phone-friendlier |

### NOT rigged / skinned in file

- Wolf GLBs (both versions: women's and werewolf): 0 skins, 0 animations, static Sketchfab exports. The Prisma-working rig is NOT in either GLB; a rigged Blender version must be hunted (in Jay's repos / drive-storage) or built.
- GoldenThumbs Feminine Humanoid Base Mesh: 0 bones. Unfitted metarig test gave only 16/160 non-empty weight groups — still UNRIGGED for practical purposes.
- Blender Studio Human Base Meshes: 0 armatures, 107 meshes.

## 3. Most textured (textures actually present, not broken)

| Model | Textures |
|---|---|
| Kiriko Blacked | 74 images, 0 missing — most complete texture set measured |
| Lae'zel | 119 images, 101 missing from the zip → clay in preview |
| Astra | Textures missing → clay in preview |
| Scarlett / Madelyn (Western Heart) | Skin textures broken in repo GLBs, NO profiles |
| Chatur (Western Heart) | Only clean Western Heart GLB, 2,361,776 B (2.36 MB) — smaller / simpler |

## 4. Jiggle — NOT PROVEN on any real model yet

Do NOT claim any model "jiggles best" yet. The lab has:

- Verlet rope jiggle, categories: breast, butt, thigh, belly, hair, tail, skirt
- XPBD softbody (proxy cage + volume target)
- Defaults only: jiggle stiffness 60, damping 1.4, gravity −9.8; softbody XPBD stiffness 12, damping 0.12, pressure 0.8
- NO per-character profile auto-applied
- `poke()` hookup to a real model NOT done
- Touch dots are placeholders
- Phone / real-model tests NOT done

Jiggle must be measured in a lab preview on a real model, with Jay confirming per character, before any "jiggles best" claim is made.

## 5. Test-first order (Jay's order, 2026-11-02)

1. **Lae'zel — for movement.** Real clip, but clay until textures are repaired (101/119 missing).
2. **Kiriko — for look / texture + rig.** Complete textures, strong Rigify rig, but needs a retargeted clip to move.
3. **Astra / Scarlett — for rig size.** Biggest Rigify rigs, but clay / broken textures, and very heavy for a phone.

## Sources (local, measured)

- Lae'zel: `Lae'zel.blend` 645 MB (from Lae'zel.zip 341 MB), BG3 Female rig 417 bones, body mesh 25,367 polys, full file 161,915 polys, exported body GLB 4.6 MB (`laezel_real.glb`, verified in this job: 1 animation, 1,251 channels, 1 skin, 2 meshes, 421 nodes).
- Other counts: Blender 5.2 measurements recorded in the real-model demo v2 inventory (workspace, private, not in repo).
- This doc lands text only. No model GLB / blend / rar / texture / video file is landed with it (snapshot push rejects binaries; model files stay private/local only).

## NOT done (carried, not hidden)

- Lae'zel textures: 101/119 missing — texture repair / re-download owed.
- Jiggle poke() hookup, per-character profiles, phone test, real-model test: NOT done.
- 5.8.4 Unreal download: separate browser task, UNVERIFIED — do not claim it complete here.


## Lae'zel page confirmed 2026-11-02
- SmutBase page: Lae'zel - (Baldur's Gate 3), MuscleWomanEnjoyer, CC BY-NC-ND 4.0 shown, posted Aug 16 2026, updated Aug 19 2026.
- Laezel.zip 340.65 MB matches the local Lae'zel already held — SAME version, not re-downloaded, not overwritten.
- Laezel_FUTA.zip 437.31 MB on the same page is a separate file, NOT wired, flagged for Jay's explicit choice (female or double-gendered only rule).
