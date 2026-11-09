# Interaction Matrix — state spectrum × interaction → involuntary threshold event

**What this is:** the engine-design spec for the owner's design statement of
2026-11-09: *biological states are a spectrum, not switches.* Gastric fill,
intestinal load, bladder fill, arousal, and exertion/fatigue are continuous
per-character state axes. Interactions do not carry their own outcomes — they
**read the current state**, and when a state variable crosses *her* profile's
threshold, the involuntary event fires. The same interaction at a different
point on the spectrum is a different event, or no event. That is the whole
design; this table is its index.

**Verification:** every row marked **WIRED** names an event that exists in the
landed engine source — checked 2026-11-09 by reading
`docs/build-a-bitch/biology-runtime/body-state.mjs` and
`docs/build-a-bitch/biology-runtime/organ-reactivity.mjs` on main. Rows the
engine does not yet implement are marked **SPEC-ONLY** and are never claimed
as wired. Terminology follows SYSTEMS-AND-DISPLAYS.md §2: these are
involuntary threshold events.

**Labels:** MEASURED / DERIVED / CONVENTION — see SYSTEMS-AND-DISPLAYS.md §3.

---

## The matrix

| # | State axis (continuous) | Interaction input | Involuntary event (engine name) | Gated by (profile fields) | Research basis | Label | Status |
|---|---|---|---|---|---|---|---|
| 1 | Gastric fill | Meal intake | `eat` → gastrocolic window opens (15–90 min) | `gastric_capacity_class`, transit fields | Gastrocolic reflex timing (fluids inventory §11 in engine comments) | MEASURED | WIRED |
| 2 | Gastric fill, post-meal window | (state only — clock) | `gastrocolic_urge` — amplified by fat/coffee content and her IBS-leaning draw | `bowel_variance`, `whole_gut_transit_h` | Gastrocolic window 15–90 min | MEASURED | WIRED |
| 3 | Gastric fill | Continued intake past comfortable capacity | `gastric_limit` — hard clamp + routing to the emetic pathway; `limit_refusal` where a stretch limit is met first | `gastric_capacity_class` (`source_field` on the event) | Stomach ~50 mL empty, ~1–2 L capacity (variation-science §3.1) | MEASURED | WIRED |
| 4 | Gastric / emetic state | Emetic stimulus train | `emetic_prodrome` (pallor, cold sweat, hypersalivation; emitter off) → `retch` (pressure event, **emitter = 0**) → `expulsion` (declining volumes, colour inherited + bile shift) → `emetic_refractory` | `gag_reflex_class`, `gag_threshold`, gastric fill state | Iqbal 2008: retch mean 69 / max 281 mmHg; expulsion mean 82 / max 290 mmHg; phase rule: retching expels nothing | MEASURED (velocity DERIVED 2–3 m/s) | WIRED |
| 5 | Intestinal load / transit phase | Arrival of residue packets at the rectum (clock + transit) | `bowel_urge` level *perception* → *urgency*; deferring fires `bowel_urge_faded` after 1–2 min; release = `bowel_release` (mass + Bristol form) | `bowel_events_per_week`, `stool_form_typical`, `anal_sphincter_tone_class` (urgency `source_field`, derived) | Rectal perception 11–68 mL; urge fades 1–2 min if deferred (fluids inventory) | MEASURED | WIRED |
| 6 | Rectal volume / pressure | Distension input (organ layer) | Pressure = resting + V / compliance (11.5 mL/mmHg) with stiffening tail; rapid crossing of 20 mL fires `rair-start` → IAS relaxation ~95% of its ~85% tone share → `rair-end` at 22–26 s; `rectal-motor-complex`, `gape-start/end` on the same clock | `anal_sphincter_tone_class` (her resting pressure) | Rao compliance 11.5 ± 4.6 mL/mmHg; RAIR threshold ~20 mL, ~95%, 22–26 s (organ-reactivity research) — constants live in `organ-reactivity.mjs` as `RECTAL_CONSTANTS`, all labelled MEASURED | MEASURED | WIRED |
| 7 | Sphincter fatigue (accumulates under sustained load) | Sustained strain / distension | `sphincter_fatigue_limit` — the limit event; baseline tone is **never permanently mutated** (no loosening accumulator exists, by design and by test) | `anal_sphincter_tone_class`, `pelvic_floor_tone_class` | Practice study: training is relaxation, not stretching; no evidence for a permanent-loosening accumulator | MEASURED (rule), CONVENTION (fatigue rate) | WIRED |
| 8 | Bladder fill | Time (fill 50–60 mL/h day, 20–30 night) | `bladder_urge` at her urge fraction → `bladder_full` → `void_involuntary` at her capacity — fires from state alone, whatever else is happening (24 h demo: Adri voided 05:09, 295 mL against her 320 mL limit) | `bladder_capacity_class` (`source_field`), `urge_threshold_fraction` | First sensation 150–200 mL; typical void 300–500 mL (variation-science §3.4) | MEASURED | WIRED |
| 9 | Bladder fill (high) | Mechanical/social triggers: cough, laugh, startle | `stress_leak` (small, tone-gated); `giggle_void` (case-literature route, low probability) | `pelvic_floor_tone_class` (`source_field` on `stress_leak`) | Stress-incontinence mechanics; giggle voiding = case literature only | MEASURED / CONVENTION (rate) | WIRED |
| 10 | Bladder state | Orgasm event | `squirt` — a **bladder-state event**: bladder fills during arousal and empties at the event (dilute urine + PSA fraction). Distinct event, distinct fluid: `female_ejaculate` (Skene glands, few mL, orgasm-locked) | bladder fill state at orgasm; profile fluid fields | Salama 2015 (bladder US series) — engine cites it on the event | MEASURED | WIRED |
| 11 | Arousal axis | Arousal onset | `lubrication_onset` at 10–30 s; vaginal compliance rises with arousal (`compliance01` in the organ layer — direction measured, magnitude a profile draw) | `compliance_arousal_delta`, lubrication fields | Response-cycle physiology; no validated arousal flow curve exists — volume stays a flagged design parameter | MEASURED (timing/direction), CONVENTION (volume) | WIRED |
| 12 | Arousal → orgasm | Orgasm trigger | `orgasm-start` → `pelvic-contraction` train (ONE pelvic generator: anal and vaginal waveforms synchronised 1:1, anal amplitude higher; intervals ~0.6 s lengthening ~+0.1 s; amplitude peaks ~7th–8th) → `orgasm-end`; `uterine-orgasm-sync`, `uterine-peristalsis` on the organ layer | reaction-profile orgasm fields | Bohlen contraction recordings; types I ~13 s / II ~50.6 s / none — all valid outcomes | MEASURED | WIRED |
| 13 | Exertion / fatigue axes | Sustained activity | `sweat_onset` — emotional sweat is the fastest involuntary response in the body (latency 1–3 s, palms/soles/axilla, temperature-independent); thermal sweat is a separate channel; fatigue accumulates to her ceiling and recovers at rest; exertion also floors arousal-linked state per the engine's applied-live rule | exertion/fatigue fields, sweat factors in profile modifiers | Fluids inventory (sweat latency); exertion as a live axis (owner law 2026-11-08) | MEASURED | WIRED |
| 14 | Bladder + bowel state (loaded) | Fear / startle input | `fear_evacuation` — modelled **low-probability / high-threshold only**; 25/25 sub-threshold probes in the engine demo are no-ops. There is no defensible pooled rate and the engine does not invent one | combined fill states vs high threshold | Fluids inventory §10/§11: no pooled rate exists | CONVENTION (bounded model) | WIRED |
| 15 | Cycle clock | (state only — clock) | `menses_start` (day 1, no voluntary control); `rem_vasocongestion`; `letdown` / `letdown_inhibited` (oxytocin reflex 30 s–2 min, inhibited by stress/pain) | cycle fields (24–35 d across roster) | Cycle + lactation physiology (fluids inventory) | MEASURED | WIRED |
| 16 | Secretions (slow axes) | Hormonal state only | Sebum changes on the **slow endocrine channel only** — there is no acute stress-sebum reflex, and the engine test-asserts none; `saliva_spill`, `tear_overflow` (reflex tearing ~100× basal) on their own triggers | endocrine/cycle fields | Fluids inventory: acute sebum claim excluded as unverified | MEASURED | WIRED |

