import assert from 'node:assert/strict';
import { NEEDS, newNeeds, tickNeeds, urgency, pickBestAction, applyAction, mood,
  relationshipStatus, newRelationship, interact, eventsDue, scheduleAt, SCHEDULES } from '../src/needs.mjs';
import { stageForLust } from '../../shared/stages.mjs';
let pass = 0; const ok = (n, f) => { f(); pass++; console.log('PASS', n); };
// decay: hunger 100->0 in 8h
ok('hunger empties in 8h', () => { const n = tickNeeds(newNeeds({ hunger: 100 }), 8); assert.equal(Math.round(n.hunger), 0); });
ok('energy does not drop while sleeping', () => { const n = tickNeeds(newNeeds({ energy: 50 }), 4, { sleeping: true }); assert.equal(n.energy, 50); });
ok('bladder decays faster while eating', () => {
  const a = tickNeeds(newNeeds({ bladder: 100 }), 1), b = tickNeeds(newNeeds({ bladder: 100 }), 1, { eating: true });
  assert.ok(b.bladder < a.bladder);
});
ok('starving hunger outranks full fun (physiological spike)', () => {
  const needs = newNeeds({ hunger: 5, fun: 90 });
  const best = pickBestAction(needs, [
    { id: 'eat', need: 'hunger', gain: 40, distance: 2 },
    { id: 'dance', need: 'fun', gain: 40, distance: 0 },
  ]);
  assert.equal(best.id, 'eat');
});
ok('urgency is zero-ish when a physiological need is full', () => { assert.ok(urgency('hunger', 100) < 0.01); });
ok('applyAction clamps at 100 and applies side effects', () => {
  const n = applyAction(newNeeds({ hunger: 90, social: 50 }), { need: 'hunger', gain: 40, sideEffects: { social: 10 } });
  assert.equal(n.hunger, 100); assert.equal(n.social, 60);
});
ok('mood labels + collapse flag', () => {
  assert.equal(mood(newNeeds()).label, 'Happy');
  assert.equal(mood(newNeeds({ hunger: 0 })).collapsed, true);
  assert.equal(mood(newNeeds({ hunger: 10, bladder: 10, energy: 10, hygiene: 10, social: 10, fun: 10, comfort: 10, room: 10 })).label, 'Miserable');
});
ok('relationship status bands', () => {
  assert.equal(relationshipStatus(-80), 'Enemy'); assert.equal(relationshipStatus(0), 'Acquaintance');
  assert.equal(relationshipStatus(30), 'Friend'); assert.equal(relationshipStatus(90), 'Romantic');
  const r = interact(newRelationship(), 55, 3); assert.equal(r.status, 'Close Friend'); assert.equal(r.interactions, 1);
});
ok('daily events fire by hour+area, once per day', () => {
  assert.equal(eventsDue(1, 8, 'village').length, 1);
  assert.equal(eventsDue(1, 8, 'village', new Set(['1:morning-market'])).length, 0);
  assert.equal(eventsDue(1, 19, 'village').length, 0); // Friday only (day%7==5)
  assert.equal(eventsDue(5, 19, 'village').length, 1);
});
ok('schedules cover all 24h per character incl. overnight wrap', () => {
  for (const slug of Object.keys(SCHEDULES)) for (let h = 0; h < 24; h++) assert.ok(scheduleAt(slug, h), `${slug} hour ${h}`);
  assert.equal(scheduleAt('adri', 10).area, 'lake');
  assert.equal(scheduleAt('qhala', 2).activity, 'sleep');
});
ok('lust stage thresholds', () => { assert.equal(stageForLust(19), 'Unaware'); assert.equal(stageForLust(24), 'Curious'); assert.equal(stageForLust(95), 'Insatiable'); });
console.log(`\nLIFE-SIM: ${pass} tests passed`);
