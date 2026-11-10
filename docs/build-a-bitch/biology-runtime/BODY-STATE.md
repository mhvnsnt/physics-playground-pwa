# BODY-STATE ENGINE — the working body-state runtime (BIOLOGY-SYSTEM §3 + §7)

**Status: LANDED (2026-11-09).** The design in `docs/build-a-bitch/BIOLOGY-SYSTEM.md`
is now running code. One engine instance per character, instantiated from her
`biology-profile/v1` JSON — no per-character constants, no global capacities.

| File | Role |
|---|---|
| `biology-runtime/body-state.mjs` | The engine: `createBodyState(profile, opts)` |
| `biology-runtime/demo-body-state.mjs` | 24 h Adri vs Megami timelines + gag probe (`node docs/build-a-bitch/biology-runtime/demo-body-state.mjs`) |
| `tests/biology-runtime.test.mjs` | 36 checks: limits, gastrocolic, urge fade, exertion, emetic phase rule, organ consumption, 24 h divergence |
| `biology-runtime/fluid-appearance.mjs` | Appearance layer the engine imports: excretory events carry an `appearance` payload; `state().fluid_appearance` exposes the live read (contract: FLUID-VARIANCE-SPEC.md §7) |

## Owner rule, structural (2026-11-08 23:31 CST)

*"It varies per bitch per how her body is set up and her biological limits and
exertions."* (1) **Limits are per-character data** — `deriveLimits(profile)`
computes every enforced ceiling from her fields (gastric, bladder, rectal —
derived from her anal tone × transit against cited anchors — gag, fatigue).
When a state reaches her limit, the limit event fires and state clamps; the
engine never silently exceeds a profile limit. (2) **Exertion is a live axis**
— `exertionMods` rescales gastric emptying, transit, urine production, thermal
sweat (rate + latency) and fatigue accumulation in real time from
`state.exertion`, floored by her activity class.

## Event model

`tick(dtMinutes, inputs)` advances the clock and returns the events emitted in
that tick; all events also accumulate in `body.events` as
`{ t_h, type, subject, ...payload }`, and limit/reflex payloads name their
`source_field` so any timeline line traces back to the profile field that
caused it. Voluntary gates are explicit calls (`voidBladder`, `releaseBowel`,
`deferBowel`); involuntary routes are stimulus calls (`applyGagStimulus`,
`applyAbdominalSpike`, `applyLaughter`, `applyFright`, `applyOrgasm`,
`applyStretch`, `applyStrain`, `applySocialTrigger`, `applyIrritant`,
`applyLactationCue`). Key semantics, all research-bound:

- **Gastrocolic coupling** — meals ≥300 mL open a 15–90 min window (strongest
  after the first meal; fat, coffee, and an IBS-leaning health flag amplify)
  during which rectal sensitivity rises and `gastrocolic_urge` fires.
- **Urge fade** — a deferred rectal urge drops back after ~1–2 min (rectal
  accommodation); it is a fade, not a release, and can re-fire.
- **Bladder** — 50–60 mL/h day / 20–30 night baseline scaled by her
  urine-rate field and hydration; urge at her `urge_threshold_fraction` of
  capacity; at capacity the reflex voids (`void_involuntary`).
- **Emetic machine (§7)** — prodrome (pallor, cold sweat, hypersalivation) →
  retch → expulsion → clearance → 30 min refractory. Phase rule enforced:
  every `retch` event carries `emitter_ml: 0`. Expulsion volumes are bounded
  by her actual stomach fill, decline steeply across the series, inherit the
  stomach-contents colour (bile shift as solids run out), and carry the
  stream velocity labelled `DERIVED` (2–3 m/s — exit velocity was never
  measured; GAG-VOMIT-SCIENCE §5).
- **Squirt ≠ ejaculate** — squirting is a bladder-state event (the bladder
  that filled during arousal empties; Salama 2015 ultrasound), modelled only
  when a scene enables it; female ejaculate is a separate few-mL Skene event
  at orgasm.
- **Fear voiding** — low-probability / high-threshold only (near-full bladder
  AND rectal urgency AND a probability roll). The literature conflicts
  irreconcilably; no fixed percentage is modelled anywhere.
- **Sebum** — a slow endocrine variable. Stress and exertion never move it;
  the acute stress-sebum claim was checked and excluded in the fluids
  inventory.
