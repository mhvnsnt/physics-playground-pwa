// Syntax + data integrity gate for the no-build PWA.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync, statSync } from 'node:fs';
import { join } from 'node:path';

function walk(dir, out = []) {
  for (const f of readdirSync(dir)) {
    if (['node_modules', '.git', 'vendor', 'examples'].includes(f)) continue;
    const p = join(dir, f);
    if (statSync(p).isDirectory()) walk(p, out); else out.push(p);
  }
  return out;
}
const files = walk('.');

for (const f of files.filter(f => f.endsWith('.js') && !f.startsWith('tests'))) {
  test(`parses: ${f}`, () => {
    // Shebang is valid in a node script (node --check and vm accept it)
    // but `new Function` does not — strip it before the parse check.
    const src = readFileSync(f, 'utf8').replace(/^#!.*\n/, '');
    if (/^\s*(import|export)\s/m.test(src)) return; // ES module: checked by node --check in CI
    assert.doesNotThrow(() => new Function(src));
  });
}
for (const f of files.filter(f => f.endsWith('.json'))) {
  test(`valid JSON: ${f}`, () => assert.doesNotThrow(() => JSON.parse(readFileSync(f, 'utf8'))));
}
test('manifest has required PWA fields', () => {
  const m = JSON.parse(readFileSync('manifest.json', 'utf8'));
  for (const k of ['name', 'start_url', 'icons']) assert.ok(m[k], k);
});
test('index.html references existing local scripts', () => {
  const html = readFileSync('index.html', 'utf8');
  for (const [, src] of html.matchAll(/<script[^>]+src="([^"]+)"/g)) {
    if (/^https?:/.test(src)) continue;
    assert.ok(statSync(src.split('?')[0]).isFile(), src);
  }
});
