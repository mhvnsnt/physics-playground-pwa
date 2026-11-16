// PureRef / BeeRef PATTERN, without copying any board or image.
// PureRef is a freemium, closed-source reference canvas; BeeRef is the free,
// open-source (GPL-3.0) canvas in the same style. This file is the Chimera
// side: a board holds ENTRIES (a name, proportion/silhouette notes, tags,
// and a local file path the user owns). No image bytes are stored here, and
// no other artist's preview is copied into a repo. The board is for look
// matching: silhouette, proportions, overall feel, not word tags alone.
'use strict';
function createBoard(name) { return { name, entries: [] }; }
function addEntry(board, entry) {
  if (!entry || !entry.id || !entry.name) return { ok: false, error: 'entry needs id and name' };
  if (typeof entry.proportions !== 'object') return { ok: false, error: 'entry needs proportions numbers' };
  board.entries.push({ ...entry, tags: entry.tags || [] }); return { ok: true, count: board.entries.length };
}
function findByProportions(board, target, tolerance = 10) {
  return board.entries.filter((e) => Object.entries(target).every(([key, val]) => {
    const v = e.proportions[key]; return typeof v === 'number' && Math.abs(v - val) <= tolerance;
  }));
}
function findByTag(board, tag) { return board.entries.filter((e) => (e.tags || []).includes(tag)); }
module.exports = { createBoard, addEntry, findByProportions, findByTag };
