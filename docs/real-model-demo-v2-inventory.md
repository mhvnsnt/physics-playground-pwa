# Real-model demo v2 — inventory, rig + real-clip status (measured in Blender 5.2.0 LTS, 2026-11-02)

All files below are workspace-local, private, NOT in any public repo. "Secured" = local only.
No model below is presented as moving with a clip it does not have. Authored keyframes are
labelled AUTHORED, never REAL.

## Verified on disk

| Model | File on disk | Size | Armature / bones | Embedded actions | Real full-body clip? | Body polys | Textures | Bare-skin base |
|---|---|---|---|---|---|---|---|---|
| Astra (Valorant, foxxo7D) | browser_downloads/sess-3768164200/…foxxo7d_astra_gndIjvl.blend | 14 MB | Armature_Astra 1,099 (+ metarig 299, carbine 15) | 3 total; only PoseLib 1–5 (5 poses, 320 bones) | NO — PoseLib is poses, not a continuous clip | 51,627 (all meshes >100 polys) | 45 images, 44 missing paths (texture pack not downloaded) | Yes, per v1 (body mesh 16,188 verts / 32,314 tris in v1 measure; full-file measure here differs because it counts all meshes) |
| Jessy 2.0 (SussyNSFW) | browser_downloads/sess-3768164200/…Jessy_v2.blend | 27 MB | metarig.001 104 + rig.001 525 (Rigify) | 7 total, all 0 frames | NO | 18,658 | 10 images, 8 missing | To be checked in preview — file opens, rig present; bare base not yet proven in this job |
| Lae'zel (BG3, MuscleWomanEnjoyer) | browser_downloads/sess-3981013177/…Laezel.zip (341 MB) → _laezel/Lae'zel.blend 645 MB | 341 MB zip / 645 MB blend | BG3 Female 417 (+ Armature.066 46, Armature.091 117) | 48 total; BG3 Female Rig.001\|Scene 1–501, 329 bones, pelvis scale 0.739–1.1 over 63 keys — MOTION CONFIRMED by keyframe range. Scene.001–.004 are same-length variants. Content type (walk/dance/etc.) is NOT named in the file — do not name it. | YES — embedded skeletal action, excerpt frames 1–150 used in demo (full 501-frame bake was too slow on this VM) | Body mesh BG3 Female 25,367 polys (+ eyes 1,024); full file 161,915 | 119 images, 101 missing paths (texture folder not in zip) — demo is CLAY, not textured | Body mesh present; bare base to be confirmed in preview |
| Adri v5.2 (MilkGuy_3D) | browser_downloads/…Adrii_v5.2.rar → _adri/Adrii_v5.2.blend | 325 MB rar / 340 MB blend | rig 727 (+ Hair 1 Rig 89, Hair 2 Rig 57) | 0 | NO | 204,249 — HEAVY for phone | 106 images, 104 missing | Not yet proven in this job |
| Kiriko Blacked (SultryRenders) | browser_downloads/…SultryRendersKiriko_Blacked.rar → _kiriko/Kiriko blacked/Kiriko Blacked.blend + textures/ | 199 MB rar | Kiriko_RIGIFY 624 + Kiriko 246 | 0 | NO | 184,364 — HEAVY for phone | 74 images, 0 missing (textures extracted alongside) | Not yet proven in this job |
| Build-A-Bod Female 1.3 (Neroticus) | browser_downloads/…BuildABod_Female_1_3.7z → _buildabod/BuildABod_Female_1_3.blend | 4.2 MB 7z / 104 MB blend | armature 174 | 0 | NO | 21,556 — phone-friendly | 0 images | Base body mesh present; bare base to be confirmed in preview |
| GoldenThumbs Feminine Humanoid | local-models/primaries/golden-thumbs-feminine-humanoid-base-mesh.blend | 596 KB | NONE — 0 bones | EmptyAction 1–31 only (not a clip) | NO | 623 verts / 609 polys (CharacterMesh) | 1 image (Render Result) | Base mesh only |
| Blender Studio Human Base Meshes | local-models/primaries/human-base-meshes-bundle-v1.4.1.zip → _studio/…/human_base_meshes_bundle.blend | 49 MB zip / 48 MB blend | NONE — 0 armatures, 107 meshes | 0 | NO | 125,696 total across 107 meshes (asset library, male + female) | 1 image | Base meshes only |
| MPFB system assets | local-models/primaries/mpfb-system-assets-cc0.zip | 268 MB | N/A — 517 skin/eye asset files, NO add-on code | N/A | NO | N/A | Skins/eyes only | N/A — MPFB add-on itself is NOT local |

