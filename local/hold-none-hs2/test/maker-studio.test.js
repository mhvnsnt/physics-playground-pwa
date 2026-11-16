'use strict';
const test = require('node:test');
const assert = require('node:assert');
const fs = require('fs');
const os = require('os');
const path = require('path');
const { loadSchema, createCharacter, applyClothing, toCard, fromCard } = require('../character-maker/maker');
const { StudioScene, loadTemplates } = require('../studio/studio');

test('maker: defaults applied, out-of-range sliders clamped and reported', () => {
  const schema = loadSchema();
  const c = createCharacter(schema, { sliders: { build: 999, hips: -5 } });
  assert.equal(c.sliders.build, 100);
  assert.equal(c.sliders.hips, 0);
  assert.equal(c.sliders.height, 50); // schema default, untouched
  assert.equal(c.clamped.length, 2);
});

test('maker: locked clothing rejected, base and unlocked clothing allowed, cross-combine works', () => {
  const schema = loadSchema();
  const catalogue = {
    'base-top': { slot: 'top', base: true },
    'fancy-top': { slot: 'top', base: false },
    'fancy-bottom': { slot: 'bottom', base: false },
  };
  const char = { unlockedItems: ['fancy-bottom'] };
  const { clothing, rejected } = applyClothing(schema, char, { top: 'fancy-top', bottom: 'fancy-bottom' }, catalogue);
  assert.equal(clothing.bottom, 'fancy-bottom');
  assert.equal(clothing.top, undefined);
  assert.equal(rejected[0].reason, 'locked — not unlocked for this character');
});

test('maker: Physique Lab card round-trips, non-Lab cards rejected', () => {
  const card = toCard({ name: 'Test', sliders: { build: 60 }, clothing: { top: 'base-top' }, unlockedItems: [] });
  assert.equal(card.cardVersion, 'physique-lab-card-v1');
  assert.equal(fromCard(card).name, 'Test');
  assert.throws(() => fromCard({ cardVersion: 'hs2-card' }), /Not a Physique Lab card/);
});

test('studio: pose template + part override, camera/light, scene save/load round-trip', () => {
  const templates = loadTemplates();
  const scene = new StudioScene();
  const c = scene.addCharacter('Test');
  scene.applyPose(c, templates, 'Sitting', { leftArm: 45 });
  assert.equal(c.joints.leftLeg, 90);
  assert.equal(c.joints.leftArm, 45); // override wins over template
  scene.setCamera([1, 1.5, 2], [0, 1, 0], 45);
  assert.throws(() => scene.setLight('nope', {}), /Unknown light/);
  const file = path.join(fs.mkdtempSync(path.join(os.tmpdir(), 'pl-scene-')), 'scene.json');
  scene.save(file);
  const loaded = StudioScene.load(file);
  assert.equal(loaded.characters[0].pose, 'Sitting');
  assert.equal(loaded.camera.fov, 45);
  assert.throws(() => StudioScene.load(file.replace('scene.json', 'x.json')), /ENOENT/);
});
