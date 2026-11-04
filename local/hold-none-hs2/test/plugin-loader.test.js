'use strict';
const test = require('node:test');
const assert = require('node:assert');
const { PluginLoader } = require('../plugin-loader');

test('register, load order honours loadAfter, enable/disable', () => {
  const loader = new PluginLoader();
  loader.register({ id: 'b', loadAfter: ['a'] });
  loader.register({ id: 'a' });
  assert.deepEqual(loader.loadOrder(), ['a', 'b']);
  assert.equal(loader.enable('a').ok, true);
  assert.equal(loader.enable('a').already, true);
  assert.equal(loader.disable('a').ok, true);
  assert.equal(loader.enable('nope').ok, false);
});

test('a failing plugin hook does not stop other plugins (safe failure)', () => {
  const loader = new PluginLoader();
  const seen = [];
  loader.register({ id: 'bad', hooks: { onLoad: () => { throw new Error('boom'); } } });
  loader.register({ id: 'good', hooks: { onLoad: () => { seen.push('good'); return 1; } } });
  loader.enable('bad'); loader.enable('good');
  const results = loader.emit('onLoad', {});
  assert.deepEqual(seen, ['good']);
  assert.equal(results.find((r) => r.pluginId === 'bad').ok, false);
  assert.equal(loader.errors.length, 1);
});

test('duplicate registration is rejected', () => {
  const loader = new PluginLoader();
  loader.register({ id: 'x' });
  assert.throws(() => loader.register({ id: 'x' }), /already registered/);
});
