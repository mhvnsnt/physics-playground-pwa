# Megami source — Parvati (Commission)

**Model:** MEGAMI (The Shrine Soul), Western Heart fighter · **Source model:** Parvati (SmutBase commission)
**Owner order:** 2026-11-16 ~09:37 EST — "go get the actual bones and everything from the source, from the Parvati source, and all the bones and joints and morphs and keys and all of that shit, like everything."
**Source-files rule:** every model comes over with ALL its source data, wired into the repo + game from the start.

## Source location

**Release:** `megami-source-parvati-20261116` (this repo) — the full source lives there because the 596 MB blend exceeds the git blob limit.

| File | Size | sha256 |
|---|---|---|
| `ParvatiCommission.blend.part-00` | 314,572,800 | `37941afa278f1a0e984489d81088a69a9f9e3a9f9dfd8d442f9988c2485003c2` |
| `ParvatiCommission.blend.part-01` | 281,287,344 | `b8d10570049d6d2a656d048707fb3c58fe0f5e44665471ce5b380d00362c036c` |
| `ParvatiCommission.rar` | 326,033,257 | `2601d9356f5e530cd0abb0956db99fc47e2b70bba4bec58908ce64fc8dc68ff7` |
| `model-blend-master.glb` | 61,156,276 | `d0a51630ad490c6e00c2d1c5f390696fbaff232793fc270fb2db6ce9c8eff960` |

**Reassemble:** `cat ParvatiCommission.blend.part-00 ParvatiCommission.blend.part-01 > ParvatiCommission.blend`, rename to `Parvati(Commission).blend`, verify sha256 = `cfc9864a15b03989b9dcb559e5fffc02bde8075f26472eeb4308500f01a8612a`. Full hashes in `SHA256SUMS-megami-source-parvati.txt` on the release.

**Pull-back:**
```sh
gh release download megami-source-parvati-20261116 --repo mhvnsnt/physics-playground-pwa --pattern 'ParvatiCommission.blend.part-*' --pattern 'ParvatiCommission.rar' --pattern 'model-blend-master.glb' --dir <dir>
sha256sum -c SHA256SUMS-megami-source-parvati.txt
```

## Census — counted from the blend itself (Blender 4.2.23, linked load)

Full record: [`CENSUS.json`](CENSUS.json) (bone list, shape-key list, image list, object inventory).

- **Armature `Parvati`: 469 bones** (GZM widget rig; DEF-* + *.twk + driver bones).
- **Shape keys: 475 key blocks on mesh `geometry-5` = base `Basic` + 474 morphs.** The 474 morphs match the master GLB's morph-target count exactly. Keys include Genesis 8 face morphs (`AN_LipsG8FV7_*`) and anatomical morphs (`Vagina_Shrink 2/3/4`, `Vagina_Smooth`, …). **Morph count gap CLOSED: 474.**
- **Objects: 66** (55 MESH + 5 LIGHT + 4 EMPTY + 1 ARMATURE + 1 CAMERA). Note: the 2026-10-22 intake record said 90 objects — 24-object discrepancy unresolved, flagged honestly; nothing fudged.
- **Meshes: 55** — body `geometry-5`, clothing (`Top-1`, `The Choker`, `Bodystocking-1`, `geometry-11`–`geometry-18`), `Flora Hair Genesis 8 Female`, `brow10`, `Lashes`, GZM widget meshes, `temp` (sheer robe), `Plane`.
- **Images: 124 (123 packed + 1 external `Render Result` = Blender render buffer, empty path — NOT a missing texture).** All real textures are packed in the blend. The master GLB carried 86; the blend holds 38 more (alternate wardrobe collections etc.). **Clothing textures ARE in the source** (XF / YF02 / Tracy / Kayla / GoldenPalace sets) — the registry's old "clothing textures incomplete in source" note described the STRIPPED conversion, not the source. That gap is closed too.
- **Actions: none** (no animation in the blend; served Megami moves come from Western Heart data, `content/movesets/megami.json`).
- **Served build for contrast:** the shipped `Megami.glb` carries only a 52-bone rig and 65 embedded textures (~311K tris). The reduction lives in the fight build, NOT the source — the source rig is 469 bones.

