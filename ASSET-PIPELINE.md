# Asset pipeline: from source to served

How a model gets from its original source file to a file the app serves.
Per-model status is in [`docs/MODEL-STATUS.md`](docs/MODEL-STATUS.md).

Everything here is based on `main` @ `e10e33b` (2026-11-04). Where the repo
doesn't record something yet, this doc says so.

## 1. Ground truth is the original source `.blend`

- Start from the **original source `.blend`, opened clean in Blender**: no
  objects deleted, no decimation, no mesh stripping before it is checked.
  `tools/blender5/original_first_check.py` puts this into code. It opens the
  original as-is, counts rig, clips, images, meshes and shape keys, packs
  textures and counts again, and only then exports a phone GLB.
- **Never byte-extract from a shipped GLB.** A GLB in `examples/` is a
  derivative. Don't treat it as a source, don't carve meshes or textures out of
  its binary chunk, and don't rebuild a model from it. If a shipped file is
  wrong, go back to the `.blend`.
- Source files never enter git. `.gitignore` blocks `*.blend`, `*.fbx`,
  `*.zip`, `*.rar`, `*.7z` and `*.png` / `*.jpg`, plus `local-models/`,
  `private/`, `assets-private/` and `private-refs/`. Where a source is known,
  the repo records only its name (`content/on-disk-models.json`
  `original_file`, registry notes, profiles).

## 2. Blender versions

| Version | Where it comes from | Recorded in repo? |
|---|---|---|
| 4.3.2 | installed via `setup-blender-arm.sh` | **No.** Neither the script nor the version string is in the repo yet. Add the script under `tools/` when it lands. |
| 5.2.2 | current 5.x install | **No.** The string `5.2.2` appears nowhere in the repo. |
| 5.2.3 | `tools-archive-2026-10-31` release on `mhvnsnt/western-heart` | Yes: `tools/blender5/README.md`, `tools/blender5/TOOLCHAIN.md` |
| 5.2.0 LTS | measured on a VM | Yes: `tools/optimization-wiring/tools/blender.md` |
| 4.0.2 | older VM install; several add-ons won't register on it | Yes: `tools/blender5/TOOLCHAIN.md` |

The 4.3.2 and 5.2.2 rows come from the current pipeline brief. Until the
setup script lands, record the exact Blender build used for each export in
that model's registry notes, as existing notes already do ("generated locally
in Blender 5.2"). Headless runs use
`xvfb-run -a env -u PYTHONPATH <blender> -b <file.blend> --python <script> -- …`
(see `tools/blender5/README.md`).

## 3. Export: `.blend` → glTF (GLB)

- Use Blender's stock glTF exporter, binary GLB, Y-up. Export animations with
  force sampling, export morph targets when present (the face labs need them),
  and set image format AUTO so textures embed. Don't export cameras or lights.
  **Draco stays off**: the PWA has no Draco decoder vendored
  (`tools/blender5/bake_and_export.py` header).
- Compress after export with meshopt (`gltfpack` or
  `npx @gltf-transform/cli optimize`). `vendor/three/meshopt_decoder.mjs` is
  in the app shell. Keep the uncompressed export next to it.
- Gate every export:
  - `tools/blender5/validate_gltf.py` (Khronos glTF-Validator). Errors fail.
  - `tools/intake_check.py` (structure, skins, animations, images).
  - `tools/glb_match_check.py <glb> <original_first_check.json>` gives MATCH
    only when skin joints, animation channels and duration are all > 0 and the
    image count matches the original.
  - A texture MISMATCH means the file is labelled clay/procedural, never
    "textured".

## 4. Skeleton rule

**Graft the new meshes onto the skeleton already shipped for that model.
Never re-export the skeleton.** Bone names, joint count, joint order and rest
pose are what the game side is mapped against: rig maps, jiggle chains in
`content/profiles/*.json`, movesets in `content/movesets/`, and retargeted
clips in `content/animation-library.json`. A re-exported skeleton silently
breaks all of these.

- Skin the new mesh to the shipped skeleton's existing joints. Export with
  that armature unchanged.
- Before landing, check with `tools/glb_match_check.py` that the skin joint
  count matches the shipped file.
- Some existing entries were built before this rule, and their skeletons were
  re-exported. Scarlett (1111 → 251-bone deform rig) and Madelyn (522 → 170
  joints) are examples, per their registry notes. Treat their current shipped
  skeleton as the one to keep from now on.

## 5. Served vs device-only

- **Served** = the file is committed under `examples/` (or
  `content/animations/` for the CC0 animation libraries) and its registry
  entry has `base` + `file` with no `deviceOnly`, `local: true` or `imported`
  flag. The app fetches it from the site.
