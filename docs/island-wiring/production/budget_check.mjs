// budget_check.mjs — validate performance budgets against the MEASURED GLB
// inventory (island game, Group 2 / production).
// Budgets are phone-first targets from the glTF/KTX2/meshopt research
// (see RESEARCH.md §3): a few MB per model, textures <= 2048, tens of
// thousands of triangles per hero, draw calls in the low hundreds per scene.
// The checker reads the real inventory (characters.json, measured 2026-11-04:
// 52 characters, bytes/meshes/images/animations per GLB) and reports
// pass/fail per asset. It does NOT fix anything and does NOT pretend the
// budgets pass: today they fail badly (see the test's recorded numbers),
// and the slimming work (gltfpack meshopt + KTX2, see optimization-wiring)
// is OWED. No Blender is run here (one-Blender-at-a-time rule).
import { readFileSync } from 'node:fs';

export const BUDGETS = {
  // Per-character shipped GLB (after meshopt + KTX2 slimming).
  heroGlbTargetBytes: 8 * 1024 * 1024,    // target: <= 8 MB
  heroGlbCeilingBytes: 15 * 1024 * 1024,  // hard ceiling: <= 15 MB
  propGlbTargetBytes: 3 * 1024 * 1024,    // non-hero assets
  maxImagesPerHero: 16,                   // texture count per hero model
  maxMeshesPerHero: 20,                   // meshes (draw-call proxy: meshes x materials)
  // Scene totals (slice 1: village + 3 characters on screen).
  sceneTotalTargetBytes: 30 * 1024 * 1024,
  // Texture resolution is budgeted in budgets.md but NOT checkable from the
  // inventory (it has no per-texture sizes) — the checker reports it as
  // unchecked, never as passed.
};

const MB = (b) => Math.round((b / 1048576) * 10) / 10;

export function checkInventory(inventoryPath, budgets = BUDGETS) {
  const inv = JSON.parse(readFileSync(inventoryPath, 'utf8'));
  const chars = Array.isArray(inv.characters) ? inv.characters : inv;
  const rows = chars.map((c) => {
    const failures = [];
    if (c.bytes > budgets.heroGlbCeilingBytes) failures.push(`bytes ${MB(c.bytes)}MB > ceiling ${MB(budgets.heroGlbCeilingBytes)}MB`);
    else if (c.bytes > budgets.heroGlbTargetBytes) failures.push(`bytes ${MB(c.bytes)}MB > target ${MB(budgets.heroGlbTargetBytes)}MB`);
    if (c.images > budgets.maxImagesPerHero) failures.push(`images ${c.images} > ${budgets.maxImagesPerHero}`);
    if (c.meshes > budgets.maxMeshesPerHero) failures.push(`meshes ${c.meshes} > ${budgets.maxMeshesPerHero}`);
    return { name: c.name, bytes: c.bytes, mb: MB(c.bytes), meshes: c.meshes,
             images: c.images, animations: c.animations, pass: failures.length === 0, failures };
  });
  const totalBytes = rows.reduce((a, r) => a + r.bytes, 0);
  return {
    count: rows.length, totalMB: MB(totalBytes),
    passCount: rows.filter((r) => r.pass).length,
    failCount: rows.filter((r) => !r.pass).length,
    overTarget: rows.filter((r) => r.bytes > budgets.heroGlbTargetBytes).length,
    overCeiling: rows.filter((r) => r.bytes > budgets.heroGlbCeilingBytes).length,
    unchecked: ['texture resolution per image (no per-texture sizes in inventory — see budgets.md)'],
    rows,
  };
}

export function slice1Report(report, names) {
  const picked = report.rows.filter((r) => names.some((n) => r.name.toLowerCase() === n.toLowerCase()));
  const totalBytes = picked.reduce((a, r) => a + r.bytes, 0);
  return { characters: picked.map((r) => ({ name: r.name, mb: r.mb, pass: r.pass, failures: r.failures })),
           totalMB: MB(totalBytes), sceneTargetMB: MB(BUDGETS.sceneTotalTargetBytes),
           withinSceneTarget: totalBytes <= BUDGETS.sceneTotalTargetBytes };
}
