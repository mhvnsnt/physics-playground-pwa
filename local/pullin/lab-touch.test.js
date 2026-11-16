// Node test for lab-touch.js — simulates pointer sequences with a fake
// clock and asserts which gestures ACTUALLY fired. No DOM, no browser.
// Run: node ~/workspace/pullin-1to6/lab-touch.test.js
'use strict';
var TouchGestures = require('./lab-touch.js').TouchGestures;
var assert = require('assert');
function run(events) {
  var out = [];
  var g = new TouchGestures({ emit: function (e) { out.push(e.type); } });
  events.forEach(function (ev) {
    if (ev[0] === 'down') g.down(ev[1], ev[2], ev[3], ev[4]);
    if (ev[0] === 'move') g.move(ev[1], ev[2], ev[3], ev[4]);
    if (ev[0] === 'up') g.up(ev[1], ev[2], ev[3], ev[4]);
    if (ev[0] === 'tick') g.tick(ev[1]);
  });
  return out;
}
// 1. Single tap: fires 'tap' only AFTER the 320 ms double-tap window.
assert.deepStrictEqual(run([['down', 1, 100, 100, 0], ['up', 1, 100, 100, 50], ['tick', 400]]), ['tap']);
console.log('PASS single tap fires after 320ms window');
// 2. Double tap: second tap inside 320 ms + 50 px cancels the pending tap.
assert.deepStrictEqual(run([
  ['down', 1, 100, 100, 0], ['up', 1, 100, 100, 50],
  ['down', 1, 102, 101, 200], ['up', 1, 102, 101, 250], ['tick', 600]
]), ['doubletap']);
console.log('PASS double tap cancels pending single tap');
// 3. Press-hold: held 500 ms without moving >12 px fires 'press'.
assert.deepStrictEqual(run([['down', 1, 100, 100, 0], ['tick', 600]]), ['press']);
console.log('PASS press-hold fires at 500ms');
// 4. Press cancelled by moving >12 px.
assert.deepStrictEqual(run([['down', 1, 100, 100, 0], ['move', 1, 130, 100, 100], ['tick', 600]]), ['drag']);
console.log('PASS press cancelled by movement, drag fires instead');
// 5. Pinch: two fingers moving apart emits pinch with scale > 1.
(function () {
  var scales = [];
  var g = new TouchGestures({ emit: function (e) { if (e.type === 'pinch') scales.push(e.scale); } });
  g.down(1, 100, 100, 0); g.down(2, 200, 100, 0); g.move(2, 250, 100, 50);
  assert.ok(scales.length >= 1 && scales[scales.length - 1] > 1, 'pinch scale ' + scales);
  console.log('PASS pinch scale', scales[scales.length - 1].toFixed(2));
})();
// 6. Swipe left: fast horizontal move >80 px in <600 ms.
assert.deepStrictEqual(run([['down', 1, 300, 100, 0], ['move', 1, 150, 102, 200], ['up', 1, 150, 102, 200]]), ['drag', 'swipeleft']);
console.log('PASS swipe left fires');
// 7. Jiggle handler mapping: tap -> poke, doubletap -> pokeAll, swipe -> nextLab.
(function () {
  var jiggleTouchHandler = require('./lab-touch.js').jiggleTouchHandler;
  var calls = [];
  var h = jiggleTouchHandler({
    poke: function () { calls.push('poke'); }, pokeAll: function () { calls.push('pokeAll'); },
    grab: function () { calls.push('grab'); }, releaseGrab: function () { calls.push('release'); },
    nextLab: function () { calls.push('nextLab'); }, prevLab: function () { calls.push('prevLab'); }
  });
  assert.strictEqual(h.onPointerDown(1), true, 'jiggle claims single-pointer');
  assert.strictEqual(h.onPointerDown(2), false, 'jiggle does NOT claim multi-pointer (OrbitControls owns it)');
  var g = h.gestures;
  g.down(1, 100, 100, 0); g.up(1, 100, 100, 50); g.tick(400);
  assert.deepStrictEqual(calls, ['poke']);
  console.log('PASS jiggle handler: tap -> poke, single-pointer claim only');
})();
console.log('ALL lab-touch tests passed');
