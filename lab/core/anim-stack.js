/* Physics Playground — AnimStack: industry-standard layered animation
 * for the Three.js runtime (window.AnimStack).
 *
 * Pattern: Unreal AnimGraph / Unity Animator layers, rebuilt on this
 * app's own engine (Three.js AnimationMixer), per the owner's
 * FULL-BODY COVERAGE + LAYERING LAW (2026-11-08) and REAL-SOURCE-ONLY
 * LAW (2026-11-08, repo AGENTS.md). The layering semantics follow the
 * documented AnimGraph model (base pose layer + masked layers blended
 * over it) as implemented in Epic's Lyra sample (AnimGraph layering /
 * linked layers) — reimplemented here in our own code for Three.js;
 * no Lyra code or assets are copied.
 *
 * How it works:
 *  - Every clip is MEASURED at load: per-track keyframe VALUE variance
 *    (same thresholds as tools/audit_glb_anim_variance.py) classifies
 *    each bone MOVING / TRACKED-BUT-FLAT per path (rotation/position/
 *    scale). A track whose values never change is not animation.
 *  - BASE LAYER: the clip with the widest MOVING coverage (idle/stance
 *    names preferred) — a real full-body clip, always underneath.
 *  - MASKED LAYERS: the clip the player picks plays as a masked layer
 *    over the base: it drives the bones/paths it actually MOVES; every
 *    bone/path it leaves flat is taken from the base layer instead.
 *    The composition is resolved into one AnimationClip of REAL
 *    keyframe tracks (no procedural data is ever invented), so after
 *    layering, per-bone MOVING coverage equals the base layer's full
 *    coverage — no bone is left sitting at bind pose because a partial
 *    clip (a leg step, a face pass, an upper-body move) didn't cover it.
 *  - NO-FLAT GATE support: coverage() tells the caller whether any
 *    real clip moves the arm chain. Callers must not present a boned
 *    character as alive when nothing real moves its arms — that state
 *    is a named gap (docs/anim-audit-2026-11-08.md), not a T-pose with
 *    a breathing shader over it. ModelPrep.IdlePose stays available as
 *    a LABELLED additive component for labs that opt in; it is never
 *    the base layer and never presented as a model's animation.
 */
(function (root) {
'use strict';
var THREE = root.THREE;
var ROT_EPS = 0.02, TRANS_EPS = 0.002, SCALE_EPS = 0.02;
var ARM_RE = /(upper_?arm|forearm|lower_?arm|shoulder|clavicle|elbow|hand)/i;

function trackBone(track) {
  var i = track.name.lastIndexOf('.');
  return i > 0 ? track.name.slice(0, i) : track.name;
}
function trackPath(track) {
  var i = track.name.lastIndexOf('.');
  return i > 0 ? track.name.slice(i + 1) : '';
}
function trackMoving(track) {
  var size = track.getValueSize ? track.getValueSize() : 1;
  var vals = track.values, n = Math.floor(vals.length / size);
  if (!n) return false;
  var path = trackPath(track);
  var eps = path === 'quaternion' ? ROT_EPS : path === 'position' ? TRANS_EPS : SCALE_EPS;
  for (var c = 0; c < size; c++) {
    var mn = Infinity, mx = -Infinity;
    for (var k = 0; k < n; k++) {
      var v = vals[k * size + c];
      if (v < mn) mn = v;
      if (v > mx) mx = v;
    }
    if (mx - mn > eps) return true;
  }
  return false;
}
function analyze(clip) {
  var byBone = {}, moving = {}, flat = {}, tracked = {};
  clip.tracks.forEach(function (t) {
    var b = trackBone(t), p = trackPath(t);
    tracked[b] = true;
    var mv = trackMoving(t);
    if (!byBone[b]) byBone[b] = {};
    byBone[b][p] = mv;
    if (mv) moving[b] = true; else if (!moving[b]) flat[b] = true;
  });
  Object.keys(moving).forEach(function (b) { delete flat[b]; });
  return { clip: clip, byBone: byBone, moving: moving, flat: flat, tracked: tracked,
           movingCount: Object.keys(moving).length };
}
function pickBase(clips) {
  var best = null, bestScore = -1;
  clips.forEach(function (c) {
    var a = analyze(c);
    var score = a.movingCount * 10 + (/idle|stance|stand/i.test(c.name) ? 5 : 0) +
                (c.duration >= 0.8 ? 2 : 0);
    if (score > bestScore) { bestScore = score; best = c; }
  });
  return best;
}
/* Masked layer composition: top clip's MOVING tracks win per
 * bone+path; every bone+path the top clip leaves flat (or untracked)
 * is filled from the base clip's real tracks for that bone+path. */
function composeLayered(base, top, name) {
  if (!base || base === top) return top;
  var topA = analyze(top), baseA = analyze(base);
  var tracks = [], used = {};
  top.tracks.forEach(function (t) {
    var b = trackBone(t), p = trackPath(t);
    if (topA.byBone[b] && topA.byBone[b][p]) { tracks.push(t); used[b + '|' + p] = true; }
  });
  base.tracks.forEach(function (t) {
    var b = trackBone(t), p = trackPath(t);
    if (!used[b + '|' + p]) tracks.push(t);
  });
  var out = new THREE.AnimationClip(name || top.name, top.duration, tracks);
  out.userData = { layered: true, base: base.name, top: top.name };
  return out;
}
function maskedClip(clip, boneNames, name) {
  var set = {};
  boneNames.forEach(function (n) { set[n] = true; });
  var tracks = clip.tracks.filter(function (t) { return set[trackBone(t)]; });
  return new THREE.AnimationClip(name || clip.name, clip.duration, tracks);
}
function anyArmMotion(clips) {
  for (var i = 0; i < clips.length; i++) {
    var a = analyze(clips[i]);
    for (var b in a.moving) if (ARM_RE.test(b)) return true;
  }
  return false;
}
function build(clips) {
  var base = pickBase(clips);
  var composed = clips.map(function (c) { return composeLayered(base, c, c.name); });
  return { base: base, baseIndex: clips.indexOf(base), clips: composed,
           analyses: clips.map(analyze), armMotion: anyArmMotion(clips) };
}
root.AnimStack = { analyze: analyze, pickBase: pickBase, composeLayered: composeLayered,
                   maskedClip: maskedClip, anyArmMotion: anyArmMotion, build: build,
                   trackBone: trackBone, trackMoving: trackMoving };
})(typeof self !== 'undefined' ? self : this);
