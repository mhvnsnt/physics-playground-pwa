/* Gameplay build tests — Node, no browser needed. Each test proves a
 * staged behaviour in code; headed live proof is a separate step
 * (stage/headed/PROCEDURE.md, NOT-PROVEN-LIVE from this job). */
const assert = require('assert');
const Touch = require('../lab/gameplay-touch.js');
const Haptics = require('../lab/gameplay-haptics.js');
const Pushout = require('../lab/gameplay-pushout.js');
const Switch = require('../lab/gameplay-switch.js');
const Phys = require('../lab/gameplay-physics.js');
const Preview = require('../lab/gameplay-preview.js');
const Save = require('../lab/gameplay-save.js');
const Senses = require('../lab/gameplay-senses.js');
const World = require('../lab/gameplay-world.js');
const Blend = require('../lab/gameplay-blend.js');
let n = 0; const ok = (c, msg) => { assert(c, msg); n++; console.log('PASS:', msg); };

// Touch (research thresholds)
ok(Touch.classifyPress({x:0,y:0,t:0},{x:3,y:4,t:100},true) === 'poke', 'tap+hit = poke');
ok(Touch.classifyPress({x:0,y:0,t:0},{x:3,y:4,t:100},false) === 'none', 'tap without hit = none (no whole-scene raycast)');
ok(Touch.classifyPress({x:0,y:0,t:0},{x:0,y:50,t:200},true) === 'orbit', 'drag = orbit');
ok(Touch.classifyPress({x:0,y:0,t:0},{x:3,y:4,t:900},true) === 'none', 'slow press is not a tap');
ok(Touch.pinchScale([{x:0,y:0},{x:100,y:0}],[{x:0,y:0},{x:200,y:0}]) === 2, 'pinch 2x = zoom in');
ok(Touch.isDoubleTap(1000, 1200) === true && Touch.isDoubleTap(1000, 1500) === false, 'double-tap window 300 ms');
ok(Touch.frameDistance(1, 50) > 2, 'frame distance from bounding sphere');

// Haptics
let buzzed = []; const h = Haptics.createHaptics({ vibrate: (p) => buzzed.push(p) });
ok(h.isSupported() === true, 'haptics supported with injected vibrate');
ok(h.fire('poke').fired && buzzed[0][0] === 15, 'poke fires 15 ms');
h.setEnabled(false); ok(h.fire('poke').reason === 'off' && buzzed.length === 1, 'off switch silences poke');
h.setEnabled(true); const h2 = Haptics.createHaptics({ vibrate: null });
ok(h2.fire('poke').reason === 'unsupported', 'unsupported device = silent no-op, never fake buzz');
ok(h2.fire('bogus').reason === 'unknown-event', 'unknown haptic event rejected');

// Push-out (named buildings, from gap-fill geometry)
for (const [pos, name] of [[{x:-8,y:-5},'House 1'],[{x:8,y:-5},'Cafe'],[{x:0,y:10},'Concert Stage'],[{x:0,y:-10},'Boxing Ring']]) {
  const r = Pushout.movePlayer({x:0,y:0}, pos.x, pos.y);
  // movePlayer adds delta; instead test resolve directly for centre-inside:
  const hit = Pushout.resolveBuildingCollision(pos);
  ok(hit && hit.building.name === name, `centre-inside ${name} pushed out, named`);
}
ok(Pushout.movePlayer({x:0,y:0}, 1, 1).pushed === false, 'free-space move not pushed');
ok(Pushout.movePlayer({x:-13,y:-5}, 2, 0).building === 'House 1', 'walk into House 1 ends outside it, named');

// Neighbour switch
const sw = Switch.createSwitchState('Adri', ['Adri', 'Kiriko', 'Qhala']);
ok(sw.switchLabel() === 'Playing as Adri', 'switch label starts with player');
ok(sw.tapNeighbour('Kiriko') === 'Kiriko' && sw.switchLabel().includes('Switch to Kiriko'), 'tap sets switch target');
const rec = sw.switchToCharacter('Kiriko', 1000);
ok(rec && rec.from === 'Adri' && rec.to === 'Kiriko' && rec.blendMs === 900, 'switch runs 900 ms blend, records lastSwitch');
ok(sw.getPlayer() === 'Kiriko', 'player actually changes after switch');
ok(Switch.easeInOutCubic(0) === 0 && Switch.easeInOutCubic(1) === 1 && Switch.easeInOutCubic(0.5) === 0.5, 'easeInOutCubic endpoints + midpoint');
ok(sw.switchToCharacter('Adri', 2000) && sw.getPlayer() === 'Adri', 'switch back works');
ok(sw.switchToCharacter('Nobody', 3000) === null, 'unknown character cannot be switched to');

// Physics: XPBD spring settles ~1 s with overshoot, dent ramps, sum
const spring = Phys.createSpring(13, 0.3, 0);
let max = 0, settled = null;
for (let t = 0; t < 2; t += 1 / 60) { const v = spring.step(1, 1 / 60); if (v > max) max = v; if (settled === null && Math.abs(v - 1) < 0.02 && t > 0.5) settled = t; }
ok(max > 1 && max <= 1.4, 'spring overshoots once, small (zeta 0.3)');
ok(settled !== null && settled <= 1.5, 'spring settles in about a second');
ok(Phys.pokeDent(0.05) > 0 && Phys.pokeDent(0.05) < 1, 'dent ramps in 0.12-0.18 s');
ok(Phys.pokeDent(0.3) === 1, 'dent full during 0.5 s press');
ok(Phys.surfaceOffset(0.4, 0.1) === 0.5, 'dent + jiggle summed, kept separate');
ok(Phys.BELLY_CAPS.dentCm[0] === 4 && Phys.BELLY_CAPS.overshootCm === 1, 'belly caps from research');

