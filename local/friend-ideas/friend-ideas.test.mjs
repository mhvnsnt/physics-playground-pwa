import assert from 'node:assert';
import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
const autonomic = require('./autonomic.js');
const bulge = require('./volumetric-bulge.js');
const wetness = require('./wetness-material.js');
const audio = require('./procedural-exertion-audio.js');
const telemetry = require('./telemetry-graph.js');
const glb = require('./mobile-glb-import.js');

// Autonomic: rises with input, falls with rest, heat 37..40.5
{
  const m = autonomic.createMeter({ alpha: 0.1, beta: 0.5 });
  assert.strictEqual(m.saturation, 0);
  assert.strictEqual(m.heat, 37);
  for (let i = 0; i < 100; i++) m.step(1, 0.1);
  assert.ok(m.saturation > 0.5 && m.saturation <= 1, 'rises, got ' + m.saturation);
  const peak = m.saturation;
  for (let i = 0; i < 200; i++) m.step(0, 0.1);
  assert.ok(m.saturation < peak, 'decays on rest');
  const hot = autonomic.createMeter({ initial: 1 });
  assert.strictEqual(hot.heat, 40.5);
  const clamped = autonomic.createMeter({ initial: 5 });
  assert.strictEqual(clamped.saturation, 1);
}
// Bulge: falloff 1 at centre, 0 at/after radius, pulse tied to saturation
{
  assert.strictEqual(bulge.falloff(0, 10), 1);
  assert.strictEqual(bulge.falloff(10, 10), 0);
  assert.strictEqual(bulge.falloff(20, 10), 0);
  assert.strictEqual(bulge.falloff(5, 10), 0.5);
  assert.strictEqual(bulge.displace(0, 10, 1, 2, { time: 0, saturation: 0 }), 2);
  const p = bulge.displacedPoint([0, 0, 0], [0, 1, 0], 0.5);
  assert.deepStrictEqual(p, [0, 0.5, 0]);
}
// Wetness: cold/rest = base, hot + saturated = wet
{
  const rest = wetness.sheen(0, 37);
  assert.strictEqual(rest.roughness, 0.6);
  assert.strictEqual(rest.clearcoat, 0);
  const hot = wetness.sheen(1, 40);
  assert.strictEqual(hot.amount, 1);
  assert.ok(Math.abs(hot.roughness - 0.02) < 1e-9);
  assert.strictEqual(hot.clearcoat, 1);
}
// Audio: off by default, muted = 0, enabled follows formula
{
  assert.strictEqual(audio.gain(1, 1, {}), 0, 'off by default');
  assert.strictEqual(audio.gain(1, 1, { enabled: true, muted: true }), 0);
  assert.ok(Math.abs(audio.gain(1, 1, { enabled: true }) - 0.15) < 1e-9);
  assert.strictEqual(audio.pitch(90, 40, 0.5), 110);
  assert.strictEqual(audio.createNodes(null), null);
}
// Telemetry: series capped, points map 0->bottom, 1->top
{
  const s = telemetry.createSeries(3);
  s.push(0); s.push(0.5); s.push(1); s.push(0.25);
  assert.deepStrictEqual(s.points, [0.5, 1, 0.25]);
  assert.deepStrictEqual(telemetry.toPoints([0, 1], 100, 50), [[0, 50], [100, 0]]);
  assert.strictEqual(telemetry.draw(null, []), false);
}
// GLB: minimal synthetic GLB, Meshopt extension flagged, bad magic rejected
{
  const json = JSON.stringify({ asset: { version: '2.0' }, extensionsUsed: ['EXT_meshopt_compression'], animations: [{ name: 'a' }] });
  const jb = new TextEncoder().encode(json);
  const total = 12 + 8 + jb.length;
  const buf = new ArrayBuffer(total);
  const v = new DataView(buf);
  v.setUint8(0, 103); v.setUint8(1, 108); v.setUint8(2, 84); v.setUint8(3, 70); // glTF
  v.setUint32(4, 2, true); v.setUint32(8, total, true);
  v.setUint32(12, jb.length, true); v.setUint32(16, 0x4E4F534A, true);
  new Uint8Array(buf, 20).set(jb);
  const r = glb.inspectGLB(buf);
  assert.strictEqual(r.ok, true);
  assert.strictEqual(r.needsMeshopt, true);
  assert.strictEqual(r.needsDraco, false);
  assert.strictEqual(r.animationCount, 1);
  assert.strictEqual(glb.inspectGLB(new ArrayBuffer(4)).ok, false);
}
console.log('friend-ideas tests: ALL PASS');
