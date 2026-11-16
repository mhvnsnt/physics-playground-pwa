# Mocap Cleanup Stack — killing the jitter, filling the gaps

Owner order (2026-11-09): video mocap comes out jumpy — the base motion is
good but the skeleton jumps around at the head, neck, legs and other bones,
and it doesn't read as the full motion. Pull in ~10 top-level systems that
fill and fix mocap gaps, the top-level way: blending/mixing modes,
describing the motion in words and using the description to target the
mocap better, and combining video mocap with generated motion.

This stage sits between TRACKING and RETARGET in the pipeline
(`tools/ai-animation/` PIPELINE.md): tracked clips enter dirty, leave
measured-clean, and every claim is a before/after number from
`jitter_metrics.py`. A cleanup that can't show its numbers didn't happen.

## The 10 picks

| # | System | What it fixes | Status here |
|---|--------|---------------|-------------|
| 1 | **Jitter metric suite** (ours, `jitter_metrics.py`) | Nothing gets "fixed" by vibes again: per-bone jerk RMS, accel RMS, high-frequency energy ratio, foot skate during contact — the same quantities WHAM reports (jitter, foot sliding). | **Runs** — gates every other stage |
| 2 | **One Euro filter** (Casiez, Roussel & Vogel 2012) | Standing/per-frame jitter without lagging real fast motion — cutoff adapts to signal speed. The tracked-input standard in games/VR. | **Runs** (`filters.py`), shipped default |
| 3 | **Savitzky–Golay + smoothing-spline global fit** (SciPy) | Zero-phase offline smoothing and a whole-trajectory global fit whose stiffness is set from the measured noise floor, not hand-tuned. | **Runs** (`filters.py`), bake-off vs #2 in the proof |
| 4 | **SmoothNet** (Zeng et al., ECCV 2022) | Learned temporal-only de-jitter network; plug-and-play after any pose estimator, trained on real mocap smoothness. | Adapter (`adapters/SMOOTHNET.md`) — CPU-feasible weights, run as a batch stage |
| 5 | **GVHMR** (Shen et al., SIGGRAPH Asia 2024) — WHAM (Shin et al., CVPR 2024) as alternate | Fixes jitter at the SOURCE: world-grounded tracking instead of per-frame camera-space poses; WHAM's contact-aware trajectory refinement is the reference design for our foot lock. Re-track bad clips instead of polishing noise. | Adapter (`adapters/GVHMR-WHAM.md`) — GPU stage (Kaggle/Colab per ai-animation runbook) |
| 6 | **Contact-aware foot lock** (ours, `footlock.py`) | Foot skate: a planted foot must not translate. WHAM-style contact refinement applied post-hoc to any tracked clip with plant flags. | **Runs** — measured by metric #1's foot_skate |
| 7 | **Visibility-gated analytic inbetweening** (ours, `gapfill.py`) | Tracker dropouts/occlusion spikes: frames the tracker itself flags low-visibility are holes, bridged with C1 Hermite splines matched to boundary velocity. | **Runs** — short gaps only (≤12 frames) |
| 8 | **Diffusion inbetweening — BAMDI class** (Peng et al. 2025; CondMDI/SceneMI line) | Long gaps and whole missing beats: bidirectional autoregressive diffusion inbetweening hits keyframes precisely with smooth transitions, where an analytic bridge would invent a straight line. | Adapter (`adapters/INBETWEENING.md`) — GPU stage |
| 9 | **Text-to-motion fill — MoMask / MotionGPT class** (Guo et al. CVPR 2024; Jiang et al.) | Missing or unusable sections GENERATED from the motion description (#10), then retargeted in — the owner's "combine video mocaps with generated ones". MoMask is the quality reference; MotionGPT the unified motion-language route. | Adapter (`adapters/TEXT-TO-MOTION.md`) — GPU stage, description-driven |
| 10 | **Blender NLA mixing + the Motion Description Protocol** | **Mixing modes:** takes and layers combine in Blender's NLA (additive/replace strips, per-strip blend + influence) — a cleaned video take, a generated fill and a performance layer stack instead of competing. **Words:** every clip carries a structured motion description (`MOTION-DESCRIPTION-PROTOCOL.md`) written from watching it; the description drives take selection, correction targeting, and the text condition for #9. | **Runs** as pipeline convention (`nla_mix.py` strip-plan generator + protocol doc) |

Picks 1, 2, 3, 6, 7 run today on CPU in `cleanup_pipeline.py`. Picks 4, 5,
8, 9 are wired as adapters with pinned upstreams and exact run contracts
(GPU sessions per the ai-animation Kaggle/Colab runbook); each adapter
says what it consumes, what it emits, and which metric proves it helped.
Nothing is "integrated" on paper only — an adapter that has not run is
labelled NOT YET RUN in its file, with the run command ready.

## The shipped chain (`cleanup_pipeline.py`)

1. **Gap repair** — visibility-gated Hermite bridge (pick 7)
2. **Filter** — One Euro on all signals; directions re-normalised, body
   bases re-orthogonalised (pick 2; picks 3/4 are drop-in replacements
   at this stage, chosen by the bake-off numbers)
3. **Foot lock** — contact-anchored ankles (pick 6)
4. **Measure** — full metric table before/after, amplitude guard so
   "smooth" never means "flattened" (pick 1)

Input/output is the body-solve JSON schema of our retarget stage, so a
cleaned clip drops straight back where it came from.

## Proof

`proof/` — a real tracked clip from our own library (the Adri walk/waddle
body solve, 188 frames @ 29.97 fps) run through the chain:
`proof/PROOF.md` (numbers), `proof/out/metrics_before_after.json`,
`fig_traces.png`, `fig_jitter_zoom.png`, `fig_sticks.png`,
`proof_before_after.mp4`, `cleaned.json`. Reproduce with
`proof/run_proof.py <clip.json> proof/out`.

## Licences (logged honestly; per owner law 2026-11-09 licence never gates)

One Euro: public algorithm (paper), our implementation. SciPy: BSD.
SmoothNet: MIT (code), weights per upstream repo. GVHMR: upstream repo
terms (research). WHAM: research-only per MPI. BAMDI/CondMDI: upstream
repo terms. MoMask: MIT (code), HumanML3D data terms for weights.
MotionGPT: upstream repo terms. Blender: GPL (run-only, never vendored).
