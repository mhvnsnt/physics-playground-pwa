'use strict';
/**
 * Physique Lab mod manager — ORIGINAL code.
 * Pattern only, inspired by the *concept* of a Sideloader / KKManager-style
 * workflow: scan a mods folder, list what is there, spot conflicts, and
 * report when a newer version exists. It never downloads anything and
 * never touches a repack mirror. Downloads are out of scope by design.
 *
 * Layout it understands (see file-structure.md):
 *   mods/<mod-folder>/manifest.json   — folder mod
 *   mods/<mod-name>.zipmod.json       — sidecar manifest for a zip file
 *     (the .zip itself is only listed, never unpacked or executed here)
 *
 * A manifest is: { id, name, version, files: [relative paths it overlays],
 *   requires: [plugin ids], conflictsWith: [mod ids] }
 * Overlay rule: base files are never overwritten. Later mods in load order
 * win for the same overlay path, and every such overlap is reported.
 */
const fs = require('fs');
const path = require('path');

function parseVersion(v) {
  return String(v || '0.0.0').split('.').map((n) => parseInt(n, 10) || 0);
}
function compareVersions(a, b) {
  const pa = parseVersion(a); const pb = parseVersion(b);
  for (let i = 0; i < Math.max(pa.length, pb.length); i++) {
    const d = (pa[i] || 0) - (pb[i] || 0);
    if (d !== 0) return d;
  }
  return 0;
}
function readJsonSafe(file) {
  try { return JSON.parse(fs.readFileSync(file, 'utf8')); } catch { return null; }
}

class ModManager {
  constructor(modsDir) { this.modsDir = modsDir; }

  // Scan the mods folder. Returns { mods, errors }.
  scan() {
    const mods = []; const errors = [];
    if (!fs.existsSync(this.modsDir)) return { mods, errors: [`Mods folder not found: ${this.modsDir}`] };
    for (const entry of fs.readdirSync(this.modsDir, { withFileTypes: true })) {
      const full = path.join(this.modsDir, entry.name);
      let manifest = null; let kind = null;
      if (entry.isDirectory()) {
        manifest = readJsonSafe(path.join(full, 'manifest.json'));
        kind = 'folder';
      } else if (entry.name.endsWith('.zipmod.json')) {
        manifest = readJsonSafe(full);
        kind = 'zipmod';
      } else if (entry.name.endsWith('.zip') || entry.name.endsWith('.zipmod')) {
        // Listed, but without a sidecar manifest we cannot trust its contents.
        errors.push(`No manifest for ${entry.name} — listed as unknown, not loaded`);
        mods.push({ id: entry.name, name: entry.name, version: '0.0.0', kind: 'unknown', files: [], requires: [], conflictsWith: [], enabled: false });
        continue;
      } else { continue; }
      if (!manifest || !manifest.id) {
        errors.push(`Invalid or missing manifest in ${entry.name} — skipped`);
        continue;
      }
      mods.push({
        id: manifest.id, name: manifest.name || manifest.id,
        version: manifest.version || '0.0.0', kind,
        files: Array.isArray(manifest.files) ? manifest.files : [],
        requires: Array.isArray(manifest.requires) ? manifest.requires : [],
        conflictsWith: Array.isArray(manifest.conflictsWith) ? manifest.conflictsWith : [],
        enabled: manifest.enabled !== false,
      });
    }
    mods.sort((a, b) => a.id.localeCompare(b.id));
    return { mods, errors };
  }

  // Every overlay path claimed by more than one enabled mod.
  conflictReport(mods) {
    const byPath = new Map();
    for (const m of mods.filter((x) => x.enabled)) {
      for (const f of m.files) {
        if (!byPath.has(f)) byPath.set(f, []);
        byPath.get(f).push(m.id);
      }
    }
    const conflicts = [];
    for (const [file, owners] of byPath) {
      if (owners.length > 1) conflicts.push({ file, mods: owners, winner: owners[owners.length - 1] });
    }
    // Declared mod-vs-mod conflicts.
    const ids = new Set(mods.map((m) => m.id));
    for (const m of mods) {
      for (const other of (m.conflictsWith || [])) {
        if (ids.has(other)) conflicts.push({ file: null, mods: [m.id, other], winner: null, declared: true });
      }
    }
    return conflicts;
  }

  // Compare installed versions against a caller-supplied catalogue.
  // `catalogue` is { modId: latestVersion }. No network, no download.
  checkUpdates(mods, catalogue = {}) {
    return mods
      .filter((m) => m.kind !== 'unknown' && m.enabled !== false && catalogue[m.id] && compareVersions(catalogue[m.id], m.version) > 0)
      .map((m) => ({ id: m.id, installed: m.version, latest: catalogue[m.id], action: 'update available — download is a separate, user-confirmed step' }));
  }
}

module.exports = { ModManager, compareVersions };
