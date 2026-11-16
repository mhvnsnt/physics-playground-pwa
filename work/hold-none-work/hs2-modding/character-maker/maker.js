'use strict';
/**
 * Physique Lab character maker logic — ORIGINAL code.
 * Validates slider values against the schema, clamps them, applies morphs,
 * and enforces clothing unlock / cross-combine rules. No game code copied.
 * This is data + rules only; rendering a mesh is the caller's job.
 */
const fs = require('fs');
const path = require('path');

function loadSchema(schemaPath) {
  return JSON.parse(fs.readFileSync(schemaPath || path.join(__dirname, 'schema.json'), 'utf8'));
}
function allSliders(schema) {
  return [...(schema.bodySliders || []), ...(schema.faceSliders || []), ...(schema.morphs || [])];
}
function clamp(v, min, max) { return Math.min(max, Math.max(min, v)); }

// Build a character from partial slider input: missing sliders get defaults,
// out-of-range values are clamped and reported.
function createCharacter(schema, input = {}) {
  const sliders = {}; const clamped = [];
  for (const s of allSliders(schema)) {
    const raw = input.sliders && input.sliders[s.id] !== undefined ? input.sliders[s.id] : s.default;
    const value = clamp(Number(raw) || 0, s.min, s.max);
    if (value !== raw) clamped.push({ id: s.id, raw, clampedTo: value });
    sliders[s.id] = value;
  }
  return { sliders, clamped };
}

// Dress a character. `items` is a catalogue: { itemId: { slot, base } }.
// Returns { clothing, rejected } — locked items are rejected, never forced on.
function applyClothing(schema, character, wanted, catalogue) {
  const clothing = {}; const rejected = [];
  const unlocked = new Set(character.unlockedItems || []);
  for (const slot of schema.clothingSlots) {
    const itemId = wanted && wanted[slot];
    if (!itemId) continue;
    const item = catalogue[itemId];
    if (!item) { rejected.push({ slot, itemId, reason: 'unknown item' }); continue; }
    if (item.slot !== slot) { rejected.push({ slot, itemId, reason: `item belongs in slot ${item.slot}` }); continue; }
    if (!item.base && !unlocked.has(itemId)) { rejected.push({ slot, itemId, reason: 'locked — not unlocked for this character' }); continue; }
    clothing[slot] = itemId; // cross-combine: slot decides, not the outfit set
  }
  return { clothing, rejected };
}

function toCard(character) {
  return {
    cardVersion: 'physique-lab-card-v1', name: character.name || 'Unnamed',
    sliders: character.sliders, morphs: character.morphs || {},
    clothing: character.clothing || {}, unlockedItems: character.unlockedItems || [],
    createdWith: 'Physique Lab character maker v1',
  };
}
function fromCard(card) {
  if (!card || card.cardVersion !== 'physique-lab-card-v1') {
    throw new Error('Not a Physique Lab card (expected physique-lab-card-v1)');
  }
  return { name: card.name, sliders: card.sliders, clothing: card.clothing, unlockedItems: card.unlockedItems };
}

module.exports = { loadSchema, allSliders, createCharacter, applyClothing, toCard, fromCard };
