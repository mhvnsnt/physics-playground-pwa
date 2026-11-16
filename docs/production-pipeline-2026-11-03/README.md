# Unified production pipeline — Physique Lab (free, automated, self-checking)

Plain language first: one pipeline, not separate jobs that each say "running".
Nothing is done because a process started. Nothing is delivered without a real
output file. Every output gets a checksum and a validation record. A failed job
resumes from the last verified frame or file, never from scratch, never by
guessing. Work Jay rejected can never silently become approved work again.

## The project — keep projects distinct

- **Physique Lab** (this pipeline): repo `mhvnsnt/physics-playground-pwa`,
  private, static PWA, live at https://physics-playground-pwa.vercel.app
  (verify this domain, do not guess a URL). Model files stay local/device-only,
  never into a public repo, never into a public dataset or notebook.
- **TRIPPEDD** (separate Jay project, if verified): see
  [docs/repo-audit-2026-11-03.md](docs/repo-audit-2026-11-03.md). Do NOT merge
  the projects blindly. Only reuse a TRIPPEDD retargeting tool if it is
  actually there, licensed for this use, and fits Physique Lab. If the audit
  cannot verify it, do not claim it.

## Governing rules (hard, no exceptions)

1. No task marked complete because a process started.
2. No deliverable accepted without an actual output file on disk.
3. Every output gets a SHA-256 checksum + validation record
   (`scripts/verify_output.py`).
4. Failed jobs resume from verified checkpoints, never restart blindly.
5. Owner-rejected work stays rejected, by label, forever unless Jay
   explicitly re-approves it in chat:
   - Adri walk (CMU 07_01 v1) = CLUMSY / EXTREMELY_CLUMSY_WALK, not her normal walk.
   - Jessy walk (CMU 07_01 v1) = CLUMSY, not her normal walk.
   - Kiriko AUTHORED_LIFE demo = INHUMAN_WALK, not her normal walk.
   - Adri AUTHORED_LIFE demo = ZOMBIE / FRANKENSTEIN_MUMMY_WALK, Halloween/zombie only.
   - Kiriko belly poke v1 = LOW_QUALITY_FRONT_UNTEXTURED, not proof.
     The redo must be side angle, textured, contact visible.
6. No paid GPU, rendering, or mocap purchases. No commercial game
   files/code/models/animations copied. No leaked material.
7. Adult/mature content is system numbers only in docs/code, no graphic detail.
8. Private model files are NEVER submitted to a distributed render farm.
   SheepIt distributes project assets to external machines — see the
   privacy gate in [docs/rendering-2026-11-03.md](docs/rendering-2026-11-03.md).

## Stages (in order)

0. **Repo audit** — both repos, actual branch, HEAD, outstanding changes,
   task evidence, existing tools. Preserve work, do not overwrite it.
