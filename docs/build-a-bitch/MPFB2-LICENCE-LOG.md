# MPFB2 — CC0 asset licence log (scope: assets only)

**Scope.** This log covers MPFB2 **assets only**. The MPFB2 add-on **code**
is GPL-3.0+ and is NOT pulled, vendored, or shipped anywhere in this
project — it stays an offline Blender-side tool (TOP-20 row 5,
ARCHITECTURE §1). What this project uses is asset data released under
CC0, baked offline; MPFB output itself is unclaimed by the MakeHuman
team (evidence below).

## Licence evidence (primary texts, read 2026-11-08/09)

Upstream repo: github.com/makehumancommunity/mpfb2, pinned at
`master` commit `6ff1eb358f6c1959ced77e79e6dd2406d9a71f49`.

1. `LICENSE.md` §C ("The license for the bundled assets"): "These assets
   have been released under CC0 1.0 Universal. In summary this means
   [they] can be used for any purpose, including commercial purposes."
2. `LICENSE.ASSETS.md` in the same repo is the **full CC0 1.0 Universal
   legal text** — the licence of record for the bundled assets.
3. `LICENSE.md` §D ("Concerning the output from MPFB"): "the MakeHuman
   team makes no claim whatsoever over output" from MPFB — output
   combines CC0 assets with the user's own creative input and carries
   "no limitation on what you can do with this combined output."
4. `LICENSE.CODE.md` is GPL-3.0+ for the add-on code — recorded here
   only to mark it **out of scope**.

## Asset sources

### A. Bundled data inside the mpfb2 repo (CC0 per evidence 1–2)

`src/mpfb/data/` at the pinned commit: `3dobjs/`, `expressions/`,
`mesh_metadata/`, `node_trees/`, `poses/`, `rigs/`, `settings/`,
`targets/`, `textures/`, `uv_layers/`. Includes the macro/detail target
set (~1,258 detail targets) and the `faceunits01` ARKit expression
targets the face stack uses. Pulled per-asset under the procedure below,
never as an unlogged bulk copy.

### B. Downloadable asset packs (official index)

Index: `http://static.makehumancommunity.org/assets/assetpacks.html`
(the URL is the project's own — `src/mpfb/ui/weburls.py`,
`URL_ASSET_PACKS`, in the pinned repo). Each pack page lists its zip
size and a **per-asset table with a licence column per asset**; the
index groups packs under per-section licence headings. Sizes below are
the zip sizes as printed on each pack page (read 2026-11-09). Pack
downloads are served from `files.makehumancommunity.org` /
`files2.makehumancommunity.org` mirrors.

**CC0 packs (39; ≈1,495 MB total):**

| Group | Pack | Size |
|---|---|---|
| System | MakeHuman system assets | 267 mb |
| System | System clothes materials 01 | 45 mb |
| System | System hair materials 01 | 82 mb |
| Targets | Animal 01 | 0.4 mb |
| Targets | Arms 01 | 0.2 mb |
| Targets | Cheek 01 | 0.3 mb |
| Targets | Ears 01 | 0.5 mb |
| Targets | Hands 01 | 0.1 mb |
| Targets | Nose 01 | 1.2 mb |
| Poses | Poses 01 | 1.1 mb |
| Poses | Poses 02 | 1.4 mb |
| Materials (skins) | Skins 01 (natural female) | 99 mb |
| Materials (skins) | Skins 02 (natural male) | 72 mb |
| Materials (skins) | Skins 03 (non-natural) | 130 mb |
| Mesh | Bodyparts 01 (horns) | 0.7 mb |
| Mesh | Bodyparts 04 (nails) | 4 mb |
| Mesh | Bodyparts 05 (beards/moustaches) | 6 mb |
| Mesh | Dress 01 | 44 mb |
| Mesh | Equipment 01 | 17 mb |
| Mesh | Eyebrows 01 | 10 mb |
| Mesh | Eyelashes 01 | 3 mb |
| Mesh | Glasses 01 | 5 mb |
| Mesh | Gloves 01 | 3 mb |
| Mesh | Hair 01 | 217 mb |
| Mesh | Hats 01 | 6 mb |
| Mesh | Hats 02 (helmets) | 22 mb |
| Mesh | Masks 01 | 4 mb |
| Mesh | Pants 01 | 20 mb |
| Mesh | Shirts 01 | 23 mb |
| Mesh | Shoes 01 | 79 mb |
| Mesh | Skirts 01 | 28 mb |
| Mesh | Suits 01 | 40 mb |
| Mesh | Suits 02 | 183 mb |
| Mesh | Underwear 01 | 57 mb |
| Mesh | Underwear 04 (socks) | 5 mb |
| Functional | Hair editor | 18 mb |
| Functional | Visemes 01 (Microsoft style) | 0.2 mb |
| Functional | Visemes 02 (Meta/Oculus style) | 0.1 mb |
| Functional | Faceunits 01 (ARKit style) | 0.2 mb |