## NOT on disk (listing only, not verified files)
- All SmutBase batches queued 2026-11-02 17:48–18:25 (5 + 14 + 19 + 8 + 15 + 10 + 8 + 10 + 13 + 4 new links, minus duplicates): names/details/downloads NOT yet returned by browser jobs. Do NOT count them as secured.
- Nico Robin, Dara-San, Vo (replacement 4): Nico unavailable (server limit), Dara-San did not start (renderer failure), Vo unconfirmed — per 18:24 terminal report.
- Bulma + proportions 10: 0/10 downloaded (CDN timeouts, 17:12–18:17 CST).
- Astra texture pack (163.85 MB, SmutBase): not downloaded — Astra and Lae'zel renders are clay.
- Sketchfab models (Wolf, Nicki, Megan, bases): sign-in blocked, 0 downloaded.
- TeraBox shares: sign-in blocked, 0 downloaded.

## Rigging gap — unrigged bases
- GoldenThumbs: 0 bones. FRESH TEST IN THIS JOB (rig_golden.py, Blender 5.2, Rigify enabled headless): mesh 0.915 × 0.366 × 1.317 m; metarig 159 bones scaled by height (1.317/1.98 = 0.665) → generated rig 706 bones, GLB 354 KB (goldentumbs_rig_test.glb) — BUT only 16/160 vertex groups have any non-zero weight. Scaling by height alone does NOT fit joints to the mesh, so this test rig is NOT usable and GoldenThumbs is still UNRIGGED for practical purposes. Correct route: move metarig joints to the mesh's actual hips/knees/ankles/shoulders/elbows/wrists/neck/head positions BEFORE generating, then re-measure weights — that fitted step is still owed, it needs joint positions read from the mesh, not just a scale factor.
- Blender Studio bases: same Rigify route, per female mesh, after picking ONE female mesh (bundle has 107 meshes).
- MPFB: add-on not local — cannot generate a character until the add-on (not just system assets) is obtained.
- Mixamo rigging: lawful route, needs Adobe ID sign-in — Jay's step, NOT bypassed, NOT done.

## Real-clip sources to try next (lawful, in order)
1. Mixamo free clips (Adobe ID sign-in, Jay's step) — retarget via the 21-job canonical bone map to each rig; Mixamo supplies primary motion only, jiggle is a physics overlay, never baked in.
2. SmutBase pages that actually list embedded actions — check the queued batches' pages for action lists; Kasumi's 4.4 update notes an Actions folder (facial only, per earlier report) — full-body clips still unverified.
3. Western Heart move-table (content/movesets/*.json in physics-playground-pwa) — TIMING DATA ONLY (startup/active/recovery), NOT skeletal clips. Any keyframes timed to it are AUTHORED, as in Astra v1.
4. Own-build reactions R01–R15 (local/animation/reaction-clips.json) — physics-spec clips, to be built and measured, never labelled as sourced clips.

## Demo v2 — what is in the page
- index.html loads: (1) Lae'zel body+eyes GLB with the REAL embedded Scene action, excerpt frames 1–150, labelled REAL (embedded, excerpt, clay, no textures); (2) Astra animated GLB with the AUTHORED Tobi-timed keyframes, labelled AUTHORED — never REAL. Other verified rigged models (Jessy, Adri, Kiriko, Build-A-Bod) have NO clip, so they are shown in the inventory only, NOT faked as moving. If the Lae'zel GLB bake fails, the page falls back to Astra-authored only, with that fallback stated on the page itself.
- Phone size: Lae'zel body 25,367 polys is the only phone-candidate body here; Astra full 51,627 / Adri 204,249 / Kiriko 184,364 / Lae'zel full 161,915 are NOT phone-ready as-is.
- Video: see README in this folder for whether a Cycles CPU render was produced in this job. If no video file is listed, no video was rendered — do not claim one.
