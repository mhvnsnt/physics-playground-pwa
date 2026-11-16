// Tests for budget_check.mjs (+ quests/strings validation) — run: node --test budget_check.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, writeFileSync, unlinkSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';
import { checkInventory, slice1Report, BUDGETS } from './budget_check.mjs';

const HERE = dirname(fileURLToPath(import.meta.url));
const questsPath = join(HERE, 'quests.json');
const stringsPath = join(HERE, 'strings.en.json');

const INVENTORY = '/home/hatch/workspace/gameplay-build/stage/characters.json';

test('budgets: checker reads the measured inventory and reports honestly', () => {
  const r = checkInventory(INVENTORY);
  assert.equal(r.count, 52);
  assert.equal(r.totalMB, 745.9); // measured 2026-11-04, from characters.json
  assert.equal(r.overTarget, 24); // 24 of 52 GLBs are over the 8 MB target
  assert.equal(r.overCeiling, 16); // 16 of 52 are over the 15 MB hard ceiling
  assert.equal(r.passCount, 22);   // 22 pass all three checks (bytes + images + meshes)
  assert.equal(r.failCount, 30);   // 30 fail at least one check
  assert.ok(r.unchecked.length > 0, 'texture resolution must be reported unchecked, never passed');
});

test('budgets: favorites all fail the phone target today (measured, not guessed)', () => {
  const r = checkInventory(INVENTORY);
  const byName = (n) => r.rows.find((x) => x.name.toLowerCase().includes(n.toLowerCase()));
  // Measured bytes from characters.json (2026-11-04):
  assert.equal(byName('Adri').bytes, 85331312);
  assert.equal(byName('Qhala').bytes, 3531852);
  assert.equal(byName('Kiriko').bytes, 27063092);
  assert.equal(byName('Daldri').bytes, 31740268);
  assert.equal(byName('Melanie').bytes, 80391596);
  assert.equal(byName('Kasumi').images, 110); // 110 images — far over the 16-image budget
  assert.equal(byName('Qhala').pass, true);   // Qhala 3.5 MB passes the target
  assert.equal(byName('Adri').pass, false);   // Adri 85.3 MB fails target + ceiling
  assert.ok(byName('Adri').failures.some((f) => /ceiling/.test(f)));
});

test('budgets: slice-1 scene (Adri + Kiriko + Qhala) blows the 30 MB scene target', () => {
  const r = checkInventory(INVENTORY);
  const s = slice1Report(r, ['Adri', 'Kiriko', 'Qhala']);
  assert.equal(s.characters.length, 3);
  assert.ok(s.totalMB > s.sceneTargetMB, `slice-1 total ${s.totalMB}MB should exceed ${s.sceneTargetMB}MB target`);
  assert.equal(s.withinSceneTarget, false);
});

test('budgets: checker logic works on a synthetic inventory', () => {
  const tmp = '/tmp/island-budget-synth.json';
  writeFileSync(tmp, JSON.stringify({ characters: [
    { name: 'Tiny', bytes: 1_000_000, meshes: 2, images: 2, animations: 1 },
    { name: 'Huge', bytes: 50_000_000, meshes: 40, images: 30, animations: 0 },
  ] }));
  const r = checkInventory(tmp);
  assert.equal(r.passCount, 1);
  assert.equal(r.failCount, 1);
  assert.equal(r.rows[1].failures.length, 3); // bytes ceiling + images + meshes
  unlinkSync(tmp);
});

test('quests: format is valid, every textKey exists in strings.en.json, gates are known stages', () => {
  const quests = JSON.parse(readFileSync(questsPath, 'utf8'));
  const strings = JSON.parse(readFileSync(stringsPath, 'utf8'));
  const stages = ['Unaware', 'Curious', 'Awakened', 'Frenzy', 'Insatiable'];
  assert.equal(quests.quests.length, 4);
  const keys = new Set(Object.keys(strings.strings));
  const missing = [];
  const seenNodeIds = new Set();
  for (const q of quests.quests) {
    assert.ok(stages.includes(q.stageGate), `${q.id} bad stageGate`);
    assert.ok(keys.has(q.titleKey), `${q.id} titleKey ${q.titleKey} missing from strings`);
    for (const o of q.objectives) assert.ok(keys.has(o.descriptionKey), `${q.id} objective ${o.descriptionKey} missing`);
    for (const n of q.nodes) {
      assert.ok(!seenNodeIds.has(`${q.id}:${n.id}`), `duplicate node ${n.id}`);
      seenNodeIds.add(`${q.id}:${n.id}`);
      assert.ok(keys.has(n.textKey), `${q.id}/${n.id} textKey ${n.textKey} missing from strings`);
      assert.ok(stages.includes(n.stage), `${q.id}/${n.id} bad stage`);
      for (const c of n.choices ?? []) {
        assert.ok(keys.has(c.textKey), `${q.id}/${n.id} choice ${c.textKey} missing`);
        if (c.goto) assert.ok(q.nodes.some((m) => m.id === c.goto), `${q.id}/${n.id} goto ${c.goto} has no node`);
      }
    }
  }
  assert.equal(missing.length, 0);
});

test('strings: every key has text + context; placeholders are consistent', () => {
  const strings = JSON.parse(readFileSync(stringsPath, 'utf8'));
  assert.equal(strings.locale, 'en');
  for (const [k, v] of Object.entries(strings.strings)) {
    assert.ok(typeof v.text === 'string', `${k} has no text`);
    assert.ok(typeof v.context === 'string' && v.context.length > 0, `${k} has no translator context`);
    // Any {placeholder} in the text must be one of the documented ones.
    for (const ph of v.text.match(/\{[^}]+\}/g) ?? []) {
      assert.ok(['{name}', '{area}', '{count}'].includes(ph), `${k} uses undocumented placeholder ${ph}`);
    }
  }
  // The Unaware hint is empty by design (nothing is shown at Unaware).
  assert.equal(strings.strings.stage_unaware_hint.text, '');
});
