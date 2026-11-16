'use strict';
/**
 * Physique Lab plugin loader — ORIGINAL code.
 * Pattern only, inspired by the *concept* of a BepInEx-style plugin framework:
 * register plugins, order them, turn them on/off, and keep one bad plugin
 * from breaking the whole app. No game code, no mod code copied.
 *
 * A plugin is a plain object:
 *   { id: 'my-plugin', name: 'My Plugin', version: '1.0.0',
 *     loadAfter: ['other-plugin'],   // optional ordering hints
 *     hooks: { onCharacterLoad: (ctx) => {...} },  // optional
 *     enable(ctx), disable(ctx) }     // optional lifecycle
 *
 * The loader never trusts a plugin: every call is wrapped so an error
 * is recorded in `errors` and the app keeps running (safe failure).
 */

function compareOrder(a, b, index) {
  // Stable sort: honour loadAfter hints first, then registration order.
  const aAfter = (a.loadAfter || []).includes(b.id);
  const bAfter = (b.loadAfter || []).includes(a.id);
  if (aAfter && !bAfter) return 1;
  if (bAfter && !aAfter) return -1;
  return index.get(a.id) - index.get(b.id);
}

class PluginLoader {
  constructor() {
    this.plugins = new Map(); // id -> plugin record
    this.enabled = new Set();
    this.errors = []; // { pluginId, hook, message }
    this._order = 0;
  }

  register(plugin) {
    if (!plugin || typeof plugin.id !== 'string' || !plugin.id) {
      throw new Error('Plugin must have a non-empty string id');
    }
    if (this.plugins.has(plugin.id)) {
      throw new Error(`Plugin already registered: ${plugin.id}`);
    }
    const record = { ...plugin, _seq: this._order++ };
    this.plugins.set(plugin.id, record);
    return record;
  }

  // Ordered list of registered plugin ids, honouring loadAfter hints.
  loadOrder() {
    const list = [...this.plugins.values()];
    const index = new Map(list.map((p) => [p.id, p._seq]));
    return list.sort((a, b) => compareOrder(a, b, index)).map((p) => p.id);
  }

  enable(id, ctx = {}) {
    const p = this.plugins.get(id);
    if (!p) return { ok: false, error: `Unknown plugin: ${id}` };
    if (this.enabled.has(id)) return { ok: true, already: true };
    try {
      if (typeof p.enable === 'function') p.enable(ctx);
      this.enabled.add(id);
      return { ok: true };
    } catch (err) {
      this.errors.push({ pluginId: id, hook: 'enable', message: String(err && err.message || err) });
      return { ok: false, error: String(err && err.message || err) };
    }
  }

  disable(id, ctx = {}) {
    const p = this.plugins.get(id);
    if (!p) return { ok: false, error: `Unknown plugin: ${id}` };
    if (!this.enabled.has(id)) return { ok: true, already: false };
    try {
      if (typeof p.disable === 'function') p.disable(ctx);
    } catch (err) {
      this.errors.push({ pluginId: id, hook: 'disable', message: String(err && err.message || err) });
      return { ok: false, error: String(err && err.message || err) };
    }
    this.enabled.delete(id);
    return { ok: true };
  }

  // Run one named hook on every enabled plugin, in load order.
  // A failing plugin is recorded and skipped — it never stops the rest.
  emit(hookName, ctx = {}) {
    const results = [];
    for (const id of this.loadOrder()) {
      if (!this.enabled.has(id)) continue;
      const p = this.plugins.get(id);
      const fn = p.hooks && p.hooks[hookName];
      if (typeof fn !== 'function') continue;
      try {
        results.push({ pluginId: id, ok: true, value: fn(ctx) });
      } catch (err) {
        const message = String(err && err.message || err);
        this.errors.push({ pluginId: id, hook: hookName, message });
        results.push({ pluginId: id, ok: false, error: message });
      }
    }
    return results;
  }

  list() {
    return this.loadOrder().map((id) => {
      const p = this.plugins.get(id);
      return { id, name: p.name || id, version: p.version || '0.0.0', enabled: this.enabled.has(id) };
    });
  }
}

module.exports = { PluginLoader };
