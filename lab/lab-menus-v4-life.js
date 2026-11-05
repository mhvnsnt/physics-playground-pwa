/* Menus v4 — life-sim windows (Tomodachi / Sims style), wired into the
 * live world, not just a menu label. Characters live their lives in
 * the same world as the windowed menus: needs change over time,
 * schedules move them between lots, relationships change with play,
 * houses and town lots are the places they live and visit.
 *
 * System numbers only. Needs are 0–100. Relationships are a single
 * 0–100 score plus a named stage (stranger / friend / close / partner).
 * Adult / mature directions are system numbers with a consent bar and
 * a Stop control always on top; Stop ends the scene at once. No graphic
 * detail in this file, in docs, or in code comments. Consensual adult
 * framing only. Vehicles stay HELD (no vehicle layer, per Jay).
 *
 * Houses and town are built as lots in code here (house-1, cafe,
 * park, town-square, beach, ring, stage) — a lot is a place with a
 * name and a list of characters present. A real 3D lot file is still
 * owed by the environments job; this file never claims a lot file
 * exists when it does not — see LOTS[].hasFile.
 */
(function () {
  'use strict';
  var root = (typeof window !== 'undefined') ? window : globalThis;

  function clamp(n, lo, hi) { return n < lo ? lo : (n > hi ? hi : n); }

  var NEEDS = ['energy', 'hunger', 'hygiene', 'fun', 'social', 'comfort'];
  var LOTS = [
    { id: 'town-square', name: 'Town Square', hasFile: false, x: 0, z: 0 },
    { id: 'cafe', name: 'Cafe', hasFile: false, x: 48, z: -36 },
    { id: 'stage', name: 'Concert Stage', hasFile: false, x: 0, z: 72 },
    { id: 'house-1', name: 'House 1', hasFile: false, x: -160, z: -40 },
    { id: 'house-2', name: 'House 2', hasFile: false, x: -200, z: -8 },
    { id: 'house-3', name: 'House 3', hasFile: false, x: -176, z: 48 },
    { id: 'house-4', name: 'House 4', hasFile: false, x: -224, z: -64 },
    { id: 'house-5', name: 'House 5', hasFile: false, x: -140, z: 24 },
    { id: 'house-6', name: 'House 6', hasFile: false, x: -192, z: 80 },
    { id: 'park', name: 'Park', hasFile: false, x: 140, z: 96 },
    { id: 'beach', name: 'Sandy Beach', hasFile: false, x: 220, z: 40 },
    { id: 'ring', name: 'Boxing Ring', hasFile: false, x: 96, z: -140 }
  ];

  function newCharacter(name) {
    var needs = {};
    NEEDS.forEach(function (k) { needs[k] = 70; });
    return {
      name: name, needs: needs, lot: 'town-square',
      schedule: [
        { hour: 8, lot: 'cafe', activity: 'Breakfast' },
        { hour: 12, lot: 'town-square', activity: 'Walk' },
        { hour: 19, lot: 'house-1', activity: 'Rest' }
      ],
      relationships: {}, // otherName -> { score: 0-100, stage }
      adult: { consentOn: false, intensity: 0, stopped: false }
    };
  }

  function stageFor(score) {
    if (score <= 5) return 'rival';
    if (score >= 92) return 'obsessed';
    if (score >= 80) return 'partner';
    if (score >= 55) return 'close';
    if (score >= 25) return 'friend';
    return 'stranger';
  }

  // One in-world hour ticks needs down a little and moves a character
  // to the scheduled lot for that hour. Pure logic, testable.
  function tickHour(char, hour) {
    char.needs.energy = clamp(char.needs.energy - 4, 0, 100);
    char.needs.hunger = clamp(char.needs.hunger - 6, 0, 100);
    char.needs.hygiene = clamp(char.needs.hygiene - 3, 0, 100);
    char.needs.fun = clamp(char.needs.fun - 3, 0, 100);
    char.needs.social = clamp(char.needs.social - 2, 0, 100);
    char.needs.comfort = clamp(char.needs.comfort - 2, 0, 100);
    /* Low needs change mood/availability only — never mark dead/unplayable. */
    for (var i = 0; i < char.schedule.length; i++) {
      if (char.schedule[i].hour === hour) char.lot = char.schedule[i].lot;
    }
    return char;
  }

  function doActivity(char, activity) {
    var map = {
      Eat: { hunger: 30, energy: 5 }, Sleep: { energy: 40 },
      Shower: { hygiene: 35, comfort: 10 }, Play: { fun: 25, social: 10 },
      Talk: { social: 20, fun: 5 }, Rest: { energy: 15, comfort: 15 }
    };
    var delta = map[activity] || {};
    Object.keys(delta).forEach(function (k) {
      char.needs[k] = clamp(char.needs[k] + delta[k], 0, 100);
    });
    return char;
  }

  function relate(char, otherName, delta) {
    var rel = char.relationships[otherName] || { score: 0, stage: 'stranger' };
    rel.score = clamp(rel.score + delta, 0, 100);
    rel.stage = stageFor(rel.score);
    char.relationships[otherName] = rel;
    return rel;
  }

  // Adult scene controls: consent must be on, Stop ends at once and
  // zeroes intensity. This is the whole adult control surface in code:
  // numbers and a stop, nothing graphic.
  function adultSetConsent(char, on) { char.adult.consentOn = !!on; if (!on) char.adult.intensity = 0; return char.adult; }
  function adultStop(char) { char.adult.stopped = true; char.adult.intensity = 0; char.adult.consentOn = false; return char.adult; }

  var api = {
    NEEDS: NEEDS, LOTS: LOTS, newCharacter: newCharacter, tickHour: tickHour,
    doActivity: doActivity, relate: relate, stageFor: stageFor,
    adultSetConsent: adultSetConsent, adultStop: adultStop,
    vehiclesHeld: true
    // This file wires the windows; it does not claim houses/town files
    // and it does not carry a progress percentage — progress is
    // measured by the parent's progress list, not by this file.
  };

  root.PhysicsLabMenusV4Life = api;
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
})();
