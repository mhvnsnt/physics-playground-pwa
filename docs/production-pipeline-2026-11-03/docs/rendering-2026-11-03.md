# Rendering recovery — sequential local, free GPU, SheepIt privacy gate

## This VM (verified 2026-11-03)

Ubuntu 24.04.5, 4 vCPUs, 7.7 GB RAM, no GPU, Blender 5.2.0 LTS,
ffmpeg 8.1.2, Python 3.12.3. Eevee and Workbench fail headless (EGL, no
GPU). Cycles is the only headless renderer here.

## Local rules (enforced by scripts/render_sequential.py)

- ONE Blender job at a time (lockfile). Running several heavy Cycles
  jobs together is exactly what OOM-kills them (exit 137, repeatedly).
- Cycles, CPU, Lower Memory preset, tile size 512.
- Previews: 50% resolution, 16–32 samples. Final samples only after a
  preview passes (Blender 5.2 LTS Manual: Lower Memory preset + smaller
  tiles reduce memory use).
- Unload unnecessary scene assets. Reduce oversized texture resolutions.
  Avoid loading multiple copies of the same character.
- Render frames sequentially. Save each completed frame immediately.
  Resume from the last verified frame after a crash.
- A flat-material / untextured render is NEVER proof. Textures stay on
  (downscaled in a light working copy if needed, in a quiet window).

## Free GPU (researched earlier — see free-gpu-work + colab plan)

- Kaggle free GPU notebooks, Google Colab free tier (usually Tesla T4
  16 GB VRAM, ~12 GB RAM, ~12 h session max, ~90 min idle disconnect,
  no guaranteed GPU, ephemeral disk, Drive mount only — re-check limits
  on the provider's own page before planning around a number).
- Existing pipeline on disk: `~/workspace/free-gpu-work/`
  (`colab_blender_render.ipynb`, `kaggle_blender_render.ipynb`,
  `gpu_render.py`) and `~/workspace/colab-kaggle-gpu-plan.md`.
- Private notebooks/datasets only. Delete GPU-side copies after download.
  Never publish a notebook containing a model file.

## SheepIt Render Farm — FREE, with a strict privacy gate

- Free forever, community-powered distributed Blender rendering, per its
  published service information: supports Cycles, Eevee, and Workbench,
  no subscription or credit card. Three-simultaneous-project limit per
  its FAQ. Model: this computer handles editing/preparation, SheepIt
  handles eligible rendering, completed frames are retrieved, FFmpeg
  assembles the final video.
- **PRIVACY GATE — DO NOT HIDE THIS:** project assets are distributed
  to external rendering machines. Only submit content you have
  permission to share that way. **NEVER submit private model files to
  SheepIt. SheepIt is for non-private test renders only, unless Jay
  explicitly approves a specific file for it, by name, in chat.**
  Recommendation: SheepIt for suitable non-private final renders,
  low-resolution previews local.
- Test SheepIt with a small representative NON-PRIVATE project first;
  do not claim it works until frames actually come back.

## Coordinated video delivery (stages)

Character prep (Blender, correct model/rig) → Animation (existing tools,
correct movement) → Measurements (Python/Blender, actual values, never
guessed) → Rendering (local sequential / free GPU, SheepIt non-private
only) → Editing (FFmpeg, decoded final video) → QC (Python/FFmpeg,
validated files + checksums) → Delivery (parent in chat, VIDEO not
stills, caveats plainly stated).

Current queue (all owed, none claimed done):
- Qhala Pass 2 video (action QHala_AUTHORED_LIFE_v01, 144f @24fps;
  staged script `~/workspace/qhala-complete-100/render_pass2_sequence.sh`;
  run in a quiet window; complete phone GLB export still to verify).
- Belly-poke redo: SIDE angle, TEXTURED, contact visible, high quality,
  tight side framing on belly, poke in → contact → deform → withdraw →
  recoil, measured displacement in report.
- Measurements for every model (American units, repo bios, from each
  model's own geometry, "not measurable from this mesh" with reason
  where it does not, never guessed).
- Video batches: all Jay-sent Facebook videos, tracked or recorded as
  failed with exact error, never retried in the same forms, pose CSVs
  are tracking data not clips.