## Owner-example rows — where the spectrum logic bites

| Owner example (2026-11-09) | Engine reading | Status |
|---|---|---|
| "She ate a lot / full bladder — careful, you might trigger that involuntary during play" | Rows 8 + 3 + 4: fill-driven events are tick-based and **not activity-gated** — a capacity or gastric event fires in whatever context the state is reached. This is wired by construction. | WIRED |
| "Bladder releasing … causing her to squirt or pee" at orgasm | Row 10 (squirt = bladder event at orgasm) and row 8 (void at capacity) are separate events with separate gates — the engine does not conflate them. | WIRED |
| "Full stomach and digested food in the lower intestine = messy during rectal play" | The shared rectal state (rows 5–7) means intestinal load is *in* the pressure/fatigue model. A dedicated **load-modified outcome table** for rectal interactions (load class × pressure class → modified event set) is not a separate implemented modifier in the source read for this spec. | SPEC-ONLY |
| Full stomach modifying the oral/gag pathway | The emetic pathway (row 4) reads gastric state; the gag threshold itself is a profile trait (`gag_threshold`, trait × state in the research). An explicit cross-term — gastric fill *raising gag sensitivity* as a computed modifier — was not found as a distinct coupling in the engine source. | SPEC-ONLY |

## Rules the matrix enforces

1. **No global outcome tables.** An interaction never maps directly to an
   outcome; it maps to state changes, and thresholds map state to events.
2. **Every event names its gate.** Wired events carry `source_field` (or the
   organ-layer constant set) so any behaviour can be traced to the profile
   value that allowed it.
3. **SPEC-ONLY rows are work orders, not claims.** Implementing one means:
   engine change + tests + this table updated in the same PR.
4. **Probability honesty.** Where the research gives no rate (fear voiding,
   coital leak — the engine models the latter as event-type-only), the model
   says so on the event itself. Invented rates are defects.

---

*Spec written 2026-11-09 by the wiring lane; engine facts verified against
main in the same run. Update rule: same PR as the engine change, or the row
is wrong.*
