# Diffeomorphic DAZ Importer — VERIFICATION (CEILING W0)

Verified 2026-11-16 by the W0 lane. Every number below was produced in
this lane's session; nothing is carried from a search snippet.

## What was verified (all PASS)

| # | Check | Result |
|---|---|---|
| 1 | Repo identity | `Diffeomorphic/import_daz`, https://github.com/Diffeomorphic/import_daz, default branch `master`, "Importer for native DAZ files (.duf, .dsf)" — live GitHub API, 2026-11-16 |
| 2 | Tag + commit | Tag `version_5_2_0`, commit `1abc6815bdc5c305d8128f5714b73622af6838ce`. Release `v_5_2_0` published 2026-08-10T06:29:57Z, no attached assets |
| 3 | Release bytes fetched | `import_daz-5.2.0.zip`, 1,697,629 B, SHA-256 `b6921c46e9a876fe88ab0ef75f47c8eac67cf4c4314059871d2a78bdcfccf9d2` |
| 4 | LICENSE file read from the pulled bytes | GPL-2.0-or-later ("either version 2 of the License, or (at your option) any later version"), (c) 2016-2025 Thomas Larsson. LICENSE SHA-256 `7105c69fb516bb2ac5b7c9bbace9a1b468eddb685711d952ac298bf966791cc0` |
| 5 | GitHub metadata licence | `NOASSERTION` ("Other") — logged alongside the LICENSE file, not instead of it |
| 6 | Manifest | `blender_manifest.toml`: version 5.2.0, `blender_version_min 4.2.0`, no max, licence `SPDX:GPL-2.0-or-later`, build 3018 |
| 7 | Blender version | **Blender 5.2.3 LTS** (hash `e13b728c6880`, built 2026-10-22), headless under `xvfb-run -a`, `env -u PYTHONPATH`. No downgrade needed — 5.2.3 is inside the manifest's supported range |
| 8 | Add-on install + enable, headless | `bpy.ops.preferences.addon_enable(module='import_daz')` → OK, `ADDON ENABLED: True`, zero errors. `bl_info` version `(5, 2, 0)`, blender `(5, 2, 0)` |
| 9 | Operators registered | **175 `daz.*` operators**, including `daz.easy_import_daz`, `daz.import_jcms`, `daz.import_facs`, `daz.import_facs_expressions`, `daz.import_visemes`, `daz.import_standard_morphs`, `daz.import_body_morphs`, `daz.import_custom_morphs`, `daz.import_expressions`, `daz.import_baked_correctives`, `daz.import_flexions` |
| 10 | Direct loader runs headless + fails gracefully | `DazLoader.loadDazFile` on a nonexistent `.duf` raises `DazError: ERROR (5.2.0.3018): File not found: <path>`; `api.get_error_message()` returns the same string; scene untouched (3 default objects); Blender stays alive |
| 11 | Morph/JCM/FACS code paths present in pulled source | `api.py:get_morphs` morph sets: `Units, Expressions, Visemes, Facs, Facsexpr, Body, Custom, Jcms, Flexions`. `morphing.py`: 26× "JCM", 48× "facs", 15× "driver". `driver.py`: 170× "driver". `load_morph.py`: 9× "shape_key". Bundled `data/facs/` (`genesis81.json`, `genesis9.json`, …) + Genesis 8 bone/parent/rest-pose tables under `data/` |
| 12 | Headless install gotcha documented | `bpy.ops.extensions.package_install_files` fails headless: `RuntimeError: Error: Repository not set`. Legacy add-ons-directory copy works (see VERSION-PIN.md) |
| 13 | Headless Easy Import gotcha documented | `daz.easy_import_daz` with a bare `filepath=` or with `directory+files` pointing at a missing file returns `FINISHED` and imports nothing — `getMultiFiles` silently drops missing files. The script in this folder pre-flights existence itself and exits non-zero instead |

## What was NOT verified — BLOCKED (exact blocker)

