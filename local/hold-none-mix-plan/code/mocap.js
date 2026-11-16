// Free mocap wiring: validate BEFORE retarget (same order as Bannon's
// mocap_ingester and tools/prototype-mocap-validate.js). A clip is a list of
// frames; each frame is a map of joint -> [x,y,z]. Bad data is rejected with
// a reason, never retargeted. Licence of a clip is still checked by hand at
// download time: Mixamo / CC0 / Jay's own only. A filename proves nothing.
'use strict';
function validateClip(clip, expectedJoints) {
  if (!clip || !Array.isArray(clip.frames) || clip.frames.length === 0) return { ok: false, error: 'clip needs frames[]' };
  if (!Number.isFinite(clip.fps) || clip.fps <= 0 || clip.fps > 240) return { ok: false, error: 'clip needs a sane fps' };
  for (let i = 0; i < clip.frames.length; i++) {
    const frame = clip.frames[i];
    for (const joint of (expectedJoints || [])) {
      const v = frame[joint];
      if (!Array.isArray(v) || v.length !== 3 || v.some((n) => !Number.isFinite(n))) {
        return { ok: false, error: `frame ${i} joint ${joint} is missing or not finite [x,y,z]` };
      }
    }
  }
  return { ok: true, frames: clip.frames.length, durationSeconds: clip.frames.length / clip.fps };
}
function clipToTemplate(clip, joints) {
  const v = validateClip(clip, joints);
  if (!v.ok) return v;
  // A template is keys + gaps: keep every Nth frame as a key, note the rest.
  const keys = clip.frames.filter((_, i) => i % 6 === 0);
  return { ok: true, template: { fps: clip.fps, keyCount: keys.length, frameCount: clip.frames.length, joints } };
}
module.exports = { validateClip, clipToTemplate };
