// Build 5: VR presence on the phone. WebXR is a browser standard, not a
// download: if the browser offers immersive-vr, offer it; otherwise stay in
// flat phone mode. Nothing here claims a headset was tested. Comfort rules
// are part of the state: vignette on move, snap-turn option, seated mode,
// and a stop button that always works.
'use strict';
function detectVR(env) {
  // env is injectable so Node tests can pass a fake navigator without a browser.
  const nav = (env && env.navigator) || (typeof navigator !== 'undefined' ? navigator : null);
  if (!nav || !nav.xr || typeof nav.xr.isSessionSupported !== 'function') {
    return { available: false, mode: 'flat', reason: 'no WebXR navigator in this environment' };
  }
  return { available: 'unknown-until-checked', mode: 'flat', reason: 'call checkSession(env) in a real browser' };
}
async function checkSession(env) {
  const nav = (env && env.navigator) || (typeof navigator !== 'undefined' ? navigator : null);
  if (!nav || !nav.xr) return { available: false, mode: 'flat' };
  try {
    const ok = await nav.xr.isSessionSupported('immersive-vr');
    return { available: !!ok, mode: ok ? 'vr-ready' : 'flat' };
  } catch (e) { return { available: false, mode: 'flat', error: String(e && e.message || e) }; }
}
function comfortDefaults() {
  return { vignetteOnMove: true, snapTurn: true, snapTurnDegrees: 30, seatedMode: false, movement: 'teleport', stopAlwaysAvailable: true };
}
function vrSessionState(action, state) {
  const s = state || { mode: 'flat', comfort: comfortDefaults() };
  if (action === 'enter-vr' && s.vrReady) return { ...s, mode: 'vr' };
  if (action === 'enter-vr' && !s.vrReady) return { ...s, mode: 'flat', lastError: 'VR not ready on this device/browser' };
  if (action === 'stop') return { ...s, mode: 'flat' };
  if (action === 'toggle-seated') return { ...s, comfort: { ...s.comfort, seatedMode: !s.comfort.seatedMode } };
  return s;
}
module.exports = { detectVR, checkSession, comfortDefaults, vrSessionState };
