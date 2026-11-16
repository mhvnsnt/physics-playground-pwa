// Boot-pick regression gate (2026-11-08, re-test #4).
// Re-test #4 failed the same way as #3 (Pond picked in Models, Play
// played Adri) on a fresh tab with a cache-busted URL — and PR #53's
// "stale tab" diagnosis was wrong. The real bug: "Tap to start" (and
// "Go to the app") called autoLoadDefaultIntoViewer(defaultFavorite()),
// which calls setChainCharacter() -> remember() and OVERWRITES the
// shared pick key with the default (Adri) before Play ever runs. Play
// then faithfully reads the overwritten key, so the guard cannot
// catch it: expected='Adri' and the body IS Adri. The overwrite
// predates the Play fixes (it is in the parent of fix #1), so no
// build was ever immune. These tests pin the fix: the boot loads the
// STORED served pick and only falls back to the default when there
// is no stored served pick; and the build tag is visible in-world
// (v6 HUD) at the moment Play lands, so a re-test can prove the
// build on the same screen as the "Playing as …" verdict.
// Text-level on purpose: the repo has no DOM harness.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';

const menu = readFileSync('lab/lab-mainmenu-v2.js', 'utf8');
const v6 = readFileSync('lab/lab-menus-v6-world.js', 'utf8');

test('boot handlers load the boot pick, never the bare default', () => {
  assert.match(menu, /pl2-boot-start'\)\.onclick = function \(\) \{[\s\S]*?autoLoadDefaultIntoViewer\(bootPick\(\)\)/);
  assert.match(menu, /pl2-boot-app'\)\.onclick = function \(\) \{[\s\S]*?autoLoadDefaultIntoViewer\(bootPick\(\)\)/);
  assert.doesNotMatch(menu, /autoLoadDefaultIntoViewer\(defaultFavorite\(\)\)/);
});

test('boot-load retries retry the character that failed, not the default', () => {
  const fn = menu.split('function fallbackBootLoad(def, reason)')[1].split('\n  function cardHTML')[0];
  assert.ok(fn, 'fallbackBootLoad exists');
  assert.match(fn, /label: 'Retry', fn: function \(\) \{[\s\S]*?autoLoadDefaultIntoViewer\(def\)/);
  assert.match(fn, /label: 'Retry ' \+ def\.name, fn: function \(\) \{[\s\S]*?autoLoadDefaultIntoViewer\(def\)/);
  assert.doesNotMatch(fn, /autoLoadDefaultIntoViewer\(defaultFavorite\(\)\)/);
});

test('bootPick prefers the stored served pick, falls back to the default', () => {
  const fn = menu.split('function bootPick()')[1].split('\n  }')[0];
  assert.ok(fn, 'bootPick exists');
  assert.match(fn, /localStorage\.getItem\('physiqueLabSelectedCharacter'\)/);
  assert.match(fn, /favoriteForName\(stored\)/);
  assert.match(fn, /fav && fav\.servedName/);
  assert.match(fn, /return defaultFavorite\(\)/);
});

test('the chain mechanism is preserved: the boot pick still reaches the world entry', () => {
  assert.match(menu, /function autoLoadDefaultIntoViewer\(def\) \{[\s\S]*?setChainCharacter\(def\.name\)/);
  assert.match(menu, /function setChainCharacter\(name\) \{[\s\S]*?remember\(name\)/);
});

test('build tag bumped and stamped on boot, menu, and the in-world HUD', () => {
  assert.match(menu, /var BUILD_TAG = '2026-11-08-b';/);
  assert.match(menu, /pl2-screen-boot[\s\S]*?pl2-build\">Build ' \+ BUILD_TAG/);
  assert.match(menu, /pl2-screen-menu[\s\S]*?pl2-build\">Build ' \+ BUILD_TAG/);
  assert.match(v6, /id="v6HudBuild"/);
  assert.match(v6, /window\.PhysiqueLabBuild\) \? \('Build ' \+ window\.PhysiqueLabBuild\)/);
  assert.match(v6, /\.v6-build\{opacity:\.65;font-size:11px\}/);
});

test('default is still Adri when served, for the no-pick case', () => {
  const fn = menu.split('function defaultFavorite()')[1].split('\n  }')[0];
  assert.ok(fn, 'defaultFavorite exists');
  assert.match(fn, /FAVORITES\[i\]\.name === 'Adri'/);
  assert.match(fn, /favoriteIsServed\(adri\)/);
});
