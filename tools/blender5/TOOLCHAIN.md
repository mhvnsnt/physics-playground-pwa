# Blender 5 toolchain — Top-50 pipeline add-ons (Physique Lab)

Exact acquisition + wiring for the Blender-side half of
`docs/TOP50-PULLINS.md`. Everything free is wired or staged; the three paid
add-ons are **purchase-gated — owner decision only, never bought by a lane
and never pirated**.

Blender itself: 5.2.3 lives in the `tools-archive-2026-10-31` release on
mhvnsnt/western-heart (pull-back per `tools/blender5/README.md`); run
headless under `xvfb-run -a env -u PYTHONPATH`.

## Wired now

### glTF Validator — Khronos (Top-50 #40) · Apache-2.0 · free
- Staged binary: `~/workspace/model-intake/top50-assets/tools/gltf_validator`
  (release `2.0.0-dev.3.10`, linux64; sha256 in the staging INVENTORY.md).
  Re-acquire: https://github.com/KhronosGroup/glTF-Validator/releases →
  `gltf_validator-2.0.0-dev.3.10-<platform>.tar.xz`.
- Wrapper: `tools/blender5/validate_gltf.py` (lookup: `$GLTF_VALIDATOR` →
  staged path → PATH; exits 2 with these steps if missing — never a silent
  pass). Parses `<file>.report.json`; exit 1 on any error.
- Gate: `bake_and_export.py --validate` (or env `VALIDATE_GLTF=1`) runs the
  wrapper post-export and fails the bake on errors; `--strict` also fails on
  warnings.
- Verified live: UAL Godot GLB → 0 errors / 1 warning; report saved in the
  Top-50 proof stage.

### KHR_physics_rigid_bodies exporter (Top-50 #41) · GPL-3.0 · free
- Staged clone: `~/workspace/model-intake/top50-assets/tools/gltf_physics_blender_exporter/`
  (eoineoineoin/gltf_physics_blender_exporter). Re-acquire:
  `git clone https://github.com/eoineoineoin/gltf_physics_blender_exporter`.
- Install into Blender 5: zip the `addons/KHR_physics_rigid_bodies/` folder,
  Blender → Edit → Preferences → Add-ons → Install from Disk, enable
  "glTF KHR_physics_rigid_bodies exporter". It hooks the stock glTF exporter:
  objects with rigid-body physics gain the extension on export.
- Authoring mapping (Blender rigid body → extension → PWA Rapier collider)
  is written into `funnel_setup.py` as `PHYSICS_EXPORT` (also stamped into
  the .blend as the `pwa_physics_export` scene prop): Rod = ACTIVE capsule
  (kinematic in the PWA), ApertureRing = PASSIVE cylinder, Floor = PASSIVE
  box. Funnel cloth is excluded — it is the PWA's live mass-spring sim.
- Round-trip check: export a test cube-with-rigid-body, run
  `validate_gltf.py` on it (the validator knows the extension), and confirm
  the PWA's model-prep reads the collider (phase-2 follow-up).
- **Measured 2026-11-02:** the exporter does NOT register on Blender 4.0.2 —
  it imports `exporter_extension_layout_draw` from `io_scene_gltf2`, an API
  added in Blender 4.2. The config-side wiring above is live; the exporter
  itself unlocks when the pipeline's Blender 5.x install is restored.

## Free — install on the Blender workstation (exact steps)

### MPFB2 (Top-50 #10) · tool GPL-3.0 · base assets CC0 · free
- Get: https://github.com/makehumancommunity/mpfb2/releases (or
  static.makehumancommunity.org) → `mpfb2-<ver>.zip`.
- Install: Preferences → Add-ons → Install from Disk → enable MPFB.
  "Download assets" inside the add-on pulls the CC0 base pack; community
  packs are per-asset licensed — audit each pack's license before shipping
  output in the PWA.
- Use: base humanoids + the target/morph library that feeds the Morph
  Studio (the PWA's `lab/core/humanoid.js` map is MPFB-48-compatible).
- **Measured 2026-11-02:** v2.0.18 cannot register on Blender 4.0.2 — it
  calls `bpy.utils.extension_path_user`, a Blender 4.2+ API. Unlocks with
  the Blender 5.x pipeline install; the MPFB 48-bone template data is
  already in the pipeline via the rigs that use it.

### CATS Blender Plugin (Top-50 #12) · GPL-3.0 · free — PIN THE FORK
- Use the maintained fork for Blender 4.x/5.x:
  https://github.com/teamneoneko/Cats-Blender-Plugin-Unofficial- (the
  original absolutequantum repo is stale for Blender 5).
