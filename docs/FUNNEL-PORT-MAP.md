# Funnel-and-rod → Physics Playground PWA — Port Map

Every file under `src/` of
`mhvnsnt/Funnel-and-rod-fully-interactive-physics-biomechanics-simulator-`
(34 files) accounted for. New PWA homes:

- **`lab/lab-funnel.js`** — "Funnel Sandbox" lab: the sim, rebuilt as a
  sandbox (free viewport + spawning) instead of the React original's one
  locked scene (OrbitControls there: minPolar 45°, maxPolar just under the
  horizon, distance 1–30, FOV 40, `cameraLocked` — all lifted in this lab:
  polar 0..π, distance 0.5–60, restored on exit).
- **`lab/lab-autonomic.js`** — "Autonomic & Bio" lab: everything else.

Scale note: the React funnel is 6 units tall; the PWA funnel is 3, so the
plasticity threshold (`0.5 + plasticityLimit·1.0`) and tearing threshold
(default 1.25, slider 0.4–2.5) are the original lengths halved. All other
parameter names, defaults and formulas are the store's own.

| # | Funnel src file | PWA home | Status |
|---|---|---|---|
| 1 | `App.tsx` | PWA shell (`index.html` + `lab/lab.js` controller; its QuarantineBoundary ≈ lab.js try/catch lab entry) | superseded |
| 2 | `main.tsx` | `index.html` script tags | superseded |
| 3 | `index.css` | `styles.css` (existing PWA styles) | superseded |
| 4 | `components/AICopilot.tsx` | — | **documented exclusion**: a Gemini-API natural-language parameter tuner. Needs a paid API key + network; the PWA is offline-first vanilla JS with no key store. Its job (words → parameter sets) is partially covered by the labs' direct sliders. Revisit only if a key-backed proxy is ever added. |
| 5 | `components/AtmosphericController.tsx` | `lab/lab.js` scene lighting (hemisphere + key + rim, ACES via ModelPrep) | reduced: the 3 environment presets (cyberpunk/mono/laboratory) are visual-only and were not ported as a UI |
| 6 | `components/BiologicalControllers.tsx` | `lab/lab-autonomic.js` (hypothalamic/thermal/FACS/myotonia panels → drives + telemetry) | ported (panel UI → lab sliders) |
| 7 | `components/ControlsPanel.tsx` | `lab/lab-funnel.js` + `lab/lab-autonomic.js` `buildControls` | ported |
| 8 | `components/DeformableEnvironment.tsx` | `lab/lab-funnel.js` aperture ring + CPU SDF floor-indent disc (same `(1−d/r)²·r·0.4` max-blend field; GPU shader → CPU vertex pass) | ported |
| 9 | `components/HardCylinder.tsx` | `lab/lab-funnel.js` rods (drag claim, gravity fall, floor bounce −0.4, friction 0.8, radius/softness) | ported |
| 10 | `components/LoadingSpinner.tsx` | `lab/lab.js` loading bar | superseded |
| 11 | `components/Scene.tsx` | `lab/lab-funnel.js` workspace + `lab/lab.js` scene; its locked OrbitControls are the bug this port fixes | ported + fixed |
| 12 | `components/SoftFunnel.tsx` | `lab/lab-funnel.js` soft funnel (mass-spring to rest, plasticity yield, tearing, volume-preservation push, grip collision, stress color flush #ff2255→#00ffcc, torn #111111) | ported |
| 13 | `components/TelemetryHUD.tsx` | `lab/lab-autonomic.js` telemetry line (HR, saturation, heat, chest, resp, O₂, bruise) | ported |
| 14 | `components/TelemetryUI.tsx` | `lab/lab-funnel.js` telemetry line (strain, vol Δ, contacts, rods, balls, fps) | ported |
| 15 | `hooks/useAutonomicSystem.ts` | `lab/lab-autonomic.js` `update` (saturation fast-rise/slow-decay lerps, heat + evaporative cooling, respiration & HR targets — original formulas) | ported |
| 16 | `hooks/useVolumetricBulge.ts` | `lab/lab-autonomic.js` blob bulge + funnel soft-sphere squash | reduced: original drives shader `bulgeCenters` uniforms; PWA r147 materials here use the same proximity/pressure math on mesh scale instead |
| 17 | `services/AutonomicFACSController.ts` | `lab/lab-autonomic.js` `applyEmotion` via `lab/core/face.js` | ported |
| 18 | `shaders/spatialHash.wgsl` | `docs/BLENDER5-STACK.md` #10 (WebGPU compute path) | documented: not executed — the PWA's vendored three r147 has no WebGPU compute; CPU fallback is the labs' direct loops. Verbatim WGSL stays in the Funnel repo for the WebGPU upgrade |
| 19 | `store/db.ts` | `local-models.js` (existing PWA IndexedDB model storage) | already covered |
| 20 | `store/hypothalamicController.ts` | `lab/lab-autonomic.js` (clock/saturation drive folded into the autonomic update) | ported |
| 21 | `store/physicsStore.ts` | parameter sets in `lab/lab-funnel.js` (`P`) + `lab/lab-autonomic.js` (`S`): stiffness 0.15, damping 0.85, plasticityLimit 0.5, volumePreservation 0.7, surfaceGrip 0.8, hyperElasticity 0.5, tearingThreshold, cylinderRadius/Softness, fluidMode/fluidPressure/fluidViscosity, entity fields, panic/aggression/reactionSpeed/willpower, jiggleAmplitude | ported |
| 22 | `utils/AutoBoneMapper.ts` | `lab/core/rig.js` + `lab/lab-rig.js` (existing automatic bone mapping) | already covered |
| 23 | `utils/HematomaCanvas.ts` | `lab/lab-autonomic.js` bruise diffusion grid | reduced: 1024px GPU render-target → 32×32 CPU diffusion, same accumulate/diffuse/fade math; drives blob tint + Funnel tint via `Lab.funnel.setBruise` |
| 24 | `utils/audio.ts` | `lab/lab-autonomic.js` (respiratory oscillator tied to chest volume, impact hook `window.__funnelAudio`) | ported in part: formant-by-jawOpen is covered by the audio-driven viseme path in `lab/lab-face.js`/`core/face.js`; Doppler shift not ported (documented minor) |
| 25 | `utils/audioAnalyzer.ts` | `lab/core/face.js` `estimate()` (F1/F2 formant analysis) | already covered |
| 26 | `utils/emotionParser.ts` | `lab/lab-autonomic.js` `EMOTIONS` presets + asymmetry engine (non-dominant side −5–10%) applied through FaceCore morph resolution | ported |
| 27 | `utils/fleshShader.ts` | vertex-color stress flush in `lab/lab-funnel.js` + material tint in `lab/lab-autonomic.js` | reduced: the full GLSL skin shader (subsurface uniforms) is not portable to the vendored r147 UMD materials in this lane; visual result approximated by the original's own vertex-color path |
| 28 | `utils/fractureSync.ts` | tearing in `lab/lab-funnel.js` (torn vertices: gravity + black, constraint effectively broken) | reduced: `splitVerticesOnTear` mesh-splitting not ported — the PWA funnel geometry is a welded single surface and split topology would break its index; documented |
| 29 | `utils/neurologicalRouter.ts` | `lab/lab-autonomic.js` saturation rise/decay rates (its latency-queue effect on autonomic response) | reduced: the message-queue itself is not ported; its observable behavior (fast sympathetic rise, slow parasympathetic decay) is |
| 30 | `utils/proceduralAudio.ts` | `lab/lab-autonomic.js` `playImpact` (E=½mv², 50 ms throttle, bone/flesh timbres, mute-by-default toggle) | ported |
| 31 | `utils/proxyGenerator.ts` | `lab/lab-funnel.js` model stand-in (bounding-sphere physics proxy of the loaded model) + `lab/core/model-prep.js` | already covered / ported |
| 32 | `utils/vault.ts` | `local-models.js` + service-worker cache (existing PWA asset storage) | already covered |
| 33 | `workers/hiveMind.worker.ts` | `lab/lab-autonomic.js` `behaviorJitter` (stress → panic past threshold × aggression) | ported to main thread; off-thread pattern documented in BLENDER5-STACK #9 |
| 34 | `workers/physics.worker.ts` | — | documented: PWA labs integrate on the main thread (60 Hz substeps); per-vertex structured-clone at 60 Hz outweighed the gain on touch devices. Worker/WASM offload path is BLENDER5-STACK #9/#4 |

**Coverage: 34/34 files accounted for** — 15 ported, 4 already covered,
4 superseded by the PWA shell, 11 reduced or documented with the reason
stated in their row (#4, #5, #16, #18, #23, #24, #27, #28, #29, #33,
#34). None silently dropped.