Spot-verification at log time: on every CC0 pack page read, **every
per-asset row's licence column read CC0** (no mixed-licence rows found
inside CC0-headed packs).

**CC-BY packs — NOT CC0, excluded from CC0 pulls (25):** Animal 02,
Animal 03, Animal 04, Bodyparts 02, Bodyparts 03, Bodyparts 06,
Dress 02, Dress 03, Equipment 02, Equipment 03, Glasses 02, Hats 03,
Hats 04, Hair 02, Hair 03, Masks 02, Pants 02, Pants 03, Shirts 02,
Shirts 03, Shoes 02, Shoes 03, Skirts 02, Suits 03, Underwear 02,
Underwear 03. These sit under "shared under CC-BY" headings on the
index. They are usable only with attribution; none may be pulled under
this log's CC0 procedure. Pulling one requires its own log entry here
first: pack, author(s) as listed per-asset, and the attribution string
that will ship in the game's credits/notices.

### C. GitHub-hosted CC0 asset repos (makehumancommunity org)

| Repo | Licence (GitHub SPDX) | Repo size | Note |
|---|---|---|---|
| `makehumancommunity/extra-targets` | CC0-1.0 | ~1,055 KB | Extra deformation targets; HEAD `7eaba3453134385bb5ea9811ef0b33b85b4b556d` at log time |
| `makehumancommunity/mpfb-eye-model-v2` | CC0-1.0 | ~214 KB | Eye model v2 |

## Per-asset logging procedure (mandatory at every pull)

No MPFB2 asset ships from any source above until its pull is logged
here, in the same PR that lands the asset:

1. **Pack-level row first:** pack name, source (A/B/C above), exact
   download URL + mirror used, zip byte size, zip sha256, download
   date, and the licence-evidence pointer (index section heading +
   pack page; or repo + pinned commit for sources A/C).
2. **Per-asset rows:** for every asset taken from the pack — asset
   name, type, author, and licence **as listed in that asset's own
   row** on the pack page (or the repo licence file for A/C).
3. **Disagreement = quarantine:** any asset whose own row disagrees
   with the pack's section licence (e.g. a CC-BY row inside a CC0
   pack) is NOT used and is recorded here as quarantined with the
   conflicting evidence. It stays out until the discrepancy is
   resolved from a primary source.
4. **Transformation record:** when an asset is baked/converted (e.g.
   targets → GLB morph targets), the log row names the output file(s)
   it produced, so every shipped morph traces back to a logged CC0
   (or attributed CC-BY) source row.
5. **CC-BY pulls** additionally record the exact attribution string
   shipped in the game's credits/notices before the asset lands.

## Status

Log established 2026-11-09. **No packs bulk-vendored** (per scope);
the first logged pulls land here when the bake wiring (ARCHITECTURE
§5 items 4–6) reaches MPFB2 data.

## CC-BY packs — swept 2026-11-09 (LICENCE-NOT-A-GATE)

The 25 packs previously listed as "NOT CC0, excluded" are now catalogued
for pull under the same per-asset logging procedure as the CC0 set, with
attribution recorded per asset at pull time (procedure steps 1–5 above
apply unchanged; step 5's attribution string is mandatory for these).
Licence per pack section on the official index: CC-BY (attribution).
Packs: Animal 02, Animal 03, Animal 04, Bodyparts 02, Bodyparts 03,
Bodyparts 06, Dress 02, Dress 03, Equipment 02, Equipment 03, Glasses 02,
Hats 03, Hats 04, Hair 02, Hair 03, Masks 02, Pants 02, Pants 03,
Shirts 02, Shirts 03, Shoes 02, Shoes 03, Skirts 02, Suits 03,
Underwear 02, Underwear 03. No bulk vendoring — pulls are logged
per-asset at bake time, exactly as for CC0.
