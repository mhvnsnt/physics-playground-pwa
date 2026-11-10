# Megami: new default look (WH Angel default body v4) + "Megami (Parvati attire and face)" variant, 2026-11-10

Owner (t71, about 08:00 CST): "we have been upgrading and enhancing megami's model in the new nude work. Save that as megami (Parvati attire and face). This game she will have a new default look that's being worked on; u need to get that and show me."

## Registry (content/models.json + content/models-data.js)

| entry name | file | what it is |
|---|---|---|
| **Megami** (default) | `examples/megami/Megami_default_angel_v4.glb` (8,513,316 B, sha256 `d569588f53d0e98ecf021e1748b5b2ee929c586e9cb31a9f633a354274c5a0ac`) | Western Heart's registered Angel default body v4, shipped bare |
| **Megami (Parvati attire and face)** | `examples/megami/Megami.glb` (unchanged bytes, sha256 `bd406970…2d34fd9`) | the 2026-11-10 morning build: WH attire1 (PR #1694); see docs/megami-wh-update-2026-11-10.md |

The variant tag "(...)" is stripped by `lab/lab-biology.js` slugging, so both names still bind the `megami` biology profile. The world-sim tables keyed by `'Megami'` (lab/lab-menus-v6-world.js) now get the default look.

## Why v4 and not v5 (evidence, not a guess)

- `customization/profiles/megami-angel.json` on WH main (3a99d390, read 2026-11-10 ~08:05 CST) names **megami-angel-pilot2-v4.glb** with `"default_for_variant": true`. It records the owner's ruling of 2026-11-09 ~13:00 CST, "Save this body as angel default" (WH PR #1706).
- WH PR #1712 (v5, merged 2026-11-10 01:11 CST) says in its own handoff (`docs/handoffs/MEGAMI-BODY-V5-2026-11-09.md`): "V4 stays the registered Angel default; v5 is the dial candidate presented for his ruling, not a silent replacement." The PR has no comments or reviews. No later canon line (roster/parvati/CANON.md, docs/canon-archive/CANON-MASTER.md) records a v5 ruling.
- So the latest **intended default** is v4. v5 (sha256 `07d4bacc…b000`) is a candidate. Switching to it is a one-line change once the owner rules: re-run the steps below with the v5 asset.

## Face hold (kept)

- WH canon (CANON.md line "ANGEL COMPOSITE FACE REJECTED", owner 2026-11-09 ~20:38 CST): "the WH chat's face line stays ON HOLD and presents nothing as the Angel face". PR #1696 records "hero face rejected (v2 AngelFace superseded)". GNM face PRs #1701/#1702 are open proof packets marked "do not merge". The lash v7 release is "preservation only, face hold still applies".
- The v4 file carries the v2 face as a morph target **AngelFace**. The served file keeps the target, but its **default weight is 0**, so she shows Megami's own Parvati face. The registered body is the **AngelBody** target, which stays at weight 1. Selecting the new default look did NOT lift the face hold; no explicit approval lifting it was found.

## Build (all steps scripted; the source is never modified)

1. Source: `gh release download megami-pilot2-20261108 -p megami-angel-pilot2-v4.glb` gives 59,095,940 B, sha256 `c82aa47a9fae80bd2701d633893c9b260c302a7d64dadb4d42428631d85bf216` (matches the WH profile).
2. Rig check: the same 470-joint Parvati MHX/Daz skeleton as attire1 (469 shared + `neutral_bone`). The parent chains of the weighted `*.twk` deform bones are identical, so `tools/retarget_configs/megami_wh_attire1.json` applies unchanged.
3. Retarget: Blender 5.2.0 LTS, `tools/retarget_ual_generic.py` with the Quaternius UAL `Idle_Loop`/`Walk_Loop` clips (CC0, `content/animations/ual_standard.glb`), giving MegamiIdle (61 keys) and MegamiWalk (33 keys).
4. **Graft, not round-trip** (`tools/glb_graft_animations.mjs`, new): the baked channels are copied by node name onto the ORIGINAL source GLB.
   - The tool refuses to run unless the rest TRS in the Blender export matches the source. The worst difference was 1.05e-5.
   - 2,766 constant channels were dropped and 54 moving channels kept.
   - Mesh, skin, morph and material data therefore come from the source bytes, not a Blender re-export.
   - `--morph-default AngelFace=0` sets the face hold.
   - `--drop-node` drops the pieces WH's own v4 proof stage hides (`docs/proof/2026-11-09/megami-rebuild-v4/stage.html` HIDE list): Top, Bottom, Gaunlet, Shoes, Goggles, Full, and the owner-rejected straight hair set (AngelHairStraight, AngelHairScalpCap, AngelHeadband).
5. Reduce: gltf-transform 4.5.1 dedup → prune → webp → meshopt. Meshopt writes one skin per mesh with the dequantisation frame in K = JW×IBM. Nothing forces K = I, which is the failure that collapsed the PR #104 build.
6. Provenance check against the source: triangle counts of every kept mesh are identical (body 40,674 / hair 40,570 / brows 24,552 / lashes 704). The 476 morph names are identical. 470 joints are kept.

## Not implemented / owed (each needs an owner ruling or a later lane)

- **Hair:** her own source hair `Hair.001` (bun) is a placeholder. WH canon says Flora is "still default until the owner rules otherwise" and "whether afro becomes default" is owed. The afro (81 MB) and Flora (13 MB) are separate spring-rigged parts that are not on her skeleton; attaching them needs a fitted head-bone part loader in the viewer.
- **Eyes:** WH's stage applies an Angel-brown iris texture at runtime. It is not in the file and is not applied here.
- **Face:** the AngelFace / GNM face stays on hold (above). The lash v7 build is preservation-only in WH.
- **Body v5:** a candidate awaiting the owner's ruling.
- **Motion:** a generic UAL walk/idle stand-in, not a feminine gait or hip sway. No gait was fabricated.

## Tests

`node --test tests/megami-model.test.mjs` runs 16 tests, all passing, 8 per entry:

- Pages cap.
- Morph contract (476 for the default, 474 for the variant).
- K constant per skin.
- Bind-pose body spans the skeleton **at the file's default morph weights**. The test now decodes sparse morph accessors: AngelBody carries the Angel height, and without it the base mesh tops out at 1.37 m under a 1.48 m head joint.
- Default morph weights (AngelFace 0, AngelBody 1).
- Shipped look: outfit pieces absent and body/hair/brows/lashes present in the default; the variant is untouched.
- Clips move arms, legs and knees.
- Feet stay grounded in THREE.AnimationMixer.

## Runtime proof

Captured with `tools/runtime-census/viewer-ui-proof.mjs` (headless Chromium, the real app path: index.html → "Go to the app (no menu)" → Models tab → row). The script now takes `SLUG` for file names, and a bare `NAME=Megami` never matches the variant row. The frames are listed in the "Branch preview" section below.
