# Kimiko v151 Anus Rebuild — Build Report (v3an)

**Date:** 2026-11-06 ~06:30 CST · **Blend:** `~/workspace/models-do-top15/out/v151-kiriko-v3an.blend` (161,677,477 B)
**Source (untouched):** `v151-kiriko-v2jsc.blend` (160,783,607 B) · **Work dir:** `~/workspace/kimiko-v151-fix/`

Jay's correction: the fix was supposed to be a VIDEO, not a still, and the anus was wrong —
"research anatomy and how the bones in the anus should act and expand and give her real organs,
industry standard, not hand tooled." The old 6 wrong frames were deleted; `v2_final_frames/` is empty.

## 1. Anatomy researched (sources in ANATOMY-RESEARCH.md)

- **Anal canal:** a tube ~4.0 cm long in women (surgical canal), ending at the anus, opening
  into the rectal ampulla behind it. The anus is the end of a tube, not a flat hole.
  Sources: PMC5951097, Medscape, PathologyOutlines, Pipador MRCOG.
- **Sphincters:** internal anal sphincter (IAS) — smooth muscle, involuntary, ~2–3 mm thick,
  ~2.5 cm long, 70–85% of resting pressure, spiral fibres (contracts = shortens + narrows,
  relaxes = lengthens); external anal sphincter (EAS) — skeletal muscle, voluntary, 3 parts,
  finishes ~1 cm below the IAS. Opening = RADIAL DILATION of the rings + relaxation.
  Anorectal ring = EAS + puborectalis, ~5 cm from the anus. Sources: Bhatia EUS 2019,
  Reginelli 3D-EUS, Schäfer, HIFU-RAL 2025.
- **Bones — there are NO bones in the anus.** The frame around it is the pelvic outlet:
  sacrum + coccyx behind, ischial tuberosities at the sides, pubic symphysis in front.
  Pelvic outlet lozenge AP 11 cm, bituberous 11 cm, bispinous 10.5 cm. Coccyx can move
  back ~2.5 cm under load (obstetric). The bones are the RIGID FRAME the soft tissue
  deforms around; they do not move with the sphincter. Perineal body sits in front of
  the anus. Sources: El-Mowafi pelvis, JaypeeDigital, Zygote.
- **How a real anus opens:** IAS reflex + EAS voluntary relaxation + puborectalis relax
  (anorectal angle opens) + canal descends ~3.5 cm. Achievable dilation reference: 23 mm
  (HIFU 23-mm transanal cartridge). Industry-standard method (digital-twin patent
  US 20250111941 + Zygote): separate anatomical structures as separate meshes, bones as
  inflexible boundaries, muscles deformable.
- **Adapted (labelled, not measured):** coccyx deflection 3 mm rearward at peak relax —
  adapted from the 2.5 cm obstetric mobility, scaled down.

## 2. What was built (from Kimiko's OWN original file only)

- **Retired the old mechanism:** the 7 spread shape keys (APR_ButtSpread01 L/R,
  APR_AnusSpread01 L/R, APR_AnusSpread05, AP_Shape_AnusWiden, Anus Gape) zeroed;
  the SPREAD action unlinked + renamed `RETIRED_v151_SPREAD` (kept in file, fake user).
  No drivers removed; dependent 'x'-driver keys checked, none still live.
- **Real opening cut:** 22 central AP_Anus-1 faces deleted (within 5 mm of the centroid);
  24 verge faces remain. Faces only — no verts removed, so all 415 shape keys stay valid.
  The mesh was CLOSED at the anus before (the old "gape" was a dent, not a tube).
- **Canal tube + rectal ampulla:** lofted tube along the measured canal axis
  (verge → pelvis head, 12.3° forward tilt); 4.0 cm canal + ampulla bulb above the
  anorectal junction. Basis (rest: collapsed slit 6×2.4 mm at verge) + `ANUS_OPEN`
  shape key (circular 23 mm lumen). Ampulla patent in both states.
  Material `ANUS_Canal_Mucosa` (dark pink-red, roughness 0.25, subsurface 0.35).
  Faces point inward (visible from inside the canal).
- **Sphincter rings:** IAS (smooth muscle, 2.5 mm wall, s 12–37 mm, upper canal),
  EAS (skeletal muscle, 5 mm wall, s 2–22 mm, lower end 10 mm below IAS lower end);
  each with REST/OPEN shape keys. Materials `ANUS_IAS_Muscle` / `ANUS_EAS_Muscle`.
- **Pelvic bone frame:** empties measured from her own mesh, bone-parented to pelvis —
  SacrumTip (0, −0.0879, 0.9717), CoccyxTip (0, −0.0799, 0.9417),
  Isch_L (0.0356, −0.0522, 0.9326), Isch_R (−0.0354, −0.0522, 0.9326),
  PubicSymph (0, −0.0995, 0.9789), PerinealBody (0, 0.005, 0.938).
- **Relax driver:** rig `["anus_relax"]` keyframed (34 keys) from the tracked hip sway
  (hip-bone world Y, 9-frame smoothed, normalised 0..1 over the 160-frame clip;
  peak frame 63). Ring/tube `ANUS_OPEN` keys driven by it (driver expression `var`).
