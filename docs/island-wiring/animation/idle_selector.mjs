// idle_selector.mjs — pick the idle clip for a character at a stage (island game, Group 2 / animation).
// GLUE ONLY. It does not retarget anything and does not claim any clip as new
// work. It reads the existing plans and picks by a fixed rule:
//   1. a verified live clip on the character -> use it (LIVE)
//   2. else the UAL Idle_Loop retarget plan from retarget-plans.json -> RETARGET owed
//   3. else -> OWED (no live clip, no plan)
// Stage changes the LAYER on top of the idle (breath rate, sway, expression
// targets from stage_expression_map.json), never the base clip itself.
// Sources (REUSED, paths in WIRED.md):
//   ~/workspace/gameplay-build/stage/retarget-plans.json  (per-favorite plans)
//   ~/workspace/gameplay-build/stage/characters.json      (measured GLB inventory)
//   ~/workspace/island-wiring/systems/animation/stage_expression_map.json
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';

const HERE = dirname(fileURLToPath(import.meta.url));
export const STAGES = ['Unaware', 'Curious', 'Awakened', 'Frenzy', 'Insatiable'];
const DEFAULT_PLANS = '/home/hatch/workspace/gameplay-build/stage/retarget-plans.json';
const DEFAULT_CHARS = '/home/hatch/workspace/gameplay-build/stage/characters.json';

function loadJson(p) { return JSON.parse(readFileSync(p, 'utf8')); }

function normalize(name) {
  return String(name).toLowerCase().replace(/[^a-z0-9]+/g, ' ').trim();
}
// The favorites list groups several characters in one row
// ("Conduit / Melanie / Kasumi / Chun-li Summer"); match any part.
function planMatches(rowCharacter, name) {
  const want = normalize(name);
  return rowCharacter.split('/').map(normalize).some((part) =>
    part === want || part.startsWith(want) || want.startsWith(part));
}
function liveClipIsReal(liveClip) {
  if (!liveClip) return false;
  const s = String(liveClip);
  if (/^NONE/i.test(s)) return false;
  if (/NOT live yet/i.test(s)) return false;
  if (/Esfera prop actions only/i.test(s)) return false; // prop actions, not character life
  if (/content unverified/i.test(s)) return false;
  return true;
}

export function loadExpressionMap(path = join(HERE, 'stage_expression_map.json')) {
  return loadJson(path);
}

export function selectIdle(character, stage, opts = {}) {
  if (!STAGES.includes(stage)) return { ok: false, reason: `unknown stage ${stage}` };
  const plans = loadJson(opts.plansPath ?? DEFAULT_PLANS);
  const chars = loadJson(opts.charsPath ?? DEFAULT_CHARS);
  const map = loadExpressionMap(opts.mapPath);
  const stageEntry = map.stages[stage];

  const row = (plans.favorites ?? []).find((f) => planMatches(f.character, character));
  const inv = (Array.isArray(chars.characters) ? chars.characters : [])
    .find((c) => normalize(c.name) === normalize(character)
      || normalize(c.name).startsWith(normalize(character)));

  const base = { ok: true, character, stage, expression: stageEntry,
                  inventory: inv ? { bytes: inv.bytes, meshes: inv.meshes,
                    images: inv.images, animations: inv.animations,
                    life_status: inv.life_status } : null };
  if (row && liveClipIsReal(row.live_clip)) {
    return { ...base, source: 'LIVE', idleClip: row.live_clip,
             plan: row.plan, note: 'Live clip already exists — wire it as the default idle. No retarget needed for idle.' };
  }
  if (row) {
    return { ...base, source: 'RETARGET_OWED', idleClip: null,
             plan: row.plan, liveClip: row.live_clip,
             note: 'No live idle. UAL Idle_Loop retarget via the character\'s own bone map is owed (see plan).' };
  }
  return { ...base, source: 'OWED', idleClip: null, plan: null,
           note: 'No retarget plan row for this character in retarget-plans.json — plan is owed (own bone map -> UAL Idle_Loop -> loop check -> arms/face layer).' };
}

// What the game actually plays at a stage: base idle + stage layers.
export function stageLayers(stage, opts = {}) {
  const map = loadExpressionMap(opts.mapPath);
  const e = map.stages[stage];
  if (!e) return { ok: false, reason: `unknown stage ${stage}` };
  return { ok: true, stage, idle: e.idle, expression: e.expression,
           arkit: e.arkit, blinkPerMin: e.blinkPerMin,
           breathPerMin: e.breathPerMin, jiggle: e.jiggle, face: e.face };
}
