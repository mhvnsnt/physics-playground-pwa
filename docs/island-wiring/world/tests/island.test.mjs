import assert from 'node:assert/strict';
import { AREAS, AREA_EDGES, neighbors, findRoute, WALK_SPEED, RUN_SPEED, seededRand,
  pickWanderTarget, stepToward, placeNPCs, SHOPS, shopOpen, QUEST_TRIGGERS,
  triggersAvailable, canFastTravel, VILLAGE_WALK_LINES, PROP_ROWS_Z } from '../src/island.mjs';
import { scheduleAt } from '../../life-sim/src/needs.mjs';
let pass = 0; const ok = (n, f) => { f(); pass++; console.log('PASS', n); };
ok('area graph is connected; village->caves shortest is direct 14, not via forest 17', () => {
  const r = findRoute('village', 'caves'); assert.deepEqual(r.path, ['village', 'caves']); assert.equal(r.minutes, 14);
  const r2 = findRoute('forest', 'beach'); assert.equal(r2.minutes, 16); // forest-village-beach 7+9
  assert.equal(findRoute('lake', 'lake').minutes, 0);
  for (const a of Object.keys(AREAS)) assert.ok(findRoute('village', a), a);
});
ok('run is 2x walk speed', () => { assert.equal(RUN_SPEED, WALK_SPEED * 2); });
ok('wander targets stay inside area bounds (seeded, 500 draws)', () => {
  const rand = seededRand(42);
  for (let i = 0; i < 500; i++) {
    const t = pickWanderTarget('forest', rand);
    assert.ok(t.x >= -48 && t.x <= -12 && t.z >= 2 && t.z <= 28);
  }
  const rand2 = seededRand(42);
  assert.deepEqual(pickWanderTarget('lake', rand2), pickWanderTarget('lake', seededRand(42)));
});
ok('stepToward moves at speed and reports arrival', () => {
  const s = stepToward({ x: 0, z: 0 }, { x: 3, z: 4 }, 2.5, 1); // dist 5, speed 2.5
  assert.ok(Math.abs(s.x - 1.5) < 1e-9 && Math.abs(s.z - 2) < 1e-9 && !s.arrived);
  assert.equal(stepToward({ x: 0, z: 0 }, { x: 0.01, z: 0 }, 5, 1).arrived, true);
});
ok('NPC placement follows schedules (adri at lake 10:00)', () => {
  const p = placeNPCs(10, scheduleAt);
  assert.equal(p.adri.area, 'lake'); assert.equal(p.kiriko.area, 'village'); assert.equal(p.qhala.area, 'lake');
  assert.equal(placeNPCs(2, scheduleAt).adri.activity, 'sleep');
});
ok('shops open only in open hours', () => {
  assert.equal(shopOpen(SHOPS[0], 10), true); assert.equal(shopOpen(SHOPS[0], 20), false);
  assert.equal(shopOpen(SHOPS[1], 9), false);
});
ok('quest triggers gate on met + flags + area', () => {
  assert.deepEqual(triggersAvailable({ area: 'village', met: [], flags: [] }), []);
  assert.equal(triggersAvailable({ area: 'village', met: ['adri'], flags: [] })[0].id, 'lost-crabs');
  assert.equal(triggersAvailable({ area: 'forest', met: ['kiriko'], flags: [] }).length, 0);
  assert.equal(triggersAvailable({ area: 'forest', met: ['kiriko'], flags: ['lost-crabs-done'] })[0].id, 'forest-herbs');
});
ok('fast travel blocked for locked areas with reason', () => {
  assert.equal(canFastTravel('village', {}).ok, true);
  const b = canFastTravel('beach', {}); assert.equal(b.ok, false); assert.match(b.reason, /Meet 3 residents/);
  assert.equal(canFastTravel('beach', { unlockedAreas: ['beach'] }).ok, true);
  assert.equal(canFastTravel('caves', {}).reason, 'Locked: Reach Awakened with any character');
});
ok('village layout matches integrated-rebuild coordinates', () => {
  assert.deepEqual(PROP_ROWS_Z, [3.5, -3.5]);
  assert.equal(VILLAGE_WALK_LINES.length, 5);
});
console.log(`\nWORLD: ${pass} tests passed`);