**Live G8F import counts: BLOCKED. No morph / JCM / FACS import counts
exist yet, and none are claimed here.**

| Item | Status |
|---|---|
| Morphs imported (G8F base) | BLOCKED — no figure to import |
| JCMs present | BLOCKED — no figure to import |
| FACS controllers present | BLOCKED — no figure to import |
| Shape keys created | BLOCKED — no figure to import |
| Import screenshot / own-eyes proof of an imported figure | BLOCKED — no figure to import |

### The blocker, exactly

There is **no Genesis 8 Female `.duf`/`.dsf` figure on this disk or in
this repo**, and no DAZ content library is installed anywhere on the
workstation. Searches performed in this lane:

- `find ~/workspace -iname '*.duf' -o -iname '*.dsf'` → **zero files**.
- `find ~/workspace/physics-playground-pwa -iname '*genesis*' -o -iname
  '*.duf' -o -iname '*.dsf'` → **zero files**.
- `~/workspace/_squishyfx-native-20261116/blender/models/` → only
  `megami-angel-graft-v25.glb` (+ `HASHES-BEFORE.md`) — a GLB, not a DAZ
  figure, and not a G8F base.
- `~/workspace/staging-rig-pull/daz-importer/` → an older vendored copy of
  the *importer* (build 3056), no DAZ figure files, no content library.
- PP repo records (`content/character-rig-status.json`): Adri's source is
  `Adrii_v5.2.blend` ("local only"), Kiriko's is `Kiriko Blacked.blend`
  ("local only") — neither file exists on this disk, and neither is a
  `.duf` the importer could load anyway.

### The gate (exact)

The free Genesis 8 Female base is obtainable only through DAZ itself:

1. Create a **free DAZ account** at daz3d.com (top-right → Sign In →
   Register).
2. Download **DAZ Studio** (free) and install it; install **DAZ Install
   Manager (DIM)** or **Daz Connect**.
3. Claim the free **Genesis 8 Starter Essentials** (base Genesis 8 Female
   + Male figures are included with the free DAZ Studio download — DAZ
   forums, verified this lane: "The base figures Genesis 1,2,3,8 and 8.1
   male and female you get for free when you 'buy' the free DAZ Studio
   program"; "included with the FREE download of Daz Studio").
4. The installed content library then holds the figure, e.g. under
   `My DAZ 3D Library/People/Genesis 8 Female/Genesis 8 Female.duf`
   (exact filename to be confirmed from the installed library — do not
   guess it; point `import_g8f_headless.py --duf` at the real file).

This is a **LOGIN-GATED** step (DAZ account + signed-in install) — it
cannot be done from this headless lane, and no unofficial mirror was used:
pulling a Genesis figure from a repost/warez mirror would be the wrong
source for the base every later step depends on. The official bridge
alternative is the free Daz to Blender Bridge
(https://www.daz3d.com/daz-to-blender-bridge — also LOGIN-GATED, DAZ
account + free checkout); Diffeomorphic remains the better path when
starting from files alone (R6 P1 vs P4).

### What unblocks it

A signed-in lane (parent / browser lane) installs DAZ Studio + Genesis 8
Starter Essentials, confirms the `.duf` path on disk, then runs
`import_g8f_headless.py --duf <path> --out-dir <dir>`. The script writes
`import_report.json` (morphs by set, shape keys, drivers, bones, verts),
saves `g8f_import.blend`, and renders `g8f_import_front.png`. That run —
not this file — closes the counts above. W12 (Kiriko) and W14 (Megami)
depend on the same unblock.

## Licence note (carried into the PR)

Diffeomorphic DAZ Importer is **GPL-2.0-or-later** (LICENSE file + manifest;
GitHub metadata says NOASSERTION). The add-on source is **not vendored**
in this PR — the PP repo has no LICENSE file at its root, and the pin +
zip hash in VERSION-PIN.md make the fetch reproducible. See
VERSION-PIN.md "Vendoring decision".
