/* Physics Playground — fight core + AI. Deterministic 1-D fight sim (60 Hz)
 * shared by the Fight lab (visual) and the AI test harness (headless batch).
 * Moves come from lab/core/moveset.js (frame timelines). AI is a utility-
 * scored state machine with tunable personalities. UMD: window.FightCore. */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.FightCore = factory();
}(typeof self !== 'undefined' ? self : this, function () {
'use strict';
function rng(seed) { var s = (seed >>> 0) || 1; return function () { s ^= s << 13; s >>>= 0; s ^= s >> 17; s ^= s << 5; s >>>= 0; return s / 4294967296; }; }
var STYLES = {
  balanced:   { aggression: 0.5, caution: 0.5, blockRate: 0.45, reactF: 10 },
  aggressive: { aggression: 0.85, caution: 0.2, blockRate: 0.2, reactF: 8 },
  defensive:  { aggression: 0.3, caution: 0.85, blockRate: 0.75, reactF: 12 },
  random:     { aggression: 0.5, caution: 0.5, blockRate: 0.3, reactF: 14, random: true }
};
var WALK = 1.6 / 60, STAGE = 3.2, KNOCK = 0.08;
function reachOf(m) { return 0.75 + (m.props.indexOf('low') >= 0 ? 0.1 : 0) + (m.props.indexOf('throw') >= 0 ? -0.25 : 0) + Math.min(0.35, m.startup * 0.012); }
function Fighter(id, x, dir, moves, style) {
  this.id = id; this.x = x; this.dir = dir; this.hp = 100; this.moves = moves; this.style = STYLES[style] || STYLES.balanced; this.styleName = style;
  this.state = 'idle'; this.move = null; this.f = 0; this.stun = 0; this.blocking = false; this.hitDone = false;
  this.stats = { attacks: 0, hits: 0, blocked: 0, whiffs: 0, dmg: 0 };
}
Fighter.prototype.phase = function () {
  if (!this.move) return null;
  var m = this.move, f = this.f;
  return f < m.startup ? 'startup' : f < m.startup + m.active ? 'active' : f < m.total ? 'recovery' : 'done';
};
function Match(opts) {
  opts = opts || {};
  this.r = rng(opts.seed || 1);
  this.moves = opts.moves;
  this.a = new Fighter('A', -0.9, 1, this.moves, opts.styleA || 'balanced');
  this.b = new Fighter('B', 0.9, -1, this.moves, opts.styleB || 'balanced');
  this.frame = 0; this.maxFrames = opts.maxFrames || 60 * 60; this.over = false; this.winner = null; this.events = [];
}
Match.prototype.decide = function (me, op) {
  if (me.state !== 'idle' && me.state !== 'walk' && me.state !== 'block') return;
  var d = Math.abs(op.x - me.x), s = me.style, r = this.r;
  var opThreat = op.move && (op.phase() === 'startup' || op.phase() === 'active') && d < reachOf(op.move) + 0.15;
  if (opThreat && (this.frame % s.reactF === 0 || me.state === 'block')) {
    if (r() < s.blockRate) { me.state = 'block'; me.blocking = true; return; }
  }
  if (me.state === 'block' && !opThreat) { me.state = 'idle'; me.blocking = false; }
  if (me.state === 'block') return;
  var inRange = this.moves.filter(function (m) { return d <= reachOf(m); });
  if (inRange.length && r() < (s.random ? 0.08 : 0.03 + s.aggression * 0.12)) {
    var pick = s.random ? inRange[Math.floor(r() * inRange.length)] : inRange.slice().sort(function (x, y) {
      /* utility: damage per frame, punished-ness weighted by caution */
      var ux = x.damage / x.total - s.caution * Math.max(0, x.recovery - 15) * 0.02;
      var uy = y.damage / y.total - s.caution * Math.max(0, y.recovery - 15) * 0.02;
      return uy - ux;
    })[r() < 0.7 ? 0 : Math.min(inRange.length - 1, 1)];
    me.state = 'attack'; me.move = pick; me.f = 0; me.hitDone = false; me.stats.attacks++;
    this.events.push({ t: this.frame, who: me.id, ev: 'attack', move: pick.id });
    return;
  }
  var want = d > 0.85 ? 1 : (d < 0.55 ? -1 : (r() < s.caution * 0.5 ? -1 : (r() < s.aggression ? 1 : 0)));
  me.state = want ? 'walk' : 'idle';
  me.x += want * WALK * me.dir;
};
Match.prototype.resolve = function (me, op) {
  if (me.state === 'stun') { if (--me.stun <= 0) me.state = 'idle'; return; }
  if (me.state !== 'attack') return;
  me.f++;
  var ph = me.phase();
  if (ph === 'active' && !me.hitDone && Math.abs(op.x - me.x) <= reachOf(me.move)) {
    me.hitDone = true;
    var mv = me.move, isThrow = mv.props.indexOf('throw') >= 0, low = mv.props.indexOf('low') >= 0;
    if (op.blocking && !isThrow && !(low && this.r() < 0.5)) {
      op.stun = Math.max(1, mv.blockstun || 8); op.state = 'stun'; op.blocking = false; op.x -= op.dir * KNOCK * 0.4;
      me.stats.blocked++; this.events.push({ t: this.frame, who: me.id, ev: 'blocked', move: mv.id });
    } else {
      op.hp = Math.max(0, op.hp - mv.damage); op.stun = Math.max(1, mv.hitstun || 18); op.state = 'stun'; op.blocking = false;
      op.x -= op.dir * KNOCK; me.stats.hits++; me.stats.dmg += mv.damage;
      this.events.push({ t: this.frame, who: me.id, ev: 'hit', move: mv.id, dmg: mv.damage });
    }
  }
  if (ph === 'done') { if (!me.hitDone) me.stats.whiffs++; me.state = 'idle'; me.move = null; }
};
Match.prototype.step = function () {
  if (this.over) return;
  this.frame++;
  var a = this.a, b = this.b;
  this.decide(a, b); this.decide(b, a);
  this.resolve(a, b); this.resolve(b, a);
  /* spacing + stage bounds */
  if (b.x - a.x < 0.35) { var mid = (a.x + b.x) / 2; a.x = mid - 0.175; b.x = mid + 0.175; }
  a.x = Math.max(-STAGE, Math.min(STAGE, a.x)); b.x = Math.max(-STAGE, Math.min(STAGE, b.x));
  if (a.hp <= 0 || b.hp <= 0 || this.frame >= this.maxFrames) {
    this.over = true;
    this.winner = a.hp === b.hp ? 'draw' : (a.hp > b.hp ? 'A' : 'B');
  }
};
Match.prototype.run = function () { while (!this.over) this.step(); return this; };
/* AI test harness: n matches, alternating seeds; returns aggregate stats */
function batch(moves, styleA, styleB, n, seed) {
  var res = { n: n, A: 0, B: 0, draw: 0, frames: 0, hitsA: 0, hitsB: 0, blockedA: 0, blockedB: 0, whiffsA: 0, whiffsB: 0 };
  for (var i = 0; i < n; i++) {
    var m = new Match({ moves: moves, styleA: styleA, styleB: styleB, seed: (seed || 7) + i * 7919 }).run();
    res[m.winner]++; res.frames += m.frame;
    res.hitsA += m.a.stats.hits; res.hitsB += m.b.stats.hits; res.blockedA += m.a.stats.blocked; res.blockedB += m.b.stats.blocked;
    res.whiffsA += m.a.stats.whiffs; res.whiffsB += m.b.stats.whiffs;
  }
  res.avgSeconds = res.frames / n / 60;
  return res;
}
return { STYLES: STYLES, Match: Match, batch: batch, reachOf: reachOf };
}));