1. **Website recovery** — GitHub HEAD → Vercel deployment source-commit match
   → clean rebuild WITHOUT build cache if stale (`vercel --force`, ONLY with
   Jay's go-ahead for a redeploy, Hobby plan, no paid plan) → verify the
   production domain (HTML/JS/headers/rendered menu) → regression test
   (old emoji menu gone, new menu works mobile + desktop).
   **No menu is fixed until the live domain passes.**
2. **Animation recovery** — corrected retargeting if verified, otherwise the
   CMU 07_01 retarget already on disk + FreeMoCap/MediaPipe (open source,
   prioritized) + Rokoko Vision free tier (30 s/month, limited — do NOT build
   the pipeline around it). Adri + Jessy rebuilds first: full textured,
   feminine mocap, smooth not wobbly. Quality gates in
   [docs/animation-gates-2026-11-03.md](docs/animation-gates-2026-11-03.md).
   A successful retarget script is NOT proof — the rendered character must
   pass visual inspection.
3. **Rendering recovery** — SEQUENTIAL only on this VM (see below), plus free
   GPU notebooks (Kaggle/Colab, private only) for GPU renders.
4. **Video recovery** — Qhala video, belly-poke redo, measurements, video
   batches, as one coordinated delivery, stage by stage.
5. **Final delivery** — verified files, inspected videos, published evidence,
   updated status. A delivery record lists every file, its checksum, and
   what is still owed. Nothing owed is hidden.

## Rendering on this VM (7.7 GB RAM, 4 vCPUs, no GPU — verified 2026-11-03)

- ONE Blender job at a time. Never run several heavy Cycles jobs together;
  that is exactly what OOM-kills them (exit 137 seen repeatedly).
- Cycles, CPU, Lower Memory preset, tile size 512.
- Previews: 50% resolution, 16–32 samples.
- Final samples only after a preview passes.
- Unload unnecessary scene assets. Downscale oversized textures.
  Never load multiple copies of the same character.
- Render frames sequentially. Save each completed frame immediately.
- Resume from the last verified frame after a crash.
- Eevee and Workbench fail headless here (EGL, no GPU) — Cycles is the
  only headless renderer on this VM. A flat-material / untextured render
  is NEVER proof. Textures stay on (downscaled if needed, in a quiet window).
- Enforced by `scripts/render_sequential.py` (lockfile: one job at a time).

## Free GPU / distributed rendering

- Kaggle / Colab free GPU notebooks: see `~/workspace/free-gpu-work/`
  (`colab_blender_render.ipynb`, `kaggle_blender_render.ipynb`,
  `gpu_render.py`) and `~/workspace/colab-kaggle-gpu-plan.md`.
  Private notebooks/datasets only. Delete GPU-side copies after download.
- SheepIt: FREE, community distributed Blender rendering, Cycles/Eevee/
  Workbench, no subscription or card per its published info, 3 simultaneous
  projects per its FAQ. **PRIVACY GATE: SheepIt distributes assets to
  external machines, so NEVER submit private model files there. SheepIt is
  for non-private test renders only, unless Jay explicitly approves a
  specific file for it, by name, in chat.** This precaution is not hidden.

## Animation quality gates (summary — full list in docs)

Full-body, not upper-body only. Correct left/right legs. Knees bend the
correct direction. Feet contact the ground. No sliding in planted-foot
phases. Natural hip/shoulder movement. Correct weight transfer. No rig
explosions or disappearing parts. Original proportions preserved. FULL
textured character in the final video. Video proof + frame-by-frame QC.
Visual gates default to NOT PASSED until a visual check is recorded —
`scripts/qc_animation.py` cannot auto-pass a visual gate.

## Coordinated delivery stages

Character prep (Blender, correct model/rig) → Animation (existing tools,
correct movement) → Measurements (Python/Blender, actual values, never
guessed) → Rendering (local sequential / free GPU, SheepIt non-private
only) → Editing (FFmpeg, decoded final video) → QC (Python/FFmpeg,
validated files + checksums) → Delivery (parent in chat, video not stills,
caveats plainly stated).

## Scripts

- `scripts/verify_output.py` — checksum + validate a file (exists, non-empty,
  JSON parses, video decodes via ffprobe, GLB header size matches).
- `scripts/render_sequential.py` — one-Blender-job lockfile + Cycles
  Lower Memory render command builder + resume-from-last-frame helper.
- `scripts/qc_animation.py` — animation gate record; visual gates stay
  NOT PASSED until recorded as visually inspected.
- `scripts/website_check.py` — local served-file checks (sw.js cache string,
  no emoji in the live menu file, no top-level boot auto-load) + the
  headed/browser verification steps that must run on the live domain.
  Local checks alone never prove the live site is fixed.

## What is free

Blender $0, FFmpeg $0, Python $0, MediaPipe $0, FreeMoCap $0, GitHub Free
$0 for eligible usage, SheepIt $0 (with the privacy gate above), Vercel
Hobby $0 within plan limits, open-source retargeting tools $0. Some services
have usage limits, but this pipeline does not require buying a GPU, a
rendering subscription, or commercial mocap software.
