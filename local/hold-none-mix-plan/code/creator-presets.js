// Build 10: creator presets + world-mix sharing, numbers only.
// A preset is slider numbers + a physics profile name + a scene id. It is
// NOT a model file, NOT a texture, NOT a game file, and it never carries a
// file path to someone else's model. Sharing a preset shares numbers; the
// receiver's own model must already be theirs, with its licence recorded.
'use strict';
const { clamp } = require('./chimera-core');
function validatePreset(preset) {
  if (!preset || !preset.id || !preset.modelSlot) return { ok: false, error: 'preset needs id and modelSlot' };
  if (preset.sliders && Object.values(preset.sliders).some((v) => !Number.isFinite(v) || v < 0 || v > 100)) return { ok: false, error: 'sliders must be 0-100' };
  if (preset.filePath) return { ok: false, error: 'presets never carry file paths' };
  return { ok: true, preset: { id: preset.id, modelSlot: preset.modelSlot, sliders: preset.sliders || {}, physicsProfile: preset.physicsProfile || 'maker-auto', sceneId: preset.sceneId || null } };
}
function worldMix(worlds) {
  // Same shape as chimera-lab.js createMix: systems + spots combine, no duplicates.
  const systems = [], spots = [];
  for (const w of (worlds || [])) {
    for (const s of (w.systems || [])) if (!systems.includes(s)) systems.push(s);
    for (const s of (w.spots || [])) if (!spots.includes(s)) spots.push(s);
  }
  return { worlds: (worlds || []).map((w) => w.id), systems, spots };
}
module.exports = { validatePreset, worldMix, clampSlider: (v) => clamp(v, 0, 100) };
