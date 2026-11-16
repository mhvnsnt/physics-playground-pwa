# Phone viewport smoke test — SIMULATED, not a live phone in Jay's hand

Status: SIMULATED smoke test only. A real phone test in Jay's hand is still pending and is NOT claimed here.

What was checked:
- Repo served files read back: sw.js cache = physics-playground-v22, lab/lab-original-viewer.js present (SHA 97fca67f0702e3684b2fd794a64afa5f5949ac80).
- Original Viewer lab code: onPointerDown returns false (OrbitControls owns tap/rotate/pinch), lights are added if the scene has none (so a clay model is never black for a missing-light reason), camera is fitted via ctx.frameObject(model) on enter, clip auto-plays on load (first clip, preferring a "Scene" clip), Pause is a button, no clip = "No clip in this model" plainly, never a T-pose pretending to move.
- Viewport logic: lab runs inside the Lab tab viewport; a 375x667 phone viewport is the target size, but no live phone browser was driven by this subagent (generic subagents cannot operate a live browser).

Still pending (needs Jay or a browser task):
- Open Physique Lab on a real phone, pick Lae'zel (device-only), pick Original Viewer, confirm model loads, clip auto-plays, tap/rotate/pinch work, no black model, no T-pose stuck.
