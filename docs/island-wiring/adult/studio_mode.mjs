// studio_mode.mjs — photo/studio mode (HS2-studio pattern rebuilt in our own code).
// What HS2 Studio does, measured from public descriptions (see RESEARCH.md):
// pick a map, place characters, pick a pose/situation, set lighting with many
// controls, and frame the shot with a free-form camera. We rebuild that shape:
// a camera state, a light rig, framing presets, and a save/load scene format.
// No rendering here — this module is the state + validation the game UI drives.
// Nothing copied from HS2: no HS2 code, poses, dialogue, art, or logos.
export const CAMERA_LIMITS = {
  fov: [20, 70],            // degrees; narrow = close-up, wide = scene
  distance: [0.4, 12],      // metres from target
  height: [0.2, 3.5],       // metres above ground
  orbitDeg: [-180, 180],    // around the target
  tiltDeg: [-60, 60],       // up/down
};
export const LIGHT_LIMITS = {
  keyIntensity: [0, 5], fillIntensity: [0, 5], rimIntensity: [0, 5],
  colorTempK: [2700, 7500], // warm candlelight -> cool daylight
  shadowResolution: [512, 4096],
};
export const LIGHT_PRESETS = {
  daylight:  { key: 3.0, fill: 1.2, rim: 0.8, tempK: 5600, shadow: 2048 },
  goldenHour:{ key: 2.6, fill: 0.7, rim: 1.6, tempK: 3200, shadow: 2048 },
  candlelit: { key: 1.2, fill: 0.4, rim: 0.5, tempK: 2700, shadow: 1024 },
  overcast:  { key: 1.6, fill: 1.4, rim: 0.4, tempK: 6500, shadow: 1024 },
  night:     { key: 0.6, fill: 0.3, rim: 1.0, tempK: 4000, shadow: 1024 },
};
export const FRAMING_PRESETS = {
  portrait:   { fov: 35, distance: 1.2, height: 1.55, orbitDeg: 0, tiltDeg: 0, target: 'head' },
  fullBody:   { fov: 45, distance: 3.2, height: 1.2, orbitDeg: 0, tiltDeg: -5, target: 'hips' },
  closeUp:    { fov: 30, distance: 0.6, height: 1.5, orbitDeg: 0, tiltDeg: 0, target: 'face' },
  threeQuarter:{ fov: 40, distance: 2.2, height: 1.4, orbitDeg: 35, tiltDeg: -5, target: 'chest' },
  wideScene:  { fov: 55, distance: 7.0, height: 2.0, orbitDeg: -20, tiltDeg: -10, target: 'scene' },
};

const clamp = (v, [lo, hi]) => Math.min(hi, Math.max(lo, v));

export function newStudioScene({ area = 'village', characters = [] } = {}) {
  return {
    version: 1, area, characters: [...characters], // character ids placed in the scene
    camera: { ...FRAMING_PRESETS.fullBody },
    lights: { preset: 'daylight', ...LIGHT_PRESETS.daylight, hdri: null },
    // hdri: null = no HDRI yet (OWED asset — see WIRED.md). Own-code stand-in is
    // the three-point rig above; an HDRI slot exists so one can be added later.
    freePlay: false, // free-play scene builder (lust-skyrocket order): player composes
                     // who/where/what freely once the scene's characters consent in-fiction.
  };
}

export function setCamera(scene, patch) {
  const c = scene.camera;
  if (patch.fov !== undefined) c.fov = clamp(patch.fov, CAMERA_LIMITS.fov);
  if (patch.distance !== undefined) c.distance = clamp(patch.distance, CAMERA_LIMITS.distance);
  if (patch.height !== undefined) c.height = clamp(patch.height, CAMERA_LIMITS.height);
  if (patch.orbitDeg !== undefined) c.orbitDeg = clamp(patch.orbitDeg, CAMERA_LIMITS.orbitDeg);
  if (patch.tiltDeg !== undefined) c.tiltDeg = clamp(patch.tiltDeg, CAMERA_LIMITS.tiltDeg);
  if (patch.target !== undefined) c.target = String(patch.target);
  return scene.camera;
}
export function applyFraming(scene, name) {
  if (!FRAMING_PRESETS[name]) return { ok: false, reason: `unknown framing ${name}` };
  scene.camera = { ...FRAMING_PRESETS[name] };
  return { ok: true, camera: scene.camera };
}
export function setLights(scene, patch) {
  const l = scene.lights;
  if (patch.preset) {
    if (!LIGHT_PRESETS[patch.preset]) return { ok: false, reason: `unknown light preset ${patch.preset}` };
    Object.assign(l, { preset: patch.preset, ...LIGHT_PRESETS[patch.preset] });
    return { ok: true, lights: l };
  }
  if (patch.key !== undefined) l.key = clamp(patch.key, LIGHT_LIMITS.keyIntensity);
  if (patch.fill !== undefined) l.fill = clamp(patch.fill, LIGHT_LIMITS.fillIntensity);
  if (patch.rim !== undefined) l.rim = clamp(patch.rim, LIGHT_LIMITS.rimIntensity);
  if (patch.tempK !== undefined) l.tempK = clamp(patch.tempK, LIGHT_LIMITS.colorTempK);
  if (patch.shadow !== undefined) l.shadow = clamp(patch.shadow, LIGHT_LIMITS.shadowResolution);
  if (patch.hdri !== undefined) l.hdri = patch.hdri; // string id of an HDRI asset, or null
  l.preset = 'custom';
  return { ok: true, lights: l };
}
export function validateScene(scene) {
  const errors = [];
  if (!scene || typeof scene !== 'object') return { ok: false, errors: ['scene is not an object'] };
  if (!scene.area) errors.push('scene.area missing');
  if (!Array.isArray(scene.characters)) errors.push('scene.characters must be an array');
  const c = scene.camera ?? {};
  const l = scene.lights ?? {};
  if (!scene.camera) errors.push('scene.camera missing');
  if (!scene.lights) errors.push('scene.lights missing');
  for (const [k, [lo, hi]] of Object.entries(CAMERA_LIMITS))
    if (c[k] !== undefined && (c[k] < lo || c[k] > hi)) errors.push(`camera.${k}=${c[k]} outside [${lo},${hi}]`);
  if (l.key < 0 || l.key > 5) errors.push(`lights.key=${l.key} outside [0,5]`);
  if (l.tempK < 2700 || l.tempK > 7500) errors.push(`lights.tempK=${l.tempK} outside [2700,7500]`);
  return { ok: errors.length === 0, errors };
}
export function serializeScene(scene) { return JSON.stringify(scene, null, 2); }
export function deserializeScene(json) {
  const s = JSON.parse(json);
  const v = validateScene(s);
  if (!v.ok) throw new Error(`invalid studio scene: ${v.errors.join('; ')}`);
  return s;
}
