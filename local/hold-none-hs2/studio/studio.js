'use strict';
/**
 * Physique Lab studio system — ORIGINAL code.
 * Pattern only, inspired by the *concept* of a studio/pose tool:
 * pose templates, per-part keys, camera, lighting, and scene save/load.
 * No game studio code copied. A scene is plain JSON and loads back exactly.
 */
const fs = require('fs');
const path = require('path');

function loadTemplates(file) {
  return JSON.parse(fs.readFileSync(file || path.join(__dirname, 'pose-templates.json'), 'utf8'));
}
function findTemplate(templates, name) {
  const t = (templates.templates || []).find((x) => x.name === name);
  if (!t) throw new Error(`Unknown pose template: ${name}`);
  return t;
}

class StudioScene {
  constructor() {
    this.characters = []; // { cardName, pose, joints }
    this.camera = { position: [0, 1.6, 3], lookAt: [0, 1, 0], fov: 50 };
    this.lighting = { key: { intensity: 1.0, color: '#ffffff' }, fill: { intensity: 0.4, color: '#cfe0ff' } };
  }
  addCharacter(cardName) {
    const c = { cardName, pose: 'Standing', joints: {} };
    this.characters.push(c); return c;
  }
  // Apply a named pose template, optionally overriding single joints (part keys).
  applyPose(character, templates, poseName, overrides = {}) {
    const t = findTemplate(templates, poseName);
    character.pose = t.name;
    character.joints = { ...t.joints, ...overrides };
    return character;
  }
  setCamera(position, lookAt, fov) {
    if (position) this.camera.position = position;
    if (lookAt) this.camera.lookAt = lookAt;
    if (fov !== undefined) this.camera.fov = fov;
    return this.camera;
  }
  setLight(which, patch) {
    if (!this.lighting[which]) throw new Error(`Unknown light: ${which}`);
    this.lighting[which] = { ...this.lighting[which], ...patch };
    return this.lighting[which];
  }
  save(file) {
    const data = { format: 'physique-lab-scene-v1', camera: this.camera, lighting: this.lighting, characters: this.characters };
    fs.writeFileSync(file, JSON.stringify(data, null, 2));
    return file;
  }
  static load(file) {
    const data = JSON.parse(fs.readFileSync(file, 'utf8'));
    if (data.format !== 'physique-lab-scene-v1') throw new Error('Not a Physique Lab scene');
    const s = new StudioScene();
    s.camera = data.camera; s.lighting = data.lighting; s.characters = data.characters;
    return s;
  }
}

module.exports = { StudioScene, loadTemplates, findTemplate };