- **Fluid appearance** — excretory events carry computed `appearance`
  payloads (colour/consistency from her state, profile and recent
  pigment inputs) via `fluid-appearance.mjs`; meals may declare
  `pigments[]`, which age on the engine's pigment clock and tint later
  outputs. Spec + wiring contract: `docs/build-a-bitch/FLUID-VARIANCE-SPEC.md`
  §7. The separate `materials.mjs` descriptor layer
  (BIOLOGICAL-MATERIALS.md) is NOT part of the engine's payload path —
  it serves the sweep and tests. (Added 2026-11-09, docs
  reconciliation.)
- **Lubrication** — onset delay is hers (10–30 s population window); the gain
  is a DESIGN parameter (no validated arousal flow curve exists) and is
  labelled as such on the `lubrication_onset` event. REM-sleep vasocongestion
  fires without desire — physical signs are never coded as desire/consent
  (concordance r≈0.26).

## Organ-layer consumption

The engine consumes the landed organ layer (PR #84) through its documented
interface — it does not rebuild or edit it. Each body constructs
`VaginalCanal`, `RectalCanal` and `Uterus` from the same profile; every tick
feeds them named stimuli (arousal; rectal fill as `distendMl`; the engine's
cycle phase mapped to the uterus phase vocabulary), and `applyOrgasm` starts
the canal's ONE pelvic contraction train and the uterus sync event. Discrete
organ events merge into the body log with `via: 'organ-reactivity'`;
continuous organ clocks (uterine peristalsis, rectal motor complexes) are
tallied in `state().organ_clock_counts` instead of flooding the log. Organ
snapshots are exposed at `state().organs` and the live instances at
`body.organs` for scenes/renderers.

## Extreme-tail policy (owner direction 2026-11-08 23:52 CST)

"Take our models in game to extremes biologically with real extreme
biological results and reactions." Per-character limits **accept
extreme-tail profile values**: no engine code clamps a profile value
to a population median or a typical range. `deriveLimits` validates
only against the absolute measured human envelope (`HUMAN_ENVELOPE`)
and **flags, never rejects**: `limits.flags` carries
`beyond-typical` entries (inside the envelope, outside the typical
band) and `beyond-envelope` entries (outside the measured envelope —
accepted as data, flagged for review). Rectal limits derive from her
tone × transit with no output clamp; the fatigue ceiling is her tone,
unclamped; consequence behaviour at her limit (pressure curves,
reflex events, fatigue dynamics) reads from profile / organ-layer
parameters, so measured extreme-expansion envelopes land as profile
data with no engine changes. Test section (m) asserts the behaviour:
a 1100 mL-bladder / 2600 mL-gastric / 180 mmHg-tone profile runs
unclamped and flagged, and never reflex-voids at a typical girl's
overflow point.

## Provenance

The engine logic was salvaged from the previous runtime lane's
`lab/lab-biology.js`, which died in a daemon restart before it could land;
this PR is its ESM port into the `biology-runtime/` layout, plus the
organ-consumption wiring, the clock-tally treatment, tests, demo and this
doc. Population anchors are cited inline as `INV §n` (bodily-fluids
inventory) and `GAG-RESEARCH §n` (GAG-VOMIT-SCIENCE.md); anchors scale her
profile fields — they are never per-character limits by themselves.

## Live wiring (2026-11-09)

The engine is wired into the live Physique Lab build as the
**Biology — Body State** lab (`lab/lab-biology.js`, registered in the
Lab picker + `MODEL_LABS`, loaded via the PerfLoad `biology` group,
cache v67). The lab dynamically imports `body-state.mjs` and
`deformation.mjs` from this folder — the modules stay the single
source of truth; the lab holds no physiology of its own. In the live
build: picking a roster model loads her profile by name; the engine
ticks with pause/play and 1/10/60 min-per-second speeds; the docked
panel shows her fills against her own limits, exertion, fatigue,
sweat, heart rate, respiration, the emetic machine state, and an
event log whose limit/reflex lines name their `source_field`. Model
drives are limited to what the rig honestly carries: the deformation
module's focal abdominal bulge drives a bulge/belly morph where one
exists, the engine `face_stack` drives FaceCore-resolved ARKit morphs
(jaw bone fallback), and the chest/spine bone breathes at the
engine's respiration rate. Missing channels are named on screen as
gaps — never faked, never silently substituted. A profile switcher
runs any of the 46 profiles in explicitly labelled comparison mode,
and a built-in runner executes the same 24 h schedule as
`demo-body-state.mjs` on two profiles and prints the divergence.
Wiring-level checks: `tests/biology-wiring.test.mjs`.
