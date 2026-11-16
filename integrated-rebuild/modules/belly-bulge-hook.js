// Belly-bulge response hook — staged only. Own code, plain JavaScript.
// Ties the deformation system to the lust engine (SKYROCKET-DESIGN.md §2c).
// Accepts a measured belly displacement event (displacement value + area +
// frame) and, when the design's conditions hold, feeds the belly_bulge memory
// flag into the lust engine.
//
// NO THRESHOLD IS INVENTED HERE. The displacement threshold is an input
// parameter, OWED to the deformation system (its measured output). The default
// is null, which means "no threshold set yet" — with no threshold the hook
// refuses to fire and says so plainly, rather than guessing a centimetre
// figure. The visible bulge is a visual/game shorthand for the supported
// pressure/fullness experience, labelled as such (LUST-RESEARCH.md).

// OWED default: the deformation system has not supplied a threshold yet.
export const BELLY_BULGE_THRESHOLD_OWED = null;

export function createBellyBulgeHook(opts = {}) {
  return {
    // Threshold in the deformation system's own units, whatever they are.
    // Must be supplied by the deformation pass; null = OWED, hook will not fire.
    threshold: opts.threshold ?? BELLY_BULGE_THRESHOLD_OWED,
    thresholdSource: opts.thresholdSource || 'OWED — deformation system has not supplied a measured threshold yet',
    eventsSeen: 0,
    eventsFired: 0,
    lastEvent: null,
  };
}

// event: { displacement, area, frame } — all three required.
// ctx: { stage, deepZone, arousal, herReaction } — the design's conditions.
// attempt: a function(state, ctx, island) that runs the lust engine's
// belly-bulge skyrocket (attemptBellyBulge). The hook never computes lust
// itself; it only gates and forwards.
export function handleDisplacementEvent(hook, state, event, ctx = {}, attempt = null, island = null) {
  hook.eventsSeen += 1;
  hook.lastEvent = event;
  if (event == null || typeof event.displacement !== 'number' || !event.area || event.frame == null) {
    return { ok: false, fired: false, reason: 'incomplete-event' };
  }
  if (event.area !== 'belly') {
    return { ok: false, fired: false, reason: 'wrong-area' };
  }
  if (hook.threshold == null) {
    return { ok: false, fired: false, reason: 'threshold-owed', message: 'No measured belly-displacement threshold has been supplied by the deformation system yet — the hook will not fire on a guessed value.' };
  }
  if (event.displacement < hook.threshold) {
    return { ok: false, fired: false, reason: 'below-threshold', displacement: event.displacement, threshold: hook.threshold };
  }
  // The displacement event firing without her reaction does not count (§2c).
  if (!ctx.herReaction) return { ok: false, fired: false, reason: 'no-visible-reaction' };
  if (ctx.stage !== 'Frenzy' && ctx.stage !== 'Insatiable') {
    return { ok: false, fired: false, reason: 'stage-below-frenzy' };
  }
  if (!ctx.deepZone) return { ok: false, fired: false, reason: 'wrong-zone' };
  if (ctx.arousal !== 'full') return { ok: false, fired: false, reason: 'low-arousal-refused' };
  if (typeof attempt !== 'function') {
    return { ok: false, fired: false, reason: 'no-lust-engine-attached' };
  }
  const res = attempt(state, {
    deepZone: true, arousal: 'full', herReaction: true,
    displacementEvent: event,
  }, island);
  if (res.ok) hook.eventsFired += 1;
  return { ok: res.ok, fired: res.ok, reason: res.ok ? null : res.reason, result: res };
}