- **Device-only** = the file exists only on one phone, either imported through
  `local-models.js` into IndexedDB (`wh-local-models`) or flagged
  `deviceOnly`. `PhysiqueLabChain.fileFor` / `servedFileFor` (`lab/lab.js`,
  `lab/lab-world-save.js`, `lab/lab-menus-v6-world.js`) return `null` for
  these. **On a fresh install, Play has nothing to load and fails.**
- Moving a model from device-only to served means: commit the GLB under
  `examples/<slug>/`, set `base` + `file`, drop `deviceOnly` / `local` /
  `"source": "device-only"`, update `content/models-data.js` the same way, and
  update every menu list that names the model (`FAVORITES` in
  `lab/lab-mainmenu-v2.js` and `lab/lab-boot.js`, `content/favorites.json`).
  Commit `a024b24` ("Repoint 10 models 2026-11-03: … from device-only to
  served examples paths, cache v51") is the reference. It edited
  `content/models.json`, `content/models-data.js` and `sw.js` together.
- Known gap: seven favorites are served in the registry but still wired
  device-only in the menu. This includes Kiriko, the current default pick. See
  `docs/MODEL-STATUS.md`.

## 6. Where models live in the repo

| What | Path |
|---|---|
| Registry (source of truth) | `content/models.json` |
| Generated twin loaded by the app | `content/models-data.js` (precached in `sw.js`). No generator script for it is in the repo, so keep it byte-for-byte in step with `models.json` |
| Characters | `examples/<slug>/<File>.glb` (e.g. `examples/scarlett/Scarlett.glb`) |
| Props | `examples/props/*.glb` |
| Environments | `examples/environments/*.glb` |
| CC0 test FBX (added in code) | `examples/quaternius/*.fbx` |
| CC0 animation-library characters | `content/animations/*.glb` |
| Physics profiles | `content/profiles/<profile>.json` (never auto-applied) |
| Movesets | `content/movesets/<name>.json` |
| Device-only intake manifest (names only, no files) | `content/on-disk-models.json` |

`_headers` serves `/examples/*` with
`Cache-Control: public, max-age=604800, immutable`. A browser may keep a
replaced GLB at the same path for up to 7 days without re-checking. When a
fix has to reach phones right away, ship it under a new file name and repoint
the registry.

## 7. Service worker cache bump

Every change to the app shell or the registry bumps the cache name in
`sw.js`, so phones drop the old shell:

```js
/* Physics Playground service worker — cache vNN (LABEL YYYY-MM-DD: what changed; vNN-1 was …).
 …
 */
const CACHE = 'physics-playground-vNN';
```

- Go up by one from the value on `main` (currently `v56`). Put the new
  version, a short label, the date and the reason at the front of the header
  comment, and keep the earlier entries after it. Say so in the commit message
  too ("… cache v51").
- If a sibling branch already took the next number, skip it and note why in
  the comment, as v50 does for v49.
- GLBs are **never** precached. Only the app shell in `SHELL` is. Models load
  on demand.
- A docs-only change doesn't need a bump.

## 8. Public dist: what ships

- **`scripts/build-public-dist.sh` is not on `main`** (there is no `scripts/`
  directory), so an explicit allowlist build is **pending**. Today the deploy
  (`.github/workflows/deploy.yml`) copies the whole repo into `dist/` with
  rsync, minus a denylist: `.git`, `.github`, `node_modules`, `e2e`, `tests`,
  `dist`, `private/`, `*teardown*`, `*ripped*`, `assets-private/`. Then a guard
  fails the job if any path in `dist/` matches `*teardown*` or `*private*`
  (case-insensitive). Then it runs `wrangler pages deploy dist`.
- **Rule: teardown and private paths never ship.** That means `local/`,
  `docs/teardown-*`, `private/`, `assets-private/`, `private-refs/`, and any
  `*teardown*` / `*ripped*` path.
- Gaps on `main` today. The allowlist script should close these:
  - `local/` is **not** in the rsync denylist. About 280 files under it would
    be copied into `dist/`.
  - `docs/own-character/TEARDOWN.md` slips past the case-sensitive
    `*teardown*` exclude, and so does
    `local/lyra-mobile/.../Private/PhysiqueLabMobileModule.cpp`. The
    case-insensitive guard catches them, so **the deploy job fails**: run
    41941588002 on `e10e33b` failed with
    "private/teardown assets in deploy". Nothing is being published right
    now. Nothing private leaks, but nothing new deploys either.
  - 11 committed GLBs are over Cloudflare Pages' 25 MiB per-file limit
    (https://developers.cloudflare.com/pages/platform/limits/). An allowlist
    build has to leave them out or host them elsewhere (e.g. R2), and their
    registry entries can't count as served on the live site until then.
