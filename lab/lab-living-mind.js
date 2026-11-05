/**
 * Living Mind — Generative Agents (Park et al. arXiv 2304.03442) +
 * PIANO parallel modules (Project Sid / Altera arXiv 2411.00114).
 * Patterns rebuilt in our code. No commercial game files, no Inworld/
 * Convai/ACE SDK, no a16z AI Town wholesale vendor.
 *
 * Memory stream (NL observations) → retrieve(recency×importance×relevance)
 * → reflect (higher-level inferences, ~2–3/day when importance sum ≥ threshold)
 * → hierarchical plan (day → hour → next action) → act.
 * PIANO: react / social / plan / needs modules propose in parallel; aggregator
 * keeps one coherent next step.
 *
 * Deterministic local scorer/planner — tests run with no paid LLM.
 * Mind.complete(prompt) is an optional no-op hook for a future local model.
 *
 * Dark spiral = fictional adult life-sim collapse (mood, withdrawal, obsession,
 * ruined bonds). No graphic self-harm methods or real-world harm instructions.
 */
(function (root) {
  'use strict';

  var REFLECT_THRESHOLD = 150;
  var STREAM_CAP = 120;
  var SPIRAL_STATES = ['withdrawn', 'messy', 'obsessive', 'hostile', 'broken-down'];

  function clamp(n, lo, hi) { return n < lo ? lo : (n > hi ? hi : n); }
  function tokens(text) {
    return String(text || '').toLowerCase().replace(/[^a-z0-9\s']/g, ' ').split(/\s+/).filter(Boolean);
  }
  function uniq(arr) {
    var o = {}, out = [];
    for (var i = 0; i < arr.length; i++) if (!o[arr[i]]) { o[arr[i]] = 1; out.push(arr[i]); }
    return out;
  }

  function createMind(name, opts) {
    opts = opts || {};
    var mind = {
      name: name,
      stream: [],
      importanceSum: 0,
      reflectionsToday: 0,
      dayPlan: null,
      hourPlan: null,
      nextAction: null,
      mood: 'steady',
      spiral: 0,
      spiralState: null,
      lastThinkMin: -1,
      personality: opts.personality || 'friendly',
      complete: function (prompt) { return null; } /* optional local-model hook; no-op */
    };

    function observe(text, importance, kind) {
      var entry = {
        t: opts.now ? opts.now() : Date.now(),
        clockMin: opts.clockMinutes ? opts.clockMinutes() : 0,
        kind: kind || 'observation',
        text: String(text || ''),
        importance: clamp(importance == null ? 3 : importance, 1, 10),
        tokens: uniq(tokens(text))
      };
      mind.stream.push(entry);
      while (mind.stream.length > STREAM_CAP) mind.stream.shift();
      if (entry.kind === 'observation') mind.importanceSum += entry.importance;
      return entry;
    }

    function retrieve(query, k) {
      k = k || 5;
      var qTokens = uniq(tokens(query));
      var now = opts.clockMinutes ? opts.clockMinutes() : 0;
      var scored = mind.stream.map(function (m, idx) {
        var ageHours = Math.max(0, (now - (m.clockMin || 0)) / 60);
        var recency = Math.exp(-ageHours / 24); /* exponential decay */
        var importance = m.importance / 10;
        var overlap = 0;
        if (qTokens.length) {
          for (var i = 0; i < qTokens.length; i++) {
            if (m.tokens.indexOf(qTokens[i]) !== -1) overlap++;
          }
          overlap = overlap / qTokens.length;
        } else {
          overlap = 0.1;
        }
        /* Generative Agents: retrieval_score ∝ recency × importance × relevance */
        var score = (0.5 * recency) + (0.3 * importance) + (0.5 * overlap);
        return { mem: m, score: score, idx: idx, recency: recency, importance: importance, relevance: overlap };
      });
      scored.sort(function (a, b) { return b.score - a.score; });
      return scored.slice(0, k);
    }

    function reflect() {
      if (mind.importanceSum < REFLECT_THRESHOLD && mind.reflectionsToday >= 3) {
        return null;
      }
      if (mind.importanceSum < REFLECT_THRESHOLD && mind.reflectionsToday >= 2) {
        /* allow early exit unless sum crosses threshold */
      }
      if (mind.importanceSum < REFLECT_THRESHOLD) return null;
      var recent = mind.stream.slice(-12);
      var themes = {};
      recent.forEach(function (m) {
        m.tokens.forEach(function (tok) {
          if (tok.length < 4) return;
          themes[tok] = (themes[tok] || 0) + m.importance;
        });
      });
      var ranked = Object.keys(themes).sort(function (a, b) { return themes[b] - themes[a]; }).slice(0, 3);
      if (!ranked.length) ranked = ['themselves'];
      var inference;
      if (mind.spiral >= 55) {
        inference = mind.name + ' reflects that things are getting darker — ' + ranked.join(', ') + ' weigh heavy.';
      } else if (mind.spiral >= 30) {
        inference = mind.name + ' notices they have been neglecting themselves around ' + ranked.join(', ') + '.';
      } else {
        inference = mind.name + ' reflects on ' + ranked.join(', ') + ' and how their day is shaping up.';
      }
      mind.importanceSum = 0;
      mind.reflectionsToday += 1;
      return observe(inference, 8, 'reflection');
    }

    function plan(clockMinutes) {
      var hour = Math.floor(((clockMinutes || 0) % 1440) / 60);
      var retrieved = retrieve('plan day home work friends needs', 4);
      var focus = retrieved[0] ? retrieved[0].mem.text : 'live their day';
      mind.dayPlan = {
        summary: mind.name + ' intends to live their own life today, shaped by: ' + focus.slice(0, 80),
        hour: hour
      };
      var slot;
      if (hour < 8) slot = { activity: 'resting', placeHint: 'home' };
      else if (hour < 12) slot = { activity: 'out and about', placeHint: 'town' };
      else if (hour < 18) slot = { activity: 'social or work', placeHint: 'town' };
      else slot = { activity: 'winding down', placeHint: 'home' };
      if (mind.spiral >= 60) {
        slot = { activity: 'withdrawing', placeHint: 'home' };
      } else if (mind.spiral >= 40 && mind.personality === 'antisocial') {
        slot = { activity: 'avoiding people', placeHint: 'home' };
      }
      mind.hourPlan = slot;
      mind.nextAction = {
        activity: slot.activity,
        placeHint: slot.placeHint,
        reason: mind.spiral >= 40 ? 'spiral' : 'plan'
      };
      observe(mind.name + ' plans to spend this hour ' + slot.activity + ' near ' + slot.placeHint + '.', 4, 'plan');
      return { day: mind.dayPlan, hour: mind.hourPlan, next: mind.nextAction };
    }

    function deepenSpiral(amount, reason) {
      mind.spiral = clamp(mind.spiral + (amount || 8), 0, 100);
      if (mind.spiral >= 85) mind.spiralState = 'broken-down';
      else if (mind.spiral >= 70) mind.spiralState = 'hostile';
      else if (mind.spiral >= 55) mind.spiralState = 'obsessive';
      else if (mind.spiral >= 40) mind.spiralState = 'messy';
      else if (mind.spiral >= 25) mind.spiralState = 'withdrawn';
      else mind.spiralState = null;
      mind.mood = mind.spiralState || 'steady';
      if (reason) observe(mind.name + ' slips further — ' + reason + ' (spiral ' + mind.spiral + ').', 6, 'observation');
      return { spiral: mind.spiral, spiralState: mind.spiralState, mood: mind.mood };
    }

    function easeSpiral(amount, reason) {
      mind.spiral = clamp(mind.spiral - (amount || 12), 0, 100);
      if (mind.spiral < 25) mind.spiralState = null;
      else if (mind.spiral < 40) mind.spiralState = 'withdrawn';
      else if (mind.spiral < 55) mind.spiralState = 'messy';
      else if (mind.spiral < 70) mind.spiralState = 'obsessive';
      else if (mind.spiral < 85) mind.spiralState = 'hostile';
      else mind.spiralState = 'broken-down';
      mind.mood = mind.spiralState || 'steady';
      if (reason) observe(mind.name + ' steadies a little — ' + reason + ' (spiral ' + mind.spiral + ').', 5, 'observation');
      return { spiral: mind.spiral, spiralState: mind.spiralState, mood: mind.mood };
    }

    /**
     * PIANO-style parallel proposals then aggregator.
     * Modules: react, social, plan, needs — each returns a proposal;
     * aggregator picks one coherent next step (information bottleneck).
     */
    function think(context) {
      context = context || {};
      var proposals = [];
      /* needs module */
      if (context.lowestNeed && context.lowestNeedValue != null && context.lowestNeedValue <= 35) {
        var skipChance = 0.15;
        if ((context.lowestNeed === 'social' || context.lowestNeed === 'fun') &&
            (mind.personality === 'antisocial' || mind.personality === 'independent')) skipChance = 0.6;
        if (mind.personality === 'reserved' && context.lowestNeed === 'social') skipChance = 0.4;
        if (mind.spiral >= 50) skipChance += 0.25;
        var skip = (context.roll != null ? context.roll : Math.random()) < skipChance;
        proposals.push({
          module: 'needs',
          action: skip ? 'skip-care' : 'self-care',
          need: context.lowestNeed,
          weight: skip ? 0.4 + mind.spiral / 200 : 0.7 - mind.spiral / 250
        });
      }
      /* plan module */
      if (mind.nextAction) {
        proposals.push({ module: 'plan', action: 'follow-plan', detail: mind.nextAction, weight: 0.55 });
      } else {
        proposals.push({ module: 'plan', action: 'make-plan', weight: 0.35 });
      }
      /* social module */
      if (context.nearbyName) {
        proposals.push({
          module: 'social',
          action: mind.spiral >= 60 ? 'withdraw' : 'relate',
          other: context.nearbyName,
          weight: mind.spiral >= 60 ? 0.65 : 0.5
        });
      }
      /* react module */
      if (context.event) {
        proposals.push({ module: 'react', action: 'react', event: context.event, weight: 0.8 });
      }
      proposals.sort(function (a, b) { return b.weight - a.weight; });
      var chosen = proposals[0] || { module: 'plan', action: 'idle', weight: 0 };
      /* Aggregator side-effects */
      if (chosen.action === 'skip-care') deepenSpiral(10, 'skipped caring for ' + (chosen.need || 'themselves'));
      if (chosen.action === 'self-care') easeSpiral(6, 'took care of ' + (chosen.need || 'a need'));
      if (chosen.action === 'withdraw') deepenSpiral(4, 'pulled away from ' + (chosen.other || 'others'));
      reflect();
      return { proposals: proposals, chosen: chosen, spiral: mind.spiral, spiralState: mind.spiralState, mood: mind.mood };
    }

    mind.observe = observe;
    mind.retrieve = retrieve;
    mind.reflect = reflect;
    mind.plan = plan;
    mind.think = think;
    mind.deepenSpiral = deepenSpiral;
    mind.easeSpiral = easeSpiral;
    mind.perceive = function (eventText, importance) { return observe(eventText, importance == null ? 5 : importance, 'observation'); };
    mind.act = function () { return mind.nextAction; };
    return mind;
  }

  var api = {
    createMind: createMind,
    REFLECT_THRESHOLD: REFLECT_THRESHOLD,
    SPIRAL_STATES: SPIRAL_STATES,
    tokens: tokens
  };
  root.PhysicsLabLivingMind = api;
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof self !== 'undefined' ? self : globalThis);
