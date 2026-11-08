# Vendor licences — Pond labia/anus realism

Pulled 2026-11-08 by the labia-realism research agent. Every file under
`vendor/` is the upstream project's own source/code, kept verbatim except
where noted. Our own code stays thin glue around these files; nothing here
was rewritten. Commercial game files are NOT in this folder (patterns only,
per the copy limit).

## wiggle-2/ — Wiggle 2 (original)

- Source: https://github.com/shteeve3d/blender-wiggle-2
- Version: 2.2.4 (`bl_info`, single file `wiggle_2.py`)
- Commit pulled: `02c4f0f1175cff5a6798229e0a5383dfe00f1221` (2024-04-18)
- Licence: **GPL-3.0** (repo `LICENSE`; GitHub licence field: GNU General
  Public License v3.0). Cost: free.
- Size on disk: 2.6 MB. Files: `wiggle_2.py`, `LICENSE`, `README.md`,
  `images/`.
- What it is: spring-bone jiggle for Blender armatures — pinning via damped
  track, mesh/collection collision (friction / bounce / stickiness), bake to
  keyframes with preroll, loop physics.
- Verified here: installs + enables clean on Blender 5.2.0 LTS headless
  (`RESULT: wiggle_2 ENABLED-OK`, 2026-11-08). Bake-on-Pond not yet run.
- Note: upstream development stalled (last commit 2024); the RTX fork below
  is the maintained line for Blender 5.x.

## wiggle-2-rtx/ — Wiggle 2: RTX Edition (maintained fork, Blender 5.x)

- Source: https://github.com/mayalhc/blender-wiggle-2
- Version: 2.4.0 (`Wiggle2/blender_manifest.toml`, id `wiggle_2`)
- Commit pulled: `f7edebfa4c6803a5ae9aad3276d603d9944e7c7f` (2026-11-05)
- Licence: **GPL-3.0-or-later** (`Wiggle2/LICENSE` + manifest
  `license = ["SPDX:GPL-3.0-or-later"]`). Cost: free. (Fork of the GPL-3.0
  original by shteeve3d; maintainer Chamiseul.)
- Blender: 4.2.0 minimum, targets 5.0/5.1+.
- Size on disk: 580 KB. Files: `Wiggle2/` extension package
  (`__init__.py`, `wiggle_2.py`, `physics_logic.py`, `ui_panel.py`,
  `wiggle_cache.py`, `wiggle_layers.py`, `wiggle_lattice_visual.py`,
  `blender_manifest.toml`, `LICENSE`, `index.md`) + `gpu_engine.py`,
  `wiggle_gpu.py` (GPU engine file, bl_info 2.1.7 Dev Suite).
- What it adds over the original: new Extension-system packaging, Sim Mix
  (blend keyframed animation + live physics), adaptive-damping safety guard
  against bone "explosions", multi-bone editing, production tuning for
  high-density rigs.
- Verified here: installs + enables clean on Blender 5.2.0 LTS headless
  (`RESULT: wiggle_2-rtx ENABLED-OK`, 2026-11-08). Bake-on-Pond not yet run.

## springbones/ — Spring Bones (Artell)

- Source: https://github.com/artellblender/springbones
- Version: 1.10.10 (`bl_info`, single file `spring_bones.py`)
- Commit pulled: `77ee0fb0de80c6b580d18a664b700e36c0a4a23d` (2026-03-30)
- Licence: **NONE FOUND — licence-unverified.** No `LICENSE` file in the
  repo, no licence header in `spring_bones.py`, no licence field on the
  GitHub repo page. Do NOT redistribute or build on this file until the
  author confirms a licence. Kept here as reference only.
- Cost: free to download. Size on disk: 1.1 MB.
- Author's own warning (README): "very early state, alpha-proof of
  concept... not production ready, it's mainly a toy... User support is not
  granted."
- Verified here: installs + enables clean on Blender 5.2.0 LTS headless
  (`RESULT: spring_bones ENABLED-OK`, 2026-11-08). Enable is not a
  recommendation — see the report.

## kawaiiphysics/ — KawaiiPhysics (Unreal Engine lane)

- Source: https://github.com/pafuhana1213/KawaiiPhysics
- Commit pulled: `3c8b5fdecfef6a4655cd7d5f317c494574589d90` (2026-11-08)
- Licence: **MIT** (`LICENSE`, Copyright (c) 2019-2026 pafuhana1213).
  Cost: free on GitHub (an identical paid copy is sold on Fab to support
  the author; nothing was bought).
- Size on disk: 42 MB after trimming (see below).
- What it is: pseudo-physics spring-bone plugin for Unreal Engine 5.3–5.8
  — Verlet-style sway bones, bone length preserved, sphere/capsule/plane
  collisions, SyncBone, one AnimBP node. Used in production by Stellar
  Blade, Tekken 8, Persona 3 Reload, Clair Obscur: Expedition 33.
- Trimmed on pull: `Content/` (63 MB sample-project assets) and `Logo/`
  (7.9 MB) and `KawaiiPhysicsSample.uproject` were removed — demo content,
  not the plugin. Kept verbatim: `Plugins/` (the plugin itself),
  `Source/`, `Tools/`, `Config/`, `README.md`, `README_en.md`,
  `README_ja.md`, `LICENSE`.
- Role here: the Unreal-lane pick and the algorithm reference for the
  spring model. Our build is Blender, so this is not the Pond build tool;
  it is pulled so the UE lane has the real code when it needs it.

## NOT pulled (patterns only, or excluded)

- DAZ Genesis / dForce / anatomy morph packs (AP_/SL_/ZExpansion):
  commercial, paid. Morph NAMES measured from our own roster files are
  listed in the report; no DAZ files were copied.
- Virt-A-Mate + Naturalis / TittyMagic / BootyMagic (everlaster):
  Naturalis source is not public (no GitHub repo; distributed via VaM
  Hub). Public docs only: https://everlastervr.github.io/docs/naturalis/v1_3/
- Koikatsu Better Penetration (Animal42069): paid Patreon plugin, no free
  source. Pattern only.
- FLAME / SMPL / SMPL-X (Max Planck Institute): licence explicitly bans
  pornographic use, even non-commercial. EXCLUDED, not pulled.
- VRChat PhysBones / Dynamic Bone: PhysBones lives in the VRChat SDK
  (not vendored); Dynamic Bone is a paid Unity asset (superseded).
- Blender built-in Soft Body / Cloth / Geometry Nodes sim: part of Blender
  itself (GPL), no file to pull — Blender 5.2.0 LTS is already on disk at
  `~/workspace/blender/blender-5.2.0-linux-x64/`.

## GPL note

Wiggle 2 (both lines) is GPL-3.0. Using the add-on inside Blender to rig
Pond is normal use; if we ever distribute a modified copy of the add-on
itself, the GPL requires the modified source to stay under GPL with the
licence kept. Our own glue scripts that merely call the add-on are separate
files and are not the add-on.
