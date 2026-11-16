# Diffeomorphic DAZ Importer — USAGE (CEILING W0)

How W1 / W2 / W12 / W14 use the importer next. Pin + verification live in
`VERSION-PIN.md` and `VERIFICATION.md` in this folder.

## 1. Get the importer (fetch-at-build-time, never vendored)

```sh
curl -sL -o import_daz-5.2.0.zip \
  https://codeload.github.com/Diffeomorphic/import_daz/zip/refs/tags/version_5_2_0
sha256sum import_daz-5.2.0.zip
# expect: b6921c46e9a876fe88ab0ef75f47c8eac67cf4c4314059871d2a78bdcfccf9d2
unzip -o import_daz-5.2.0.zip
```

Licence: GPL-2.0-or-later (see VERSION-PIN.md). Do not vendor the source
into a repo that has no LICENSE file without carrying the LICENSE file
verbatim.

## 2. Install under Blender 5.2.3 (headless)

```sh
BLENDER=~/workspace/tools/blender-5/blender-5.2.3-linux-x64/blender
cp -r import_daz-version_5_2_0 ~/.config/blender/5.2/scripts/addons/import_daz
xvfb-run -a env -u PYTHONPATH "$BLENDER" -b --python -c \
  "import bpy; bpy.ops.preferences.addon_enable(module='import_daz')"
```

Do **not** use `bpy.ops.extensions.package_install_files` headless — it
fails with `RuntimeError: Error: Repository not set`. In the Blender UI
the normal route is Edit → Preferences → Add-ons → Install from disk.

Then set the DAZ content library path: N-panel → DAZ Importer → Global
Settings (or the add-on's settings file). Without a library path the
importer cannot resolve textures / morph paths.

## 3. Get a Genesis 8 Female base figure (LOGIN-GATED — the W0 blocker)

Free, but only through DAZ: free DAZ account → DAZ Studio (free) → DAZ
Install Manager / Daz Connect → claim **Genesis 8 Starter Essentials**.
The figure then lives in the content library (e.g.
`My DAZ 3D Library/People/Genesis 8 Female/`). No `.duf` exists on disk
or in this repo yet — see VERIFICATION.md for the exact gate and the
searches that established it. Never pull the base from an unofficial
mirror.

## 4. Import headless (the script in this folder)

```sh
xvfb-run -a env -u PYTHONPATH "$BLENDER" -b \
  --python docs/build-a-bitch/diffeomorphic/import_g8f_headless.py -- \
  --duf "/path/to/My DAZ 3D Library/People/Genesis 8 Female/Genesis 8 Female.duf" \
  --out-dir /path/to/out
```

Outputs in `--out-dir`: `import_report.json` (morphs per set —
Units/Expressions/Visemes/Facs/Facsexpr/Body/Custom/Jcms/Flexions — plus
shape keys, drivers, bones, verts), `g8f_import.blend`,
`g8f_import_front.png` (Workbench front render, own-eyes proof).

Exit codes: 0 = imported + counted; 1 = missing/invalid `.duf`;
2 = import ran but produced no objects; 3 = add-on failed to enable.
The script pre-flights file existence because the Easy Import operator
returns `FINISHED` and imports nothing on a missing file (verified W0).

## 5. What each W-step does with it

- **W1 (Adri export rescue):** if `Adrii_v5.2.blend` stays unrecoverable,
  this importer is the alternate path — re-open the DAZ-side source (or a
  G8F base + her shape) and re-derive her 557 shape keys and correctives
  through it. Do not apply base G8F morphs to Adri blind: her fit is
  Genesis-*style*, unverified (R6 §1).
- **W2 (ARKit→Adri-557 mapping):** the mapping table needs the imported
  morph set as its source of names — import first, map second.
- **W12 (Kiriko):** she IS stock G8F, so the platform fits 1:1. Import →
  verify which FACS/viseme morphs survive into her served GLB (the morph
  gate) → ARKit mapping → MediaPipe face + hands. Mis-pull guardrail:
  public "Kiriko for G8F" packs are **Overwatch's Kiriko** — a different
  character. Never apply them to our Kiriko.
- **W14 (Megami):** re-derive G8F expressions / FACS / pose JCMs into the
  v25 Parvati line from the Genesis side; her 474 source morphs are
  already in-repo (PRs #194/#197). Mis-pull guardrail: "Parvati Holcomb
  for G8F" is **The Outer Worlds' Parvati** — a different character.
  Never pull it as her pack.

## 6. In-Blender (UI) quick path

N-panel → DAZ Importer → Easy Import → pick the `.duf`. The figure
arrives with full armature, morphs as shape keys with drivers, corrective
shape keys, materials as Principled BSDF, optional Rigify/MHX conversion.
Morphs are then drivable via the add-on's scripting API
(`import_daz.api.get_morphs(ob, morphset)`).

## Licence note

Importer: GPL-2.0-or-later. DAZ base content: proprietary DAZ licence
(free base; store licence on content) — renders/animations you make are
covered by DAZ's standard licence; check daz3d.com terms for
interactive/game use per asset before shipping DAZ-derived content.
