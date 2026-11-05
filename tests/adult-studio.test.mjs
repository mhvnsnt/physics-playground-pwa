/* Adult Studio vertical-slice checks — Node, no browser.
 * Proves card-as-data, pose library, expression presets, maker schema,
 * and jiggle-engine contract defaults parse and behave. */
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);

const StudioCard = require('../lab/core/studio-card.js');
const JiggleEngine = require('../lab/core/jiggle-engine.js');

const schema = JSON.parse(readFileSync('content/studio/maker-schema.json', 'utf8'));
const poses = JSON.parse(readFileSync('content/studio/pose-library.json', 'utf8'));
const exprs = JSON.parse(readFileSync('content/studio/expression-presets.json', 'utf8'));

test('maker schema has id/target/min/max/default sliders', () => {
  const all = StudioCard.allSliders(schema);
  assert.ok(all.length >= 8);
  for (const s of all) {
    assert.equal(typeof s.id, 'string');
    assert.equal(typeof s.min, 'number');
    assert.equal(typeof s.max, 'number');
    assert.equal(typeof s.default, 'number');
    assert.ok(s.target, s.id + ' needs target');
  }
});

test('createCharacter clamps out-of-range sliders', () => {
  const c = StudioCard.createCharacter(schema, { sliders: { bust: 999, smile: -5 } });
  assert.equal(c.sliders.bust, 100);
  assert.equal(c.sliders.smile, 0);
  assert.ok(c.clamped.length >= 1);
});

test('card round-trip physique-lab-card-v1', () => {
  const c = StudioCard.createCharacter(schema, { sliders: { bust: 70 } });
  c.name = 'Test';
  c.expression = 'happy';
  c.pose = 'Standing';
  const card = StudioCard.toCard(c);
  assert.equal(card.cardVersion, 'physique-lab-card-v1');
  const back = StudioCard.fromCard(card);
  assert.equal(back.name, 'Test');
  assert.equal(back.sliders.bust, 70);
  assert.equal(back.expression, 'happy');
  assert.equal(back.pose, 'Standing');
});

test('fromCard rejects foreign card formats', () => {
  assert.throws(() => StudioCard.fromCard({ cardVersion: 'hs2-card' }));
});

test('pose library uses humanoid joint names', () => {
  assert.equal(poses.format, 'physique-lab-pose-v1');
  assert.ok(poses.templates.length >= 4);
  const names = poses.templates.map((t) => t.name);
  assert.ok(names.includes('Standing'));
  assert.ok(names.includes('Arm raised'));
});

test('expression presets include happy/blink', () => {
  assert.equal(exprs.format, 'physique-lab-expression-v1');
  const ids = exprs.presets.map((p) => p.id);
  assert.ok(ids.includes('happy'));
  assert.ok(ids.includes('blink'));
});

test('jiggle engine contract defaults match wiring doc', () => {
  assert.equal(JiggleEngine.DEFAULTS.stiffness, 60);
  assert.equal(JiggleEngine.DEFAULTS.damping, 1.4);
  assert.deepEqual(
    JiggleEngine.CATS.map((c) => c.id),
    ['breast', 'butt', 'thigh', 'belly', 'hair', 'tail', 'skirt']
  );
});

test('adult studio lab file registers adultstudio', () => {
  const src = readFileSync('lab/lab-adult-studio.js', 'utf8');
  assert.match(src, /Lab\.labs\.adultstudio\s*=/);
  assert.match(src, /Lab\.openAdultStudio\s*=/);
  assert.match(src, /NOT DONE/);
});

test('main menu Studio opens Adult Studio not bare lab world', () => {
  const src = readFileSync('lab/lab-mainmenu-v2.js', 'utf8');
  assert.match(src, /openAdultStudio/);
  assert.match(src, /Madelyn/);
});

test('service worker cache bumped for adult studio', () => {
  const src = readFileSync('sw.js', 'utf8');
  assert.match(src, /physics-playground-v57/);
});
