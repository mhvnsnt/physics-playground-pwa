// Tests for Extra-3 B. Run: node B-dialogue-chair.test.mjs
// Covers: Yarn parse + all three choices + if/else branch, and the
// chair find -> claim -> sit -> release pattern, including release
// on failure. Dialogue variables are mapped to clock-needs restore()
// by the HOST here (the test), exactly as B-life-sim-wiring.md says —
// the runner itself never edits needs.
import { readFileSync } from 'node:fs';
import assert from 'node:assert';
import { createRunner } from './B-dialogue-runner.js';
import { createChair, findFreeChair, claim, release, sitOnChair } from './B-smart-object-chair.js';
import { makePerson, restore } from '../finish-everything/life-sim/clock-needs.js';

const script = readFileSync(new URL('./B-dialogue.yarn', import.meta.url), 'utf8');
const seen = [];
const runner = createRunner(script, { onVariable: (n, v) => seen.push([n, v]) });
assert.deepStrictEqual(runner.nodes.sort(), ['EatTogether', 'End', 'RestTogether', 'Start', 'Talk']);

const start = runner.runNode('Start');
assert.strictEqual(start.lines.length, 1);
assert.strictEqual(start.lines[0].speaker, 'Aria');
assert.strictEqual(start.options.length, 3, 'Start must offer all three choices');
assert.deepStrictEqual(start.options.map((o) => o.target), ['Talk', 'EatTogether', 'RestTogether']);

const talk = runner.runNode('Talk');
assert.strictEqual(talk.variables.social, 80);
assert.deepStrictEqual(seen[0], ['social', 80]);

// Host mapping: a social dialogue gain restores the social need (clamped).
const person = makePerson('Test');
person.needs.social = 50;
restore(person, 'social', 15);
assert.strictEqual(person.needs.social, 65);

// Rest branch depends on $social: after Talk ($social=80) it takes the if-branch.
const restWarm = runner.runNode('RestTogether');
assert.match(restWarm.lines[0].text, /sitting here together/);
// Fresh runner ($social unset = 0) takes the else-branch.
const cold = createRunner(script);
const restQuiet = cold.runNode('RestTogether');
assert.match(restQuiet.lines[0].text, /Quiet time/);

const eat = runner.runNode('EatTogether');
assert.strictEqual(eat.variables.hunger, 85);
assert.throws(() => runner.runNode('Nope'), /unknown node/);

// --- Chair ---
const chairs = [createChair('chair-1'), createChair('chair-2')];
assert.strictEqual(findFreeChair(chairs).id, 'chair-1');
const sitter = makePerson('Sitter');
sitter.needs.hunger = 40;
const sat = sitOnChair(sitter, chairs, 'eat');
assert.strictEqual(sat.chair, 'chair-1');
assert.strictEqual(sitter.needs.hunger, 60, 'eat sit restores hunger 20 via restore()');
assert.strictEqual(chairs[0].claimedBy, null, 'chair released after successful sit');
assert.strictEqual(sitter.pose, 'standing');

// Claim conflict: second person cannot steal the first person's chair.
assert.strictEqual(claim(chairs[0], sitter), true);
assert.strictEqual(claim(chairs[0], makePerson('Other')), false);
assert.strictEqual(release(chairs[0], makePerson('Other')), false, 'non-owner cannot release');
assert.strictEqual(chairs[0].claimedBy, 'Sitter');
assert.strictEqual(release(chairs[0], sitter), true);
assert.strictEqual(release(chairs[0], sitter), true, 'double release is a safe no-op');

// Failure inside sit: chair is STILL released, error still surfaces.
assert.throws(
  () => sitOnChair(sitter, chairs, 'talk', { onSit: () => { throw new Error('animation failed'); } }),
  /animation failed/,
);
assert.strictEqual(chairs[0].claimedBy, null, 'chair released even when sit throws');
assert.strictEqual(sitter.pose, 'standing');
// Unknown activity also releases (error from inside try, finally runs).
assert.throws(() => sitOnChair(sitter, chairs, 'fly'), /unknown activity/);
assert.strictEqual(chairs[0].claimedBy, null);
// No free chair: clear error, nothing claimed.
chairs.forEach((c) => claim(c, sitter));
assert.throws(() => sitOnChair(makePerson('Late'), chairs, 'talk'), /no free chair/);

console.log('extra3 B: ALL TESTS PASSED — Yarn subset (3 choices, if/else), host needs mapping, chair claim/release incl. release-on-failure');
