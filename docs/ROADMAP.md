# Roadmap

## Done
Jiggle (size-adaptive), XPBD soft body, Rapier ragdoll, Rig roles and foot IK, Face (ARKit-52 + audio visemes), Moveset viewer, Fight & AI with a 200-sim harness, capture, Model Inspector with segmented parts, auto-restore pipeline with deformation detection, local-only device loader (IndexedDB), 3D-first nav with an Archive, CI e2e, and a Cloudflare deploy workflow.

## Next (in order)
1. **Secure hosting**: enable Cloudflare Access (owner-only) and add the deploy secrets. Then private Western-heart assets may be added, with sources logged in `docs/ASSET_SOURCES.md`.
2. **Western-heart integration**: bring in the original characters (pantera, demonio, …), the creation suite (`packages/creation-suite`, create-fighter customization), the moveset library, and practice mode. Skip anything teardown-derived until step 1 is done.
3. **Editor-grade UI** (patterns from the three.js editor, Babylon inspector and Blender): outliner (scene tree), properties panel, mode switcher (Object / Pose / Physics / Animate), closable side sheets on mobile, and a HUD.
4. **Projects**: save/load scenes to IndexedDB plus JSON/zip export and import, and an asset library browser.
5. **Physics additions**: cloth (XPBD distance + bending on clothing meshes), hair strands (XPBD chains), and active-ragdoll motors.
6. **Pull from other repos**: Physics-sandbox-playground-, blend-physics-playground, ragdoll-wrestler, Core-blueprint-game, wrestling-game. Licensed and original content only.
7. **Offline asset tools**: glTF-Transform (MIT) + meshoptimizer CLI (`tools/optimize.mjs`) for weld, prune, quantize and texture resize before committing models.
8. Bake skin colors for Scarlett/Madelyn (Blender) and replace the GLBs. The owner does this.
