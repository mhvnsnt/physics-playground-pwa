'use strict';
/**
 * STATUS: PROTOTYPE — honest label, do not present as finished.
 * prototype-pipeline.js — the TRIPPEDD order, as a runnable checklist.
 *
 * Pattern pulled from: TRIPPEDD-Animation-Studio retarget/ -> render/ ->
 * post/ folders with a manifest per shot (see audit). Rebuilt here in
 * original code as a step runner: steps run in order, the manifest records
 * what ran, and a failure stops the pipeline and names the failed step.
 * What it is NOT: a renderer, a retargeter, or a video encoder. The steps
 * below are placeholders with the real names — each real step (Blender
 * render, ffmpeg encode, GLB export) still has to be wired behind its name.
 */
async function runPipeline(steps, manifest = {}) {
  const ran = [];
  for (const step of steps) {
    try {
      await step.run(manifest);
      ran.push(step.name);
    } catch (err) {
      return { ok: false, ran, failedStep: step.name, error: String(err && err.message || err), manifest };
    }
  }
  return { ok: true, ran, failedStep: null, error: null, manifest };
}

module.exports = { runPipeline };