- Install from Disk → enable. Use: one-click rig fixes, bone merging,
  VRM/MMD import cleanup for incoming character GLBs before the validator
  gate.
- **Measured 2026-11-02:** the classic development branch registers on
  Blender 4.0.2, but its Fix Model operator crashes on
  `Pose.bone_groups` — an API Blender 4.0 removed in favor of bone
  collections. Use the teamneoneko fork on Blender 5.x (its target), or
  Blender 3.6 LTS for the classic branch.

### Wiggle Bones 2 (Top-50 #8) · GPL-3.0 · free
- Get: https://github.com/shteeve3d/blender-wiggle-2 (original, GPL-3.0;
  a Blender 5.0 fork exists at mayalhc/blender-wiggle-2).
- Install from Disk → enable. Use: cheap secondary jiggle on hair/cloth
  bones at authoring time; bake to keyframes before export when the PWA
  needs the motion as data (runtime spring chains stay in the Jiggle lab).
- **Measured 2026-11-02:** the add-on segfaults Blender 4.0.2 during
  register in headless mode on this VM — interactive use only until the
  Blender 5.x pipeline install lands. Runtime jiggle is unaffected (the
  PWA's own spring chains, Jiggle lab).

### Molecular+ (Top-50 #6) · GPL-3.0 · free
- Get: https://github.com/u3dreal/molecular-plus/releases (Blender 4.x/5.x
  builds; upstream Molecular by pyroevil is the ancestor).
- Install from Disk → enable. Use: particle/density soft-matter sims for
  offline bakes (funnel reference bakes, soft-body studies) — results feed
  the PWA as baked GLB/shape data, the PWA's live sim stays XPBD.
- **Measured 2026-11-02:** WIRED + EXERCISED on this VM's Blender 4.0.2
  with the **cp310** build (v1.17.21_310_linux — Blender 4.0's Python is
  3.10; the newer cp311 wheel builds need Blender 4.1+). Installed into
  the Blender user add-ons; `bpy.ops.object.mol_simulate()` ran a
  60-particle volume emitter over 12 frames → FINISHED.

## Purchase-gated originals — superseded by in-house builds (owner order 2026-11-02)

The three paid add-ons were never bought and never pirated. On the owner's
order, each one's public workflow was studied and an equivalent was built
in-house from free components, wired into this pipeline, exercised on real
assets, and merged. The originals stay purchase-gated if the owner ever
wants them; nothing in the pipeline depends on them.

| Add-on | Top-50 # | Price (2026-11) | In-house equivalent (shipped) |
|---|---|---|---|
| Auto-Rig Pro | #9 | ~$50 (Blender Market) | `tools/blender5/autorig/` — characterize → fitted 52-joint rig → bone-heat skinning → world-space retarget → deform-only GLB export. PR #30, fixed by PR #32. Proof: UAL statue rigged + dancing (proofs in the Top-50 ledger). |
| FACEIT | #11 | $78–$289 (Blender Market) | `tools/blender5/face/arkit_shapes.py` — generates all 52 ARKit shape keys (surface-snapped anchors) on a character head; names match the Face lab dials. PR #29. Proof: Lestya expression close-ups. |
| FLIP Fluids | #7 | ~$79 (Blender Market) | `tools/blender5/fluids/` — Mantaflow (Blender's built-in FLIP solver) setup + presets (fill/pour/splash) for hero bakes + the PWA Funnel lab's XPBD fluid as the interactive tier. PR #28. Proof: baked pour render + MP4. |

If the owner approves a purchase anyway: buy on the workstation account,
install from Disk, and add the version + license receipt note here.

## Also documented (from the Top-50 list)

- **glTF-Transform + Meshoptimizer + KTX2/Basis + Draco** (pipeline CLI
  trio): the Scarlett/Madelyn fix lane's stack; GLBs over jsDelivr's 20 MB
  go through gltfpack/KTX2 before shipping. Draco stays OFF for PWA exports
  (no decoder vendored) — see `bake_and_export.py` header.
- **Assimp** (BSD): format-conversion fallback in the intake pipeline.
- **Cascadeur** (free tier, proprietary): pose-reference study only; its
  physics-aware keyframing ideas are mirrored in the Studio lane's COM
  balance marker — no files move from Cascadeur into the repo.
