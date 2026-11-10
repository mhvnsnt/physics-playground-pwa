# TOOLCHAIN — the pipeline's tools, in the repo

Owner order (2026-11-10, TOOLCHAIN-IN-REPO LAW): **the tools and their
knowledge live in this repo**, not scattered in workspace folders. Every
lane that touches models reads this file first. An unknown file or format
is researched first — never labelled corrupt blind (the 7 intake blends
sat "unreadable" for days because no lane knew they were Blender 5.x
files; see the header section below).

Machine-readable mirror: [`toolchain.json`](toolchain.json).
Stand the tools up from the repo alone:
[`bootstrap-toolchain.sh`](bootstrap-toolchain.sh) (Blender 5.2.4 +
4.2.3, fetched from this repo's `toolchain-2026-11-10` release,
size + SHA-256 verified, refuses on mismatch). This repo is private,
so the fetch authenticates — `gh` CLI first, then a token env; an
anonymous download answers 404 (measured 2026-11-10).

The render stack keeps its own pin + bootstrap
([`render/blender-pin.json`](render/blender-pin.json),
[`render/bootstrap.sh`](render/bootstrap.sh), PR #147) — this manifest
covers the whole pipeline and cross-links it.

## The tools

| Tool | Version | What it is for | Where it lives |
| --- | --- | --- | --- |
| Blender | **5.2.4 LTS** | Conversion Blender for current files. Opens **every** .blend generation, including 5.x new-header files nothing older can read. | Release `toolchain-2026-11-10` (this repo); workspace: `_models-ship-20261109/intake/blender52/` |
| Blender | **4.2.3 LTS** | Legacy conversion Blender for ≤4.x files (the PR #162 intake conversions). **Cannot open 5.x files.** | Release `toolchain-2026-11-10` (this repo); workspace: `_models-ship-20261109/intake/blender42/` |
| Blender | **4.0.2** | Render-stack pin (PR #147): EEVEE + Cycles proof renders, Life Cut capture. | `render/blender-pin.json` + `render/bootstrap.sh` (official download, hash-pinned); backup copy in release `tools-archive-2026-10-31` on `mhvnsnt/western-heart` |
| Blender | 5.2.3 | Earlier 5.x build, archive-only. | Release `tools-archive-2026-10-31` on `mhvnsnt/western-heart` (see `~/TOOLS.md`) |
| Blender | 3.6.23 | Legacy LTS. Also rejects 5.x files. | Archive-only (tools archive) |
| gltf-transform | CLI **4.5.1** (`@gltf-transform/cli` ^4.5.1), Node v24.22.1 | GLB reduction to Pages-fit (≤25 MiB): dedup → prune → weld → texture resize → meshopt. **No decimation** — rigs/morphs/clips preserved. | npm package; workspace install `_models-ship-20261109/gt-tools/` |
| Conversion scripts | repo pipeline | .blend → GLB export, inventory, pair renders. | Workspace `_models-ship-20261109/intake/` (`export52.py` = 5.x exporter of record; `export_glb_noapply.py` = 4.x; `inventory52.py`; `render_blend.py`) |
| Render stack | PR #147 | Chunked/resumable frame rendering + verified assembly. | [`render/`](render/) in this repo |
| cf_deploy.py | Cloudflare connector | The working deploy route (direct upload; GitHub Actions minutes are exhausted until Dec 1). | `~/workspace/custom-connectors/custom.cloudflare/bin/cf_deploy.py` |

Blender is GPL software (GPL-3.0); redistributing the release archives
is permitted under the GPL, and each archive carries Blender's own
license files (`license/` inside the tree).

## The .blend header — why "unreadable" files were fine

**Classic header (Blender ≤ 4.x), 12 bytes** — sourced from Blender's
own `writefile.c` format comment: `BLENDER` (7 bytes) + pointer-size
char (`_` = 32-bit, `-` = 64-bit) + endianness char (`v` = little,
`V` = big) + 3-digit version. Example: `BLENDER-v404`.

**New header (Blender 5.0+), 17 bytes** — `BLENDER17-01v0502`:
`BLENDER` + `17` + pointer char (`-`) + `01` + endianness char (`v`)
+ 4-digit version (`0502` = Blender 5.2), then the first data block.

- **Sourced** (Blender developer mont29, "Upcoming Blender 5.0 Release
  & Compatibility Breakages", devtalk.blender.org, 2025-06-16):
  Blender 5.0 introduced a new blend-file header as a side effect of
  supporting >2 GB data blocks (block lengths went 32-bit → 64-bit);
  **versions older than 4.5 will not open files from Blender 5.0 and
  later**; 4.5 can read the new format but writes the old one; 5.x
  writes only the new one. The same release also lengthened data-block
  names (63 → 255 bytes), changed geometry-attribute storage, and made
  zstd compression the default on save — so a 5.x .blend may start
  with zstd magic bytes, not `BLENDER`, until decompressed.
- **Empirical** (community `bver` header-sniffer script,
  blenderartists.org): the 17-byte parse above
  (`^BLENDER(?:\d\d)?[_-](?:\d\d)?[vV](\d\d?)(\d{2})`). The meaning of
  the `17` and `01` fields is **not publicly documented** — treat them
  as format constants, not as numbers to interpret.
- **Empirical (ours, 2026-11-09/10)**: all 7 blocked intake blends
  (Reptilian, Juniper Actias, Matara Kan, Grussy, Hara, Desert Gobbo,
  Lizzy) carry `BLENDER17-01v0502` after zstd decompression. Blender
  4.2.3 and 3.6.23 reject them with "Failed to read blend file … not a
  blend file"; Blender 5.2.4 opens them fully (Lizzy: 212 objects /
  196 meshes / 3 armatures / 5 shape-key blocks).

**Rule: "not a blend file" from an old Blender means WRONG VERSION,
not corruption.** Sniff the header (decompress first if the file starts
with zstd/gzip magic), read the version out of it, and pick the Blender
from this manifest that matches.

## Known walls (measured, not guessed)

- **5.x files need 5.x Blender** (4.5 reads them; nothing older does).
  Convert with 5.2.4; the exported GLB is version-independent.
- **`export_apply=False` on every glTF export.** With apply on, shape
  keys strip to zero (measured on Mae Okyra: 672 → 0). Both exporter
  scripts above already set it — never "fix" it.
- **Lossless-texture gate on reductions.** Lossy WebP destroyed
  Melanie's alpha cutouts (black blotches, floating glasses) and the
  texture-compression stage scrambled Kasumi's textures into shards —
  while every numeric gate (counts, hashes) passed both broken files.
  Reductions keep textures lossless (PNG resize → lossless WebP), and
  prune must never delete an in-use texture (Melanie's
  `Fabric_Emissive` was pruned while in use).
- **Pair-render gate.** Every conversion/reduction ships only with an
  original-vs-served render pair that matches, eyeballed. Counts and
  hashes cannot see texture damage; pictures can.
- **Rig widgets are not geometry.** `WGT-*` / `cs_*` objects are rig
  UI; `export52.py` deletes them inside the export session only — the
  source .blend is never modified.
- **Headless Blender on this VM runs under `xvfb-run -a`** (Blender
  4.0.2 segfaults bare `-b` without libEGL; the render stack instead
  vendors the two EGL packages — see `render/blender-pin.json`).
- **Pages cap:** a GLB must be ≤25 MiB to serve from the deploy; the
  reduction pipeline above exists for that, without decimation.

## Sources

- Blender dev (mont29), "Upcoming Blender 5.0 Release & Compatibility
  Breakages" — https://devtalk.blender.org/t/upcoming-blender-5-0-release-compatibility-breakages/37078/6
- Blender source, `writefile.c` file-format comment (classic 12-byte
  header) — https://projects.blender.org/archive/blender-archive/raw/commit/fc9ec1b9d80fb17d3cc5d3c63f8e4bb356fa7ebc/source/blender/blenloader/intern/writefile.c
- `bver` .blend version sniffer (17-byte header parse) —
  https://blenderartists.org/t/shell-script-to-identify-blend-file-version/1625311
- Render stack pin (Blender 4.0.2, SHA-256 + Blender-published MD5) —
  [`render/blender-pin.json`](render/blender-pin.json)