## Provenance

- SmutBase commission "Parvati", landed 2026-10-22 (WH `roster/parvati/intake/README.md`): Blender 4.02, GZM widget rig, Genesis-family; clothing as separate modeled geometry.
- Original archive `ParvatiCommission.rar` (326 MB, sha `2601d935…`); three later re-downloads byte-identical; extracted once to `Parvati(Commission).blend` (596 MB).
- Fidelity rebuild 2026-11-05 (WH #1575, `tools/anim/export_megami_fidelity.py`): full 469-bone GZM rig, all 474 shape keys as morph targets, outfit fully textured as authored. Cross-checked here independently via `model-blend-master.glb` (22 skins × 469 joints; `geometry-5` 474 morph targets; 86 images / 71 materials).
- Parvati v4 landed via western-heart PR #1694 (redress lane workdir archived on clouddog-storage release `parvati-redress-20261107-20261109` — blend/ + blend-parts/ + full/ + scripts/logs/proofs; pull-back of that tar is a follow-up to this landing).
- Licence: SmutBase intake via Western Heart (roster/parvati) — see western-heart intake records. Licence logged honestly; licence never gates (owner law).

## Wiring into the game

The served `examples/megami/Megami.glb` (52-bone fight rig) is UNCHANGED by this landing — this PR lands the SOURCE, not a new served build. The source is now addressable from the registry (Megami entry carries the source release, blend sha, 469 bones, 474 morphs) and from the realism stack (`docs/build-a-bitch/realism-stack/REALISM-STACK.md`), which folds these counts into the living log. Next steps that consume this source: getting the 474 morphs into a shipped Megami build (same gap as Adri's 557 shape keys), and the clothing-texture refresh (now sourced from the packed textures in the blend, not a re-pull).

## Redress workdir — pulled back 2026-11-16 (addendum)

The Parvati v4 redress lane's workdir was pulled back from **clouddog-storage release `parvati-redress-20261107-20261109`** (tar 2,776,453,120 B, sha256 `7807c82cb3d5fc716f744b82ae0cf51bf53dcbe4e21ba499ee63f8f47a33a9bd`, 7 parts, all downloaded via the GitHub API route and hash-verified per part). 273 entries extracted.

- **`blend/Parvati-Commission.blend` (595,860,144 B) sha256 `cfc9864a…` — BYTE-IDENTICAL to the landed source blend.** The redress lane worked from the same source file.
- **`blend/Parvati-basefix.blend` (600,101,630 B) sha256 `3d61a203b8cad487cf9e551b4774e573c4869abadf7ab3bb105166a716fddc73`** — Parvati v4, landed via western-heart PR #1694. Its home is the WH repo; recorded here, not re-uploaded (derivative, not source).
- **`blend/Parvati-basefix.blend1` (604,097,616 B) sha256 `067e2bb073957c6d90a51a1ef0a39ee1007217c036f3c80b709806dfb6aea3b9`** — Blender backup of an intermediate basefix save.
- **`full/parvati-full.glb` (191,604,148 B) sha256 `0165575bdf3000c15e230bcb2f4d452d557dbae7c6e9889aecd8514e7774d232`** — size matches the WH release copy exactly.
- **`blend-parts/` part hashes == the landed parts** (`37941afa…`, `b8d10570…`).
- **`blend-inspect.json`** — the redress lane's own independent object inventory: **66 objects, 55 MESH + 5 LIGHT + 4 EMPTY + 1 CAMERA + 1 ARMATURE — identical to this census.** Two independent counts agree; the 90-object intake figure stays the only outlier (flagged, unresolved).
- Contents: 31 scripts (fix/export/inspect/extract/eyes/glb), 39 logs, 56 proof images + HTML, 4 docs (`inventory-clothing.md`, `inventory-hair.md`, `megami-default-attire-20261108.md`, `blend-parts/MANIFEST-recovered-blends.md`), plus `inv-scratch/` WH roster/game JSONs.

The tar itself is NOT re-uploaded to the PP release — it duplicates the landed blend + parts. Pull-back path stays the clouddog-storage release above; the extracted workdir is retained in the pull lane's workdir (`_megami-source-pull-20261116/redress/`).
