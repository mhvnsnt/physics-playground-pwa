// Build 2: Studio timeline + life-sim day = a living day replay.
// The life-sim day (clock -> schedule -> needs -> Smart slots -> bonds) is
// turned into studio timeline events, so a day can be watched back, posed,
// and saved as a scene. No new system: it only reads the day the life-sim
// already produced.
'use strict';
function dayToTimeline(day) {
  if (!day || !Array.isArray(day.hours)) return { ok: false, error: 'day needs hours[]' };
  const events = [];
  for (const h of day.hours) {
    if (h.action) events.push({ time: h.hour, action: h.action, place: h.place || null, with: h.with || null });
  }
  return { ok: true, events, scene: { format: 'physique-lab-scene-v1', events } };
}
function replayAt(timeline, hour) {
  const ev = timeline.events.filter((e) => e.time <= hour);
  return ev.length ? ev[ev.length - 1] : null;
}
module.exports = { dayToTimeline, replayAt };