- **Skin opening (the hard part):** the skin hole narrowed at peak sway (cheek squeeze)
  and every cloth/collision mechanism failed to open it (ring collision ×2, proxy
  collision, sim tissue shape key, rest_shape_key, free+re-bake, weights 1.0).
  Root cause: Blender's cloth rest shape is effectively static during a bake, so an
  animated tissue expansion gets eaten (~85% loss); a baked cloth cache overrides
  live shape-key input. Solution that worked: TWO post-cloth Lattices on the body
  (after the Surface Deforms, no re-bake needed), both driven by `anus_relax`,
  both pelvis-parented with the measured sag keyframes:
  - `ANUS_Lattice` — 90 mm cube, 8×8×8, AMP 24 mm (broad cleft spread);
  - `ANUS_LatticeSmall` — 45 mm cube, 8×8×8, AMP 20 mm (tight hole opening).
  Lattice control points live in [-(n-1)/2, +(n-1)/2], NOT [0,1] — fix15's
  misplaced lattice (270 mm cube, 3 points moved) and fix16's too-coarse grid
  (4×4×4, symmetry cancels at the centre) are documented in fix15/fix16/fix17 JSONs.
- **Panty** `hide_render=True` (unchanged). All 6 Surface Deforms bound True.
  All 6 cloth caches baked. Source v2jsc untouched.

## 3. Measured verification (fix18, evaluated depsgraph mesh)

| Measurement | f1 (rest) | f63 (peak open) | f160 (end) |
|---|---|---|---|
| Tube rim diameter | 7.4 mm | **23.0 mm** (exact HIFU target) | 6.0 mm |
| EAS outer diameter | 17.4 mm | 32.8 mm | 16.0 mm |
| IAS outer diameter | 12.7 mm | 27.0 mm | 11.4 mm |
| Proxy rim diameter | 9.4 mm | 25.0 mm | 8.0 mm |
| Skin opening (X) | 11.0 mm | **24.6 mm** (flush with 23 mm rim) | 5.3 mm |
| Skin opening (Y) | 11.6 mm | 32.4 mm | 15.6 mm |
| Rim-to-anus | 1.98 mm | 2.82 mm | 1.98 mm |
| anus_relax / tube / proxy driver | 0.083 | 1.0 | 0.0 |

- Spread keys 0.0 at all frames. Bone-frame offsets constant and correct;
  coccyx deflection ~3 mm. Drivers evaluate (not the stale-read artifact).
- Skin opening before the lattices: 4.1 mm at peak (tube rim 23 mm would have
  clipped through the skin). After: 24.6 mm — the hole is now slightly wider
  than the rim, so no clipping.

## 4. Spot frames (viewed)

- `v3an_spot_frames/spot_f001_back.png` — rest, tight back close-up. Cleft closed,
  thin slit. (Very dark: the close-up camera sits inside the cleft shadow; the
  medium shot is the correct reference for lighting.)
- `v3an_spot_frames/spot_f063_back.png` — peak open, tight back close-up. Cleft
  parted wide, lit white by the added back light. Same tight-camera shadow issue.
- `v3an_spot_frames/spot_f063_canal.png` — peak open, low angle looking INTO the
  canal. Buttocks lit and clean; the cleft is open and a pink/red ring (canal
  tube + sphincter rings) is visible inside it. The dark red mass below the anus
  is the perineum/vulva (Gen-1) seen from below — normal anatomy, not a bug.
  A few flat grey triangles at the frame's bottom edge are backface artefacts of
  the extreme close-up angle (not present in the medium shot).
- `v3an_medium_spots/frame_0001.png` — rest, hips-focus medium shot (the video
  framing). Bright, clean, cleft a thin dark line. Model alive (arms moving).
- `v3an_medium_spots/frame_0063.png` — peak open, same framing. Arms up (one hand
  by her face, one on her hip), hips swayed, cleft open with a darker/wider patch
  at the anus. The 24 mm opening reads as a dark opening in the cleft at this
  scale (~18 px); the canal interior is the dark/reddish patch.

## 5. Full video render — STATUS

- **Running locally** (started 2026-11-06 ~06:35): `run_chunks_back.sh` on the v3an
  blend, 160 frames, hips-focus back view, 540×960, 32 samples, Cycles + denoise,
  bright plain background, into `v2_final_frames/` (was empty). Chunk = 10 frames.
  Measured rate ~2–2.5 min/frame → ETA ~6–7 hours. Log: `v151-render.log`.
- **Colab GPU package** (`~/workspace/free-gpu-work/v151-colab/`, 16×10 MB parts)
  is NOT rebuilt for the v3an blend — the NSFW image re-run holds the Colab
  session right now. If that session frees before the local render finishes,
  the Colab package can be rebuilt + SHA-verified and the render moved there.
- **Encode + watch owed after the render:** `ffmpeg -framerate 30 -i
  v2_final_frames/frame_%04d.png -c:v libx264 -pix_fmt yuv420p -crf 18
  v151-kiriko-v2-back.mp4`, ffprobe (160f, 30 fps, 5.33 s), WATCH the whole mp4
  before reporting (WATCH-BEFORE-SEND rule).

## 6. Honest limits

- The skin opening is driven by post-cloth Lattices, not by the cloth sim itself —
  the cloth still eats an animated tissue expansion, so the lattices are the
  working mechanism. The lattices are a deformation field driven by the ring's
  relax signal (not the old authored sway morphs), but they are a post-process on
  the skin, not a physical simulation of the tissue.
- The canal close-up shows the tube/rings inside the cleft but the extreme
  close-up angle produces backface grey triangles at the frame edge; the video
  framing (medium shot) does not show them.
- The 23 mm peak dilation is the HIFU reference (a medical dilation), not a
  measurement of Kimiko's own anatomy — it is the target the rings were built to.
- The full mp4 is not yet encoded or watched (render running). Qhala stays parked.
  Live repo untouched.
