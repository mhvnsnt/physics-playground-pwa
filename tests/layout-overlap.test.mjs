// Overlap regression gate (2026-11-08, re-test #3 + 1920x998 measure).
// At 1920x998 the Live World v6 glass panels painted OVER the Lab
// sidebar's model list and picker, and the world bars collapsed or
// covered each other, so "People in this world" / "Switch to …"
// were unclickable. These tests pin the structural fix in place:
// the v6 root is an overlay over the whole Lab tab (not a box
// inside the 240 px sidebar), the landscape canvas takes the free
// width beside the sidebar, the dock is one sideways-scrolling row,
// and the right-anchored bars end at the canvas edge, not the
// sidebar. Text-level on purpose: the repo has no DOM harness.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';

const css = readFileSync('styles.css', 'utf8');
const v6 = readFileSync('lab/lab-menus-v6-world.js', 'utf8');

test('v6 root overlays the Lab tab, not the sidebar column', () => {
  assert.match(v6, /\.v6-root\{position:absolute;inset:0;/);
  assert.doesNotMatch(v6, /\.v6-root\{position:relative;width:100%;height:100%;/);
  assert.match(css, /#tab-lab\s*\{\s*position:\s*relative;\s*\}/);
});

test('landscape canvas fills the width beside the 240 px sidebar', () => {
  const landscape = css.split('@media (orientation: landscape)')[1];
  assert.ok(landscape, 'landscape block exists');
  assert.match(landscape, /#labWrap,\s*#viewerWrap\s*\{\s*flex:\s*1 1 auto;\s*min-height:\s*0;\s*\}/);
});

test('dock is one sideways-scrolling row, not a wrapping tower', () => {
  assert.match(v6, /\.v6-dock\{[^}]*flex-wrap:nowrap;[^}]*max-height:64px;[^}]*\}/);
  assert.match(v6, /\.v6-dock \.v6-btn,[^}]*\{width:auto;flex:0 0 auto\}/);
});

test('bar buttons are auto-width, not full-width rows', () => {
  assert.match(v6, /\.v6-switchbar \.v6-btn,[^}]*\{width:auto;flex:0 0 auto\}/);
  assert.match(v6, /\.v6-hud \.v6-btn,[^}]*\{width:auto;flex:0 0 auto\}/);
  assert.match(v6, /\.v6-minimap \.v6-btn,[^}]*\{width:auto;flex:0 0 auto\}/);
});

test('minimap sits above the switch bar, not on top of it', () => {
  assert.match(v6, /\.v6-minimap\{[^}]*bottom:88px;[^}]*\}/);
});

test('landscape right-anchored bars end at the canvas edge', () => {
  assert.match(v6, /@media \(orientation: landscape\)\{\.v6-hud,\.v6-switchbar\{right:252px\}\.v6-minimap,\.v6-digest\{right:252px\}\}/);
});
