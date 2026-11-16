// Chimera templates — original Physique Lab code, written from research patterns only.
// No commercial game data, names, dialogue, models, animations, textures, audio,
// code, or binaries are in this file. Every example is invented and generic.
// How to use: call the functions with your own move, fighter, town, and rival data.
// Nothing here needs a game file, a Steam install, or a download.

function chimeraTotalFrames(move) {
  return (move.startup_frames || 0) + (move.active_frames || 0) + (move.recovery_frames || 0);
}

function chimeraFrameVerdict(move) {
  var total = chimeraTotalFrames(move);
  if (move.on_block < 0) return "Unsafe on block: defender recovers first by " + (-move.on_block) + " frames. Total: " + total + " frames.";
  if (move.on_block === 0) return "Even on block. Total: " + total + " frames.";
  return "Safe on block: attacker recovers first by " + move.on_block + " frames. Total: " + total + " frames.";
}

// Grapple: pick a move by position + strength + facing, never by a copied move list.
function chimeraGrappleLookup(moves, position, strength, facing) {
  return moves.filter(function (m) {
    return m.position === position && m.strength === strength && m.facing === facing;
  });
}

// Ratings + CPU: score each legal move, pick the highest, small tie-break.
function chimeraCpuPick(moves, ratings) {
  var best = null, bestScore = -Infinity;
  moves.forEach(function (m) {
    var fit = (ratings[m.skill] || 0) + (m.position_fit || 0) - (m.stamina_cost || 0);
    if (fit > bestScore) { bestScore = fit; best = m; }
  });
  return best;
}

// Reputation: two piles that never cancel. Band comes from a table the maker writes.
function chimeraReputationBand(favour, infamy, table) {
  // table: [{band, favour_min, infamy_max}, ...] in order from best to worst.
  for (var i = 0; i < table.length; i++) {
    if (favour >= table[i].favour_min && infamy <= table[i].infamy_max) return table[i].band;
  }
  return "neutral";
}

// Nemesis memory: a rival changes only after a recorded fight.
function chimeraNemesisUpdate(rival, playerWon) {
  var next = Object.assign({}, rival);
  if (playerWon) {
    next.losses_to_player = (next.losses_to_player || 0) + 1;
    next.last_outcome = "lost_to_player";
  } else {
    next.wins_against_player = (next.wins_against_player || 0) + 1;
    next.rank = (next.rank || 1) + 1;
    next.last_outcome = "beat_player";
  }
  return next;
}

// Calendar: book a time slot. A slot can hold only one activity.
function chimeraBookSlot(calendar, day, slot, activity) {
  calendar[day] = calendar[day] || {};
  if (calendar[day][slot]) return { ok: false, reason: "Slot already booked: " + calendar[day][slot] };
  calendar[day][slot] = activity;
  return { ok: true, calendar: calendar };
}

// Radiant quest: fill the blanks in a template.
function chimeraMakeQuest(template, blanks) {
  return {
    quest_id: "CH-Q-" + Math.floor(Math.random() * 100000),
    text: blanks.verb + " " + blanks.target + " for " + blanks.giver + " at " + blanks.place + ".",
    reward: blanks.reward
  };
}

// Creature parts: each part adds a plain ability tag.
function chimeraCreatureAbilities(parts) {
  var map = { mouth: "eat", limbs: "walk", tail: "balance", wings: "glide", eyes: "see" };
  var out = [];
  parts.forEach(function (p) { if (map[p] && out.indexOf(map[p]) === -1) out.push(map[p]); });
  return out;
}

// Example data (invented, generic) — replace with your own before shipping.
var CHIMERA_EXAMPLE_MOVE = { id: "CH-001", name: "Example jab", input: "forward + punch", hit_level: "mid", damage: 10, startup_frames: 8, active_frames: 3, recovery_frames: 12, on_block: -3, on_hit: 4, on_counter_hit: 8, properties: ["can_sidstep_cancel"], stance_from: "neutral", stance_to: "neutral" };
var CHIMERA_EXAMPLE_REPUTATION_TABLE = [
  { band: "idolised", favour_min: 60, infamy_max: 9 },
  { band: "trusted", favour_min: 30, infamy_max: 9 },
  { band: "liked", favour_min: 10, infamy_max: 9 },
  { band: "neutral", favour_min: 0, infamy_max: 9 }
];

if (typeof module !== "undefined") {
  module.exports = { chimeraTotalFrames: chimeraTotalFrames, chimeraFrameVerdict: chimeraFrameVerdict, chimeraGrappleLookup: chimeraGrappleLookup, chimeraCpuPick: chimeraCpuPick, chimeraReputationBand: chimeraReputationBand, chimeraNemesisUpdate: chimeraNemesisUpdate, chimeraBookSlot: chimeraBookSlot, chimeraMakeQuest: chimeraMakeQuest, chimeraCreatureAbilities: chimeraCreatureAbilities, CHIMERA_EXAMPLE_MOVE: CHIMERA_EXAMPLE_MOVE, CHIMERA_EXAMPLE_REPUTATION_TABLE: CHIMERA_EXAMPLE_REPUTATION_TABLE };
}
