// BepInEx / KKAPI / Sideloader / KKManager PATTERNS, rebuilt as original
// code and built on (not duplicated from) hs2-modding/. Rules kept from
// hs2-modding/file-structure.md: base files are never overwritten, a mod
// without a manifest is listed but NOT loaded, a plugin that throws is
// disabled not fatal, no downloads from repack mirrors, ever.
'use strict';
function validateManifest(manifest) {
  if (!manifest || !manifest.id || !manifest.name || !manifest.version) return { ok: false, error: 'manifest needs id, name, version' };
  if (!Array.isArray(manifest.files)) return { ok: false, error: 'manifest needs files[]' };
  return { ok: true };
}
function orderPlugins(plugins) {
  // Topological order on loadAfter; a cycle is an error, not a silent guess.
  const byId = new Map(plugins.map((p) => [p.id, p])); const done = []; const visiting = new Set();
  function visit(p) {
    if (done.includes(p.id)) return;
    if (visiting.has(p.id)) throw new Error('plugin load cycle at ' + p.id);
    visiting.add(p.id);
    for (const dep of (p.loadAfter || [])) { if (byId.has(dep)) visit(byId.get(dep)); }
    visiting.delete(p.id); done.push(p.id);
  }
  for (const p of plugins) visit(p);
  return done;
}
function runPlugins(plugins, hook, arg) {
  const order = orderPlugins(plugins); const errors = []; const ran = [];
  for (const id of order) {
    const plugin = plugins.find((p) => p.id === id);
    try { if (plugin && typeof plugin[hook] === 'function') plugin[hook](arg); ran.push(id); }
    catch (e) { errors.push({ id, error: String(e && e.message || e) }); } // disabled, not fatal
  }
  return { ran, errors };
}
function scanMods(mods) {
  // mods: [{id, version, files[]}] plus optional zipmod sidecars. Overlays only.
  const report = { loaded: [], unknown: [], conflicts: [] }; const claimed = new Map();
  for (const mod of (mods || [])) {
    const v = validateManifest(mod);
    if (!v.ok) { report.unknown.push({ id: mod && mod.id, error: v.error }); continue; }
    report.loaded.push(mod.id);
    for (const f of mod.files) {
      if (claimed.has(f)) report.conflicts.push({ file: f, mods: [claimed.get(f), mod.id], winner: mod.id });
      else claimed.set(f, mod.id);
    }
  }
  return report;
}
function checkUpdates(scanned, catalogue) {
  // Reports only. Installing an update is a separate, user-confirmed step.
  return scanned.filter((m) => catalogue[m.id] && catalogue[m.id] !== m.version)
    .map((m) => ({ id: m.id, installed: m.version, available: catalogue[m.id] }));
}
module.exports = { validateManifest, orderPlugins, runPlugins, scanMods, checkUpdates };
