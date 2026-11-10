# BIOLOGY IN ACTION — LIFE CUT

A 61.2 s, 30 fps validation film (1,836 frames, 600×600) for the landed
biology engines. A non-sexual life-sim day — eating, exercise, illness, a
road trip — simulated live by the engine modules and rendered on Adri's
rig; every number on screen is a module output, every limit is the
profile's own. The final segment validates the distension system as a
clinical instrument (schematic traces only, no body display).

Film: `biology-in-action-life-cut.mp4`
Timeline source: `sim-life.mjs` → `timeline.json` (deterministic; no RNG)
Renderer: `www/index.html` (three.js page, driven frame-by-frame by
`capture.py`, Playwright + CDP screenshots, resumable)

## What it proves, per system

- **body-state (`../biology-runtime/body-state.mjs`)**
  - S1 meal: gastric fill peaks 619 mL (her comfort 800), satiety tracks,
    gastrocolic urge fires after the meal.
  - S2 workout: exertion axis drives heart rate (peak 126 bpm),
    respiration, thermal sweat onset event, fatigue — all engine outputs.
  - S3 illness: the emetic machine's phase discipline — prodrome first,
    4 retches that expel NOTHING (63/75/83/72 mmHg), then the engine's
    declining expulsion series (716 → 129 → 42 mL, colour from her stomach
    contents), then refractory. Nothing forced; a stomach bug.
  - S4 road trip: bladder urge and full events fire at HER thresholds;
    fill peaks 295 mL of her 320 mL capacity and is held below capacity —
    no involuntary void. At the rest stop the door closes; the engine's
    voluntary void (272 mL) is then displayed as its record — bladder
    24 mL, urgency 8%, back on the road. Shown as a number, not a scene.
- **deformation (`../biology-runtime/deformation.mjs`)** — S1: belly
  protrusion is the module's own displacement (peak 12.6 mm from gastric
  fill); the shirt mesh follows the same number.
- **organ-reactivity (`../biology-runtime/organ-reactivity.mjs`)** — S6
  clinical distension lab, full-screen instrument view: balloon ramp /
  hold / release with the rectal pressure trace, RAIR firing at ~20 mL,
  compliance curve derived from the trace against her profile markers
  (first sensation 48 mL · urge 239 mL · max tolerated 478 mL),
  accommodation creep, recovery to her 48 mmHg resting baseline — then
  the standard balloon expulsion test: expelled at 30 s, inside the
  60 s clinical window, coordination read from the module's release state.
- **Profile divergence (S5)** — the identical sick-day schedule run under
  Megami's profile on the same rig: 0 emetic events (her vomit threshold
  0.78 vs Adri's 0.45 — the same rich meal never engages her emetic load),
  bladder peaks 277 mL of her 420 mL. Different profile, different day.
- **tissue-response (`../biology-runtime/tissue-response.mjs`)** — ships
  in the engine set but is NOT exercised by this cut; no claim is made
  for it here.

## Segments

| Frames | Segment |
|---|---|
| 0–17 | Title card |
| 18–287 | 1 · BIG MEAL → FULL |
| 288–545 | 2 · WORKOUT → EXERTION |
| 546–935 | 3 · STOMACH BUG → VOMIT |
| 936–1295 | 4 · ROAD TRIP → BLADDER LIMIT (door beat 1236–1259; bathroom resolution — the void as an engine record — 1260–1295) |
| 1296–1535 | 5 · PROFILE SWAP — MEGAMI PROFILE |
| 1536–1835 | 6 · CLINICAL DISTENSION LAB (instrument view; BET from frame 1746) |

The bathroom resolution beat (frames 1260–1295) was added 2026-11-09 on
the owner's steering: the workspace plan already carried the urgency arc
and the closed rest-stop door, but the void existed only in the sim's
text report. The beat displays it in the film's own telemetry register —
urgency → sitting-out the wait behind a closed door → release recorded
as a number → the day continues. No explicit display version exists in
this film; per the owner's split, those are proven in the game build.

## Provenance / reproduction

- The engine modules the film ran against are byte-identical to the ones
  already landed in `../biology-runtime/` (md5: body-state
  f25a4681820f9b309ac5ac19812a91bb, deformation
  ebd288c6622301448631fd22b8c2b9d6, organ-reactivity
  124b915fc4ed4a061ae9c9a11daee09c, tissue-response
  4936b770f58852f11c3538dc17e75271) — they are referenced, not duplicated.
- `profiles/` holds the exact engine-input profiles `sim-life.mjs`
  consumed (adri-profile.json md5 89bdc372a078fa5ffd28979bf3ae916a,
  megami-profile.json md5 9d1cce0d2d7cf82133f2ec3446d9e9e4).
- `sim-life.mjs` as landed imports `../engine/*.mjs` + `../engine/*.json`
  (its workspace layout). To re-run: place it one level below a folder
  `engine/` containing the four `biology-runtime` modules and the two
  profiles from `profiles/`, run `node sim-life.mjs`, copy the emitted
  `timeline.json` beside `www/index.html`, serve `www/`, run
  `python3 capture.py`, then encode the PNG sequence at 30 fps.
- Renderer support files used but not duplicated here (standard libs +
  the render model): three.min.js md5 ac4679b19c6ac6b2827182dc0c988471,
  GLTFLoader.js md5 49349ab2be57eea83be45c74e4dc4087, fflate.min.js md5
  aaea4e81b1ac4fd40187192d38bc66da, Adri_small.glb (14 MB render model)
  md5 8aa8d395117e7a6e26edb12fbaae8e53.
