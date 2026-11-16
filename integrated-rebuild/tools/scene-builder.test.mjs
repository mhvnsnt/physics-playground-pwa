// Scene builder tests — STAGED ONLY. Run: node --test tools/scene-builder.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { copyFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { pathToFileURL } from 'node:url';

const HERE = new URL('.', import.meta.url).pathname;
const ROOT = join(HERE, '..');
const COPY = join(tmpdir(), 'scene-builder-under-test.mjs');
copyFileSync(join(ROOT, 'modules', 'scene-builder.js'), COPY);
const sb = await import(pathToFileURL(COPY).href);

function builder(over = {}) {
  return sb.createSceneBuilder({ characterId: 'qhala', stage: 'Awakened', ...over });
}

test('valid scene: unlocked act, owned toy not needed, Stop button present', () => {
  const r = sb.buildScene(builder(), { actId: 'hip-sway-pose', place: 'lake', face: 'lip-part', camera: 'front' });
  assert.equal(r.valid, true);
  assert.equal(r.scene.stopButton, true);
  assert.equal(r.scene.catalog, 'B4');
});

test('stage gate: an act she is not ready for is refused gently, with what would work', () => {
  const r = sb.buildScene(builder({ stage: 'Curious' }), { actId: 'peak-decay', place: 'lake' });
  assert.equal(r.valid, false);
  assert.equal(r.reason, 'stage-gate');
  assert.match(r.message, /Not yet/);
  assert.ok(r.suggestion, 'a refusal must teach what would work');
});

test('OWED acts are never offered and never required', () => {
  const b = builder({ stage: 'Insatiable' });
  for (const owed of sb.OWED_ACTS) {
    const r = sb.buildScene(b, { actId: owed, place: 'lake' });
    assert.equal(r.valid, false);
    assert.equal(r.reason, 'act-owed');
  }
  assert.ok(!sb.availableActs(b).includes('S1'));
});

test('mood/needs check: a tired character gets a different scene, not a blocked button', () => {
  const r = sb.buildScene(builder({ energy: 10 }), { actId: 'hip-sway-pose', place: 'lake' });
  assert.equal(r.valid, false);
  assert.equal(r.reason, 'low-needs');
  assert.equal(r.alternativeScene, 'rest-together');
  assert.match(r.message, /tired/);
});

test('character consistency: a shy character declines a forward pose before Frenzy, in character', () => {
  const shy = builder({ personality: { shy: 0.9, forward: 0.1, teasing: 0.2, serious: 0.8, warmup: 'slow' } });
  const r = sb.buildScene(shy, { actId: 'hip-sway-pose', place: 'lake', poseTone: 'forward' });
  assert.equal(r.valid, false);
  assert.equal(r.reason, 'out-of-character');
  assert.ok(r.suggestion);
  // The same character at Frenzy may take the forward pose.
  const shyLate = builder({ stage: 'Frenzy', personality: { shy: 0.9, forward: 0.1, teasing: 0.2, serious: 0.8, warmup: 'slow' } });
  assert.equal(sb.buildScene(shyLate, { actId: 'hip-sway-pose', place: 'lake', poseTone: 'forward' }).valid, true);
});

test('consent: the character can say no, and the no is real', () => {
  const r = sb.buildScene(builder(), { actId: 'hip-sway-pose', place: 'lake', consent: false });
  assert.equal(r.valid, false);
  assert.equal(r.reason, 'no-consent');
});

test('a toy that is not owned is a gate, not a power item', () => {
  const r = sb.buildScene(builder(), { actId: 'hip-sway-pose', place: 'lake', toyId: 'giant-toy-1' });
  assert.equal(r.valid, false);
  assert.equal(r.reason, 'toy-not-owned');
  const owned = builder({ toysOwned: ['giant-toy-1'] });
  assert.equal(sb.buildScene(owned, { actId: 'hip-sway-pose', place: 'lake', toyId: 'giant-toy-1' }).valid, true);
});

test('tongue acts are never offered to a character with no tongue bones (Jessy rule)', () => {
  const jessy = builder({ stage: 'Frenzy', hasTongue: false });
  assert.ok(!sb.availableActs(jessy).includes('tongue-out'));
  const r = sb.buildScene(jessy, { actId: 'tongue-out', place: 'beach' });
  assert.equal(r.valid, false);
  assert.equal(r.reason, 'no-tongue');
});

test('Studio: +0 before Awakened, presets from Awakened, one layer at a time, +2 on exit', () => {
  const early = builder({ stage: 'Curious' });
  assert.equal(sb.startStudio(early, 'preset-walk').reason, 'studio-before-awakened');
  const b = builder();
  const started = sb.startStudio(b, 'preset-sway');
  assert.equal(started.ok, true);
  // Layers must change in order: pose, then face, then light, then camera.
  assert.equal(sb.changeStudioLayer(started.session, 'face', 'lip-part').reason, 'layer-out-of-order');
  assert.equal(sb.changeStudioLayer(started.session, 'pose', 'hip-sway').ok, true);
  assert.equal(sb.changeStudioLayer(started.session, 'face', 'lip-part').ok, true);
  assert.equal(sb.changeStudioLayer(started.session, 'light', 'warm').ok, true);
  const last = sb.changeStudioLayer(started.session, 'camera', 'close-up');
  assert.equal(last.ok, true);
  assert.equal(last.done, true);
  const ended = sb.endStudioSession(b, started.session);
  assert.equal(ended.gain, 2);
  assert.equal(ended.memoryToken, 'a photo she liked');
});

test('available acts grow with stage: the sandbox starts earned, never full', () => {
  assert.deepEqual(sb.availableActs(builder({ stage: 'Unaware' })), []);
  const curious = sb.availableActs(builder({ stage: 'Curious' }));
  assert.ok(curious.includes('walk-together'));
  assert.ok(!curious.includes('hip-sway-pose'));
  const awakened = sb.availableActs(builder({ stage: 'Awakened' }));
  assert.ok(awakened.includes('hip-sway-pose'));
  assert.ok(!awakened.includes('peak-decay'));
});
