import assert from 'node:assert';
import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
const api = require('./laezel-biomechanics.js');
const sys = api.createSystem();
// 10 s at input 0.8, dt 0.016
let s0, s5, s10, pokeT = null;
for (let i = 0; i < 625; i++) { sys.step(0.8, 0.016); if (i === 0) s0 = sys.saturation; if (i === 312) s5 = sys.saturation; }
s10 = sys.saturation;
console.log('S t~0', s0.toFixed(4), 'S t~5s', s5.toFixed(4), 'S t~10s', s10.toFixed(4));
console.log('heat@10s', sys.heat.toFixed(3), 'bpm@10s', sys.heartBpm.toFixed(1), 'breath/min', sys.breathPerMin.toFixed(2));
console.log('engorgement', sys.engorgement.toFixed(4), 'fluidVol', sys.fluidVolume.toFixed(4), 'viscosity', sys.fluidViscosity, 'flow', sys.fluidFlow.toFixed(4));
console.log('wetness', JSON.stringify(sys.wetness));
console.log('pelvicPulse@10s', sys.pelvicPulse().toFixed(4), 'chestScale', sys.chestScale().toFixed(4), 'bellyScale', sys.bellyScale().toFixed(4), 'pelvicScale', sys.pelvicScale().toFixed(4));
console.log('organScales', JSON.stringify(sys.organScales()));
console.log('organs', api.organs.map(o => o.id + ':' + o.anchor + ':vol=' + o.volume_proxy.toFixed(5)).join(' | '));
// analytic steady state for input 0.8: S* = beta*I/(alpha+beta*I) = 0.4/0.5 = 0.8
assert(Math.abs(s10 - 0.8) < 0.05, 'S should approach 0.8');
assert(sys.heat > 37 && sys.heat < 40.5);
assert(sys.heartBpm >= 72 && sys.heartBpm <= 100);
assert(sys.wetness.roughness >= 0.02 && sys.wetness.roughness <= 0.6);
// poke decay: fresh system, impulse 1.0, measure time to <0.01
const p = api.createSystem(); p.poke();
let tt = 0; while (p.pokeImpulse >= 0.01 && tt < 20) { p.step(0, 0.016); tt += 0.016; }
pokeT = tt; console.log('poke decay to <0.01 (s):', pokeT.toFixed(2));
assert(pokeT > 2.5 && pokeT < 4.5, 'poke decay should be ~3.3 s');
// heart pulse peak exists over one beat
const h = api.createSystem(); let maxP = 0; for (let i = 0; i < 100; i++) { h.step(0, 0.01); maxP = Math.max(maxP, h.heartPulse(0)); }
console.log('heartPulse max over ~1 beat:', maxP.toFixed(3)); assert(maxP > 0.9);
// organ anchors all in verified bone list
const bones = ['chestUpper', 'chestLower', 'abdomenUpper', 'abdomenLower', 'pelvis'];
api.organs.forEach(o => assert(bones.includes(o.anchor), 'anchor ' + o.id));
assert(api.organs.length === 9);
console.log('ALL TESTS PASS');
