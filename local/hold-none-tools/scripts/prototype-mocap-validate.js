'use strict';
/**
 * STATUS: PROTOTYPE — honest label, do not present as finished.
 * prototype-mocap-validate.js — validate BEFORE you retarget.
 *
 * Pattern pulled from: Bannon tools/mocap_ingester/validate_retargeting.py
 * (validate-then-retarget order), rebuilt here in original code.
 * Rule: a clip with the wrong joint count, a NaN, or a silly frame rate
 * never reaches the retargeter — it is rejected here with a reason.
 * What it is NOT: a BVH/FBX reader, a retargeter, or a licence check.
 * A clip still needs its own licence read before it is used (a file name
 * alone proves nothing — see communities-pullin.md).
 */
function validateFrames(frames, { jointCount, fps }) {
  const errors = [];
  if (!Array.isArray(frames) || frames.length === 0) errors.push('no frames');
  if (typeof fps !== 'number' || fps < 24 || fps > 240) errors.push(`bad fps: ${fps}`);
  (frames || []).forEach((frame, i) => {
    if (!Array.isArray(frame)) { errors.push(`frame ${i}: not an array`); return; }
    if (frame.length !== jointCount) errors.push(`frame ${i}: joint count ${frame.length}, expected ${jointCount}`);
    for (const v of frame) {
      if (typeof v !== 'number' || !Number.isFinite(v)) { errors.push(`frame ${i}: non-finite value`); break; }
    }
  });
  return { ok: errors.length === 0, errors };
}

// Map a validated frame (flat numbers) onto named joints, in map order.
function mapJoints(frame, jointNames) {
  const out = {};
  jointNames.forEach((name, i) => { out[name] = frame[i]; });
  return out;
}

module.exports = { validateFrames, mapJoints };
