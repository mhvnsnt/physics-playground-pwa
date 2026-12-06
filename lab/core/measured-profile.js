/* Physique Lab — measured-profile glue (2026-12-05).
 * The measured jiggle pass (2026-12-05) wrote a "jiggle_measured" section
 * into every pull-list character's profile (content/profiles/<id>.json):
 * per-chain stiff / damp / gravity / max_rad / max_deg measured from her
 * own GLB with the Daldri bake (tools/daldri/build2.py). The profile's
 * "jiggle" summary already fed JiggleEngine.applyProfile; the PER-CHAIN
 * measured values did not reach the engine. This module is that bridge:
 *
 *   MeasuredProfile.applyToEngine(engine, profile) -> report
 *     1. engine.applyProfile(profile)         (summary: globals + sizes)
 *     2. engine.setChainOverrides(overrides)  (per-chain measured values,
 *        matched by chain-root bone name — the same name the measurement
 *        record keys on)
 *   Report says exactly what landed: { summary, chainsTotal,
 *   chainsMeasured, unmatched[] } so the caller can log it and show the
 *   on-screen chip honestly (owner-confirm note: the lab logs what
 *   applied and shows a chip — nothing applies silently).
 *
 * Pure data in/out except for the engine calls. UMD like jiggle-engine.js:
 * window.MeasuredProfile / module.exports. Own code. */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.MeasuredProfile = factory();
}(typeof self !== 'undefined' ? self : this, function () {
'use strict';

function isMeasured(p) {
  return !!(p && p.jiggle_measured && p.jiggle_measured.chains &&
    Object.keys(p.jiggle_measured.chains).length);
}

/* Flatten jiggle_measured.chains into a list, root bone name first. */
function chainList(p) {
  if (!isMeasured(p)) return [];
  var chains = p.jiggle_measured.chains;
  return Object.keys(chains).map(function (rootName) {
    var c = chains[rootName] || {};
    return {
      root: rootName,
      cat: c.cat || null,
      stiff: typeof c.stiff === 'number' ? c.stiff : null,
      damp: typeof c.damp === 'number' ? c.damp : null,
      gravity: typeof c.gravity === 'number' ? c.gravity : null,
      maxRad: typeof c.max_rad === 'number' ? c.max_rad : null,
      maxDeg: typeof c.max_deg === 'number' ? c.max_deg : null,
      bones: Array.isArray(c.bones) ? c.bones.slice() : [],
      chainLengthM: typeof c.chain_length_m === 'number' ? c.chain_length_m : null
    };
  });
}

/* { rootBoneName: {stiff, damp, maxRad, maxDeg, cat} } — engine format. */
function overridesFor(p) {
  var out = {};
  chainList(p).forEach(function (c) {
    out[c.root] = { stiff: c.stiff, damp: c.damp, maxRad: c.maxRad, maxDeg: c.maxDeg, cat: c.cat };
  });
  return out;
}

/* One line for the log + the on-screen chip. */
function summaryText(p) {
  if (!isMeasured(p)) return null;
  var n = chainList(p).length;
  var date = p.jiggle_measured.date || '2026-12-05';
  return 'Measured profile live — ' + n + ' chains (' + date + ')';
}

function applyToEngine(engine, profile) {
  var report = { summary: false, chainsTotal: 0, chainsMeasured: 0, unmatched: [] };
  if (!engine || !profile) return report;
  if (typeof engine.applyProfile === 'function' && profile.jiggle) {
    engine.applyProfile(profile);
    report.summary = true;
  }
  var chains = Array.isArray(engine.chains) ? engine.chains : [];
  report.chainsTotal = chains.length;
  if (isMeasured(profile) && typeof engine.setChainOverrides === 'function') {
    var overrides = overridesFor(profile);
    var matched = engine.setChainOverrides(overrides) || [];
    report.chainsMeasured = matched.length;
    chains.forEach(function (ch) {
      var rootName = ch.bones && ch.bones[0] && ch.bones[0].name;
      if (rootName && overrides[rootName] && matched.indexOf(rootName) === -1) {
        report.unmatched.push(rootName);
      }
    });
    /* Measured chains in the profile that this model does not carry are
     * not an error (profiles list every measured chain; a served build
     * may be a reduced rig) — they are simply not counted. */
  }
  return report;
}

return {
  isMeasured: isMeasured,
  chainList: chainList,
  overridesFor: overridesFor,
  summaryText: summaryText,
  applyToEngine: applyToEngine
};
}));
