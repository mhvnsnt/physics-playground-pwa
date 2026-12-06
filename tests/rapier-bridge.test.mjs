// Rapier bridge backends (2026-12-05): native default unchanged, and
// the rapier backend drives a real Rapier-shaped world when the lazy
// loader supplies one. The loader/world here are test doubles with the
// exact Rapier API surface the bridge calls (World + applyImpulse) —
// the vendored engine itself is exercised by the Astra verification.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);

let world = null;
class FakeWorld {
  constructor(gravity) { this.gravity = gravity; this.steps = 0; world = this; }
  step() { this.steps++; }
}
globalThis.RAPIER = { World: FakeWorld };
globalThis.RapierLoader = { load: () => Promise.resolve(globalThis.RAPIER), ready: () => true };

const { rapierBridge } = require('../lab/lab-rapier-bridge.js');

test('bridge starts OFF and on the native backend', () => {
  assert.equal(rapierBridge.enabled, false);
  assert.equal(rapierBridge.getBackend(), 'native');
  assert.equal(rapierBridge.poke({ y: 1 }), false, 'off means no poke');
});

test('rapier backend: poke applies impulse to registered bodies and steps the world', async () => {
  rapierBridge.setEnabled(true);
  assert.equal(rapierBridge.setBackend('rapier'), 'rapier');
  // World creation is async (lazy loader); first poke reports not-ready.
  assert.equal(rapierBridge.poke({ y: 1 }), false);
  await new Promise(r => setTimeout(r, 10));
  const st = rapierBridge.status();
  assert.equal(st.worldReady, true, 'world created from the loader');
  assert.equal(st.rapierReady, true);

  const hits = [];
  rapierBridge.registerBody({ applyImpulse: (v) => hits.push(v) });
  assert.equal(rapierBridge.poke({ x: 0.1, y: 0.5, z: 0 }), true);
  assert.equal(hits.length, 1);
  assert.equal(hits[0].y, 0.5);
  assert.ok(world.steps >= 1, 'world stepped after the poke');
  rapierBridge.clearBodies();
  assert.equal(rapierBridge.poke({ y: 1 }), false, 'no bodies, no poke');
});

test('bad backend names are ignored', () => {
  assert.equal(rapierBridge.setBackend('bullet'), 'rapier', 'unchanged');
  assert.equal(rapierBridge.setBackend('native'), 'native');
});
