# Diffeomorphic DAZ Importer — VERSION PIN (CEILING W0)

Pinned 2026-11-16 by the CEILING Phase 3 W0 lane (Diffeomorphic pull + verify).
Source of truth for every later W-step that touches DAZ Genesis figures
(W1 Adri export rescue, W2 ARKit mapping, W12 Kiriko, W14 Megami v25).

## Pinned identity

| Field | Value |
|---|---|
| Tool | Diffeomorphic DAZ Importer (`import_daz`) — Blender add-on importing native DAZ files (`.duf`, `.dsf`) |
| Author | Thomas Larsson (Diffeomorphic) |
| Repo URL | https://github.com/Diffeomorphic/import_daz |
| Tag | `version_5_2_0` |
| Commit | `1abc6815bdc5c305d8128f5714b73622af6838ce` |
| GitHub Release | `v_5_2_0`, published 2026-08-10T06:29:57Z (no attached assets — distribution is the repo zip) |
| Download (zip) | https://codeload.github.com/Diffeomorphic/import_daz/zip/refs/tags/version_5_2_0 |
| Zip SHA-256 | `b6921c46e9a876fe88ab0ef75f47c8eac67cf4c4314059871d2a78bdcfccf9d2` (1,697,629 B) |
| Add-on version | 5.2.0, build 3018 (`buildnumber.py`: `BUILD=3018`; loader error strings report `5.2.0.3018`) |
| Blender verified under | **Blender 5.2.3 LTS** (hash `e13b728c6880`, built 2026-10-22 01:35:05), headless under `xvfb-run -a`, `env -u PYTHONPATH` |
| Manifest (`blender_manifest.toml`) | id `import_daz`, version `5.2.0`, `blender_version_min = "4.2.0"`, **no max version stated**, licence `SPDX:GPL-2.0-or-later` |
| Licence (LICENSE file, read at pull time) | **GPL-2.0-or-later** — "either version 2 of the License, or (at your option) any later version", (c) 2016-2025 Thomas Larsson. LICENSE SHA-256: `7105c69fb516bb2ac5b7c9bbace9a1b468eddb685711d952ac298bf966791cc0` |
| Licence (GitHub repo metadata) | **NOASSERTION** (`license: {spdx_id: NOASSERTION}`) — logged alongside, per the W0 brief. Trust the manifest + LICENSE file, not the metadata field. |
| Licence note | GPL-2.0-or-later. The PP repo has **no LICENSE file at its root** (confirmed 2026-11-16), so the add-on source is **NOT vendored** into this repo — see "Vendoring decision" below. |

## What it carries (why this is the W0 pull)

Per R6 §0.2 P1 / STACK-RANKED §0: the only verified free tool carrying the
whole Genesis 8 morph + JCM + expression + FACS layer into Blender as shape
keys and drivers. Adri, Kiriko and Megami are all Genesis-based, so one
wire-up serves all three. Verified present in the pulled code (not assumed):

- Morph sets in the scripting API (`api.py:get_morphs`): `Units`,
  `Expressions`, `Visemes`, `Facs`, `Facsexpr`, `Body`, `Custom`, `Jcms`,
  `Flexions`.
- Operators registered under Blender 5.2.3 headless (175 `daz.*` operators):
  `daz.easy_import_daz`, `daz.import_jcms`, `daz.import_facs`,
  `daz.import_facs_expressions`, `daz.import_visemes`,
  `daz.import_standard_morphs`, `daz.import_body_morphs`,
  `daz.import_custom_morphs`, `daz.import_expressions`,
  `daz.import_baked_correctives`, `daz.import_flexions`.
- Bundled data: `data/facs/` (`genesis81.json`, `genesis9.json`,
  `facecap.json`, `livelink.json`, …) plus Genesis 8 bone/parent/rest-pose
  tables under `data/`.
- FACS / JCM / shape-key / driver code paths present in the pulled source
  (`morphing.py`: 26× "JCM", 48× "facs", 15× "driver"; `driver.py`: 170×
  "driver"; `load_morph.py`: 9× "shape_key").

## Blender install (verified headless)

Working method — copy the extracted folder into the user add-ons directory,
then enable:

```sh
cp -r import_daz-version_5_2_0 ~/.config/blender/5.2/scripts/addons/import_daz
xvfb-run -a env -u PYTHONPATH blender -b --python -c \
  "import bpy; bpy.ops.preferences.addon_enable(module='import_daz')"
```

Headless gotcha (verified): `bpy.ops.extensions.package_install_files`
fails headless with `RuntimeError: Error: Repository not set` — no extension
repository is configured under `--factory-startup`/headless. Use the legacy
add-ons-directory copy above; do not fight the extensions API headless.

After install, point the add-on's Global Settings at the DAZ content
library (N-panel → DAZ Importer → Global Settings) before importing.

## Vendoring decision: NOT vendored (recorded)

The add-on source itself is **not** vendored into this repo in this PR.
Reasons, in order:

1. The PP repo has **no LICENSE file at its root** (confirmed 2026-11-16).
   Vendoring GPL-2.0-or-later code into an unlicensed repo without carrying
   the licence note would misrepresent the code's terms. The licence note
   lives here, next to the pin — but the code itself stays upstream.
2. The add-on is a live upstream (6.7 MB extracted); the pin + zip hash above
   make the fetch reproducible without a copy in-tree.
3. A stale in-repo copy already exists on the workstation
   (`~/workspace/staging-rig-pull/daz-importer/`, build 3056) and its
   `SOURCE.md` **wrongly claims "GPL-3.0"** — the LICENSE file in that same
   copy reads GPL-2.0-or-later. Do not trust that SOURCE.md line; this file
   is the corrected record. If a future lane vendors the add-on, it must
   carry the LICENSE file verbatim and correct that note first.

Fetch-at-build-time is the rule: any lane needing the importer downloads the
pinned zip above, verifies the SHA-256, and installs per the method above.

## Known limits (carried, not hidden)

- **No G8F base figure was importable in W0** — see VERIFICATION.md.
  The free Genesis 8 Female base ships only with a DAZ Studio install
  (free DAZ account + DAZ Install Manager / Daz Connect). No `.duf`/`.dsf`
  figure exists on disk or in this repo. Live morph/JCM/FACS import counts
  are therefore BLOCKED until a signed-in DAZ download lands the base.
- The add-on's Easy Import operator **silently no-ops headless** when the
  target file does not exist (`getMultiFiles` drops missing files, the
  operator still returns `FINISHED`). The import script in this folder
  pre-flights file existence itself and fails loudly instead of trusting
  the operator's return value — see `import_g8f_headless.py`.
