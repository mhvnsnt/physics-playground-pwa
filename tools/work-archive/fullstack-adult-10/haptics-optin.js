// haptics-optin.js — opt-in local haptics STUB, NOT RUN, NO DEVICE TESTED.
// DEFAULT: enabled = false. No device is touched unless the user turns
// this on in the lab AND a local device is already paired by the user.
// Mapping: physicsAmplitude (0..1, from a named jiggle chain) ->
// intensity = min(physicsAmplitude, 0.5) — hard cap, never full power
// from a physics spike. Sudden events are rate-limited.
// Transport: LOCAL ONLY (local Intiface engine / local Lovense Connect).
// Cloud/server APIs are NOT used. If the local engine is absent, no-op.
// No credential, token, or device id is stored in this file.
export const haptics = {
  enabled: false,
  intensityCap: 0.5,
  enable() { this.enabled = true; },
  disable() { this.enabled = false; },
  levelForAmplitude(amplitude) {
    if (!this.enabled) return 0;
    const a = Math.max(0, Math.min(1, amplitude || 0));
    return Math.min(a, this.intensityCap);
  },
};
