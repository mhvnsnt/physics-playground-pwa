// Build 9: video-viewer motion notes -> animation template.
// The PWA video viewer watches a whole video and writes time-stamped notes.
// This file turns those notes into a template (keys + gaps, loop check):
// a note at time t with a pose name becomes a key; the template starts and
// ends on the same pose if it is a loop, otherwise it is a one-shot.
'use strict';
function notesToTemplate(notes, { loop = true } = {}) {
  if (!Array.isArray(notes) || notes.length === 0) return { ok: false, error: 'notes[] required' };
  const keys = notes.map((n) => ({ time: n.time, pose: n.pose })).sort((a, b) => a.time - b.time);
  if (loop && keys[0].pose !== keys[keys.length - 1].pose) {
    keys.push({ time: keys[keys.length - 1].time + 0.2, pose: keys[0].pose });
  }
  return { ok: true, template: { loop, keys, duration: keys[keys.length - 1].time } };
}
module.exports = { notesToTemplate };