// Preview: one scene, group swaps, Play keeps model
const pv = Preview.createPreview(['Adri', 'Kiriko']);
ok(pv.select('Adri').sceneBuilds === 1, 'first selection builds the scene once');
ok(pv.select('Kiriko').groupSwaps === 1 && pv.getSceneBuilds() === 1, 'later selections swap the group only');
ok(pv.select('Nobody').ok === false, 'unknown model rejected');
const play = pv.play(); ok(play.ok && play.model === 'Kiriko' && play.sameModel === true && play.blendS >= 0.25 && play.blendS <= 0.5, 'Play keeps same model, 0.25-0.5 s blend');

// Save: 3 slots, version, quarantine
const sv = Save.createSaveStore();
ok(sv.save(1, { model: 'Adri' }, { pos: [0, 0] }).ok, 'save slot 1');
ok(sv.load(1).body.pos[0] === 0, 'load restores body');
ok(sv.save(4, {}, {}).ok === false, 'slot 4 rejected (only 3 slots)');
ok(sv.load(2).reason === 'empty', 'empty slot loads as empty, not corrupt');
const sv2 = Save.createSaveStore({ 1: { version: 99 } }, { 1: { x: 1 } });
ok(sv2.load(1).reason === 'corrupt-quarantined' && sv2.getQuarantined()[0] === 1, 'corrupt slot quarantined, never loaded');

// Senses: parallax clamped, off, permission
const px = Senses.createParallax({ granted: true });
ok(px.tilt(0, 20).x === 8 && px.tilt(30, 0).y === 8, 'parallax clamped to +/-8 deg');
px.setEnabled(false); ok(px.tilt(0, 20).x === 0, 'parallax off switch silences it');
const px2 = Senses.createParallax({ granted: false });
ok(px2.tilt(0, 5).x === 0, 'no permission = no parallax (silent no-op)');

// World: lots, smart slots, interactables, placement, props
// Lots must match the live v6 WORLD_LOTS exactly (ids in order) — the world
// has grown past the 7 lots this check was written against (now 12), so the
// source of truth is lab-menus-v6-world.js, not a hardcoded count.
const v6src = require('fs').readFileSync(require('path').join(__dirname, '..', 'lab', 'lab-menus-v6-world.js'), 'utf8');
const v6ids = [...v6src.match(/WORLD_LOTS = \[([\s\S]*?)\];/)[1].matchAll(/id:\s*'([^']+)'/g)].map((m) => m[1]);
ok(JSON.stringify(World.LOTS.map((l) => l.id)) === JSON.stringify(v6ids) && World.LOTS[0].id === 'town-square', 'lots match live v6 WORLD_LOTS ids, in order');
const slots = World.SMART_SLOTS();
ok(World.claimSlot(slots, 'cafe-counter', 'Adri').ok, 'smart slot claim works');
ok(World.claimSlot(slots, 'cafe-counter', 'Kiriko').reason === 'full', 'smart slot capacity enforced');
ok(World.releaseSlot(slots, 'cafe-counter', 'Adri').ok && World.claimSlot(slots, 'cafe-counter', 'Kiriko').ok, 'released slot can be reclaimed');
const inter = World.createInteractables();
ok(inter.focused({ x: 48, z: -36 }).id === 'cafe-counter-use', 'interactable focused within radius');
ok(inter.focused({ x: 0, z: 0 }) === null, 'no interactable focused far away');
ok(inter.interact(inter.focused({ x: 48, z: -36 }), 'Adri').event === 'OnInteract', 'OnInteract event fires on use');
const blds = [{ minX: -12, maxX: -8, minY: -7, maxY: -3, name: 'House 1' }];
ok(World.validatePlacement({ x: -10, y: -5 }, blds, []).reason === 'inside-building', 'placement inside building rejected');
ok(World.validatePlacement({ x: 0, y: 0 }, blds, []).ok, 'placement in open town accepted');
ok(World.validatePlacement({ x: 20, y: 0 }, blds, []).reason === 'out-of-bounds', 'placement out of bounds rejected');
const prop = World.createProp('toy-1', { x: 0, y: 0, z: 1 });
prop.grab(); prop.holdAt({ x: 1, y: 1, z: 1 }); ok(prop.getPos().x === 1, 'grabbed prop follows hand');
prop.release({ x: 0, y: 0, z: 0 }); for (let i = 0; i < 120; i++) prop.step(1 / 60);
ok(prop.getState() === 'rest' && prop.getPos().z === 0, 'released prop falls and rests on ground');

// Blend: state machine, crossfade, additive gesture, speed space
const bl = Blend.createBlender('adri_idle');
ok(bl.getState() === 'idle', 'blend starts idle');
const tr = bl.transition('walk', 'adri_walk'); ok(tr.ok && tr.blendDur === 0.25, 'idle->walk crossfade 0.25 s');
ok(bl.step(0.1) < 1 && bl.isBlending(), 'blend progresses, still blending');
ok(bl.step(0.2) === 1 && !bl.isBlending(), 'blend completes');
ok(bl.setGesture('wave').gesture === 'wave' && bl.getState() === 'walk', 'additive gesture layers over base, does not replace it');
ok(bl.speedState(0) === 'idle' && bl.speedState(0.9) === 'walk', 'speed blend space: 0 idle, 0.9 walk');
ok(bl.transition('fly', null).ok === false, 'invalid blend state rejected');

console.log(`\n${n} passed, 0 failed`);
