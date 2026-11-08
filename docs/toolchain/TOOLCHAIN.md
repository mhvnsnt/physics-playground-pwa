# Toolchain — verified on this VM (2026-11-04)

Rebuilt for this VM. Every version below was run on this machine during
this job, except where it says NOT VERIFIED. Do not copy the pasted
report's numbers over these.

## Verified

| Tool | Verified version / path | Note |
|---|---|---|
| Blender | 5.2.0 LTS, `~/workspace/blender/blender-5.2.0-linux-x64/blender` | NOT 4.3.2. The repo also holds a Blender 5.2.0 split archive under `tools/blender-5.2.0/` (landed earlier). Headless runs use Cycles CPU + the local `libEGL.so.1` fix (`~/workspace/video-mocap/lib` on `LD_LIBRARY_PATH`); never write to `/usr/lib`. |
| ffmpeg | 8.1.2 | NOT 7.1.5. |
| yt-dlp | 2026.10.26 via `python3 -m yt_dlp` | NOT 2025.04.30. Bare `yt-dlp` is NOT on PATH — always use `python3 -m yt_dlp`. |
| Python | 3.12.3 | |
| Node | v24.22.1 locally | Repo CI uses Node 20 — local `node --test` invocations differ from CI. |
| OpenCV | 5.0.0 (opencv-python-headless 5.0.0.93) | |
| NumPy | 2.5.4 | This is what breaks MediaPipe below. |
| Wiggle Bones | present in Blender 5.2 user add-ons (`wiggle_2.py` family) | Runtime jiggle in the PWA is its own spring chains, unaffected. |
| Daz import | `import_daz` present in Blender 5.2 user add-ons | Owned Daz rigs only, private use, no Daz products redistributed. |

## Broken / missing — OWED, not ignored

| Tool | State | Next step |
|---|---|---|
| MediaPipe | pip package 1.2.0 installed, but `import mediapipe` FAILS: `numpy.core.multiarray failed to import` (NumPy 1.x vs 2.5.4 mismatch) | Fix in an isolated venv (pin NumPy 1.x for the tracker venv, or a clean env) — do NOT downgrade the system NumPy blindly. 1.2.2 from the pasted report is NOT verified. Existing CSVs on disk are unaffected. |
| MPFB2 2.0.18 | NOT installed into Blender 5.2. Only `local-models/primaries/mpfb-system-assets-cc0.zip` + source under `own-character-pipeline-v2/tools-src/src/mpfb` | Install MPFB2 into Blender 5.2 from Disk (free, GPL-3.0 tool, CC0 base assets) on the workstation step; MPFB 48-bone template data is already in the pipeline via rigs that use it. |
| gltfpack / meshoptimizer | NOT on PATH | Free install (meshoptimizer releases) — required before the 11-GLB slimming in `plans/mobile-textures.md` can run. |
| KTX2 toktx | NOT on PATH | Free install (KTX-Software releases) — required for KTX2 texture conversion. The PWA-side `KTX2Loader.js` is already vendored (see mobile-textures plan) but NOT yet imported by the staged game. |
| PySceneDetect, Playwright, gltf-transform/Draco | NOT re-verified in this job | Re-check with `python3 -m scenedetect --version`, `node -e "require('playwright')"`, and the transform CLI before claiming them. Draco stays OFF for PWA exports (no decoder vendored) per `tools/blender5/TOOLCHAIN.md`. |

## Desktop-side sources (documented, not installed here)

Unreal Engine (most recent, NOT Unity), MetaHuman, Daz Studio, Live Link
Face, Rokoko, FaceCap, SheepIt, Steam — documented in the repo
(`tools/blender5/TOOLCHAIN.md`, `docs/TOP50-PULLINS.md`) as desktop-side
sources. None is claimed installed on this VM. Paid items among them are
never bought without Jay's separate approval; free tiers only.

## Run it

```sh
bash ~/workspace/toolchain-wireup/scripts/setup-toolchain.sh
```

Check-only: it prints a version report and exits 0 with OWED items listed.
It installs nothing, so re-running it after a sandbox reset is safe; the
OWED installs above are the manual follow-ups it prints.
