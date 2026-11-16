// Physique Lab — Studio v1, STAGED ONLY. Own code.
// Pose & Photo Studio panel that drives the REAL staged scene:
// lights, camera presets, photo capture, and poses.
// Honest limit: "pose" here picks among the animation clips the loaded
// GLB already carries (idle/life clips via the select/world idle picker).
// Full bone-pose authoring (moving individual bones, saving a new pose
// as data) is phase 2 and is NOT claimed by this module.
// Wiring target: ~/workspace/integrated-rebuild/index.html #studio-panel,
// which today is a stub window (Body/Face/Outfit/Pose pills, no wiring).
// This module does not touch live files; the land job moves it in.

export const LIGHT_PRESETS = {
  bright: { hemi: 1.1, sun: 1.2, sunColor: 0xffffff, label: 'Bright' },
  warm: { hemi: 0.9, sun: 1.0, sunColor: 0xffd9a0, label: 'Warm' },
  cool: { hemi: 0.9, sun: 1.0, sunColor: 0xa0c8ff, label: 'Cool' },
};

export const CAMERA_PRESETS = {
  front: { position: [0, 1.1, 3.4], target: [0, 0.85, 0] },
  threeQuarter: { position: [2.2, 1.3, 2.6], target: [0, 0.85, 0] },
  side: { position: [3.4, 1.1, 0], target: [0, 0.85, 0] },
  closeFace: { position: [0, 1.45, 1.4], target: [0, 1.35, 0] },
};

// Pick a pose clip: prefer an idle/life clip, never a T-pose/bind clip.
// `clips` is an array of { name } from the loaded GLB.
export function pickPoseClip(clips) {
  if (!clips || !clips.length) return null;
  const bad = /t-?pose|bind|reference/i;
  const good = clips.filter((c) => !bad.test(c.name || ''));
  const life = good.filter((c) => /idle|life|breath/i.test(c.name || ''));
  if (life.length) return life[0].name;
  if (good.length) return good[0].name;
  return null; // every clip looks like a bind pose: pose stays as-is, never faked
}

export function applyLightPreset(scene, presetName) {
  const p = LIGHT_PRESETS[presetName];
  if (!scene || !p) return null;
  // The staged scene builds lights in brightScene(); this walks them by
  // type instead of assuming stored handles, so it survives refactors.
  scene.traverse((obj) => {
    if (obj.isHemisphereLight) obj.intensity = p.hemi;
    if (obj.isDirectionalLight) { obj.intensity = p.sun; obj.color.setHex(p.sunColor); }
  });
  return p.label;
}

export function applyCameraPreset(camera, controls, presetName) {
  const p = CAMERA_PRESETS[presetName];
  if (!camera || !p) return null;
  camera.position.set(...p.position);
  if (controls && controls.target) { controls.target.set(...p.target); controls.update(); }
  return presetName;
}

// Photo mode: capture the live canvas as a PNG download. No server, no
// upload; the file stays on the player's device.
export function photoFilename(modelName, when = new Date()) {
  const safe = String(modelName || 'model').replace(/[^a-z0-9]+/gi, '-').toLowerCase();
  const stamp = when.toISOString().replace(/[:.]/g, '-');
  return `physique-lab-${safe}-${stamp}.png`;
}

export function takePhoto(renderer, modelName) {
  if (!renderer || !renderer.domElement) return null;
  const a = document.createElement('a');
  a.href = renderer.domElement.toDataURL('image/png');
  a.download = photoFilename(modelName);
  a.click();
  return a.download;
}

// Mount the Studio panel controls onto an existing panel element.
// `ctx` = { scene, camera, controls, renderer, getModelName, getClips,
//           playClip(name) }. All DOM wiring is guarded: missing elements
// disable that control instead of throwing.
export function mountStudio(panelEl, ctx) {
  if (!panelEl || !ctx) return false;
  const set = (sel, fn) => {
    const el = panelEl.querySelector(sel);
    if (el) el.addEventListener('click', fn);
    return !!el;
  };
  Object.keys(LIGHT_PRESETS).forEach((name) => {
    set(`[data-light="${name}"]`, () => applyLightPreset(ctx.scene, name));
  });
  Object.keys(CAMERA_PRESETS).forEach((name) => {
    set(`[data-camera="${name}"]`, () => applyCameraPreset(ctx.camera, ctx.controls, name));
  });
  set('[data-photo]', () => takePhoto(ctx.renderer, ctx.getModelName && ctx.getModelName()));
  set('[data-pose]', () => {
    const clip = pickPoseClip(ctx.getClips && ctx.getClips());
    if (clip && ctx.playClip) ctx.playClip(clip);
  });
  return true;
}
