# t44–t46 full-body retarget + Verlet jiggle + toy stim (2026-11-05)

America/Chicago.

## Moving skin joints (named source `data/video-study/v5/v5.bvh`)

| Character | Before | After | File |
|-----------|--------|-------|------|
| Kiriko STUDY_v5_bvh | 16 | **80** | `examples/kiriko/Kiriko_study_phone.glb` |
| Kiriko Dance_Loop (UAL layer) | — | **83** | same |
| Pond STUDY_v5_bvh | 6 | **54** | `examples/pond/Pond_study_phone.glb` |
| Pond Walk UAL | — | **57** | same |
| Adri STUDY_v5_bvh | 13 | **75** | `examples/adri/Adri_study_v5.glb` (82 MiB, not Pages) |

Method: `tools/roster/retarget_inject.py` secondary expand (twists, fingers, toes, spine follow) + amplify near-frozen primaries. Not a 16-bone chain anymore.

## Jiggle (not mesh.scale)

- Removed NPC/player/`labCtx.model` whole-mesh scale punch in menus-v6.
- Removed biomech chest/belly/pelvis `scale.setScalar` punch.
- Featured character attaches `JiggleEngine` (Verlet ropes on breast/pectoral/butt/…).
- Item USE impulses jiggle; energy from body loop keeps chains alive briefly.

## Hitachi / toys → biology

- `Hitachi` alias → MagicWand file; continuous `tickActiveItem` for 8 s drives S/heat/heart/breath/pelvicPulse/jiggle/tissue + drive-loop mind.
- Stop clears `activeItem`.

## Fluidity (GTA5 bar, no rip)

- Mixer can layer STUDY + Dance_Loop__retarget_ual (weight 0.35).
- Full-body mocap/study + UAL, not locked HS2 clips.

## Constraints honored

No PR merge, no production `--branch main`, no `Qhala_complete` overwrite, no BioMechania, no smutba.se until routed, no HS2/VaM/Koikatsu extraction.

## Preview (feat alias only, not `--branch main`)

- See latest wrangler deploy output in session; alias `feat-source-first-roster-and.physics-playground-pwa.pages.dev`.

## Preview (feat alias only — not `--branch main`)

- Deployment: https://2b02f09f.physics-playground-pwa.pages.dev
- Alias: https://feat-source-first-roster-and.physics-playground-pwa.pages.dev
- menus-v6 tests: **213 passed**

