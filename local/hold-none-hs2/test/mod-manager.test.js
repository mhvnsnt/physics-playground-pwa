'use strict';
const test = require('node:test');
const assert = require('node:assert');
const fs = require('fs');
const os = require('os');
const path = require('path');
const { ModManager, compareVersions } = require('../mod-manager');

function makeModsDir() {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'pl-mods-'));
  fs.mkdirSync(path.join(dir, 'outfit-a'));
  fs.writeFileSync(path.join(dir, 'outfit-a', 'manifest.json'), JSON.stringify(
    { id: 'outfit-a', name: 'Outfit A', version: '1.0.0', files: ['textures/top.png'] }));
  fs.writeFileSync(path.join(dir, 'outfit-b.zipmod.json'), JSON.stringify(
    { id: 'outfit-b', name: 'Outfit B', version: '2.0.0', files: ['textures/top.png'] }));
  fs.writeFileSync(path.join(dir, 'lonely.zipmod'), 'not a real zip, listed only');
  return dir;
}

test('scan lists folder and zipmod mods, flags manifest-less files', () => {
  const m = new ModManager(makeModsDir());
  const { mods, errors } = m.scan();
  assert.equal(mods.find((x) => x.id === 'outfit-a').kind, 'folder');
  assert.equal(mods.find((x) => x.id === 'outfit-b').kind, 'zipmod');
  assert.ok(errors.some((e) => e.includes('lonely.zipmod')));
});

test('conflict report names the shared overlay path and the winner', () => {
  const m = new ModManager(makeModsDir());
  const { mods } = m.scan();
  const conflicts = m.conflictReport(mods);
  const c = conflicts.find((x) => x.file === 'textures/top.png');
  assert.ok(c, 'expected a conflict on textures/top.png');
  assert.equal(c.winner, 'outfit-b');
});

test('update check only reports newer catalogue versions, never downloads', () => {
  const m = new ModManager(makeModsDir());
  const { mods } = m.scan();
  const updates = m.checkUpdates(mods, { 'outfit-a': '1.2.0', 'outfit-b': '2.0.0' });
  assert.deepEqual(updates.map((u) => u.id), ['outfit-a']);
  assert.ok(compareVersions('1.2.0', '1.0.0') > 0);
});

test('missing mods folder reports an error, not a crash', () => {
  const m = new ModManager(path.join(os.tmpdir(), 'pl-no-such-mods-dir-xyz'));
  assert.equal(m.scan().mods.length, 0);
  assert.equal(m.scan().errors.length, 1);
});
