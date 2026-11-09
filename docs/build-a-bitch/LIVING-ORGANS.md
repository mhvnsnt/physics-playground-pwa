# LIVING ORGANS + TISSUE RESPONSE — active organ systems, deformation, bruising

**Status: LANDED as standalone modules (2026-11-09).** Owner order
2026-11-08 23:22–23:23 CST: organs living and active — rectum, vaginal
canal, uterus reacting to stimuli — clinical, experimental, scientific;
bruising realistically; deformation (stretching/bulging) as physics.

These modules are **standalone**: the body-state runtime (BIOLOGY-SYSTEM §3)
consumes them through the interfaces below. Nothing here imports the
runtime, and the runtime needs no edits to use them.

| File | Module |
|---|---|
| `biology-runtime/organ-reactivity.mjs` | Organs: pelvic contraction train, vaginal canal, rectal/anal canal, uterus |
| `biology-runtime/tissue-response.mjs` | Bruising (stochastic forensic machine) + mucosal petechiae |
| `biology-runtime/deformation.mjs` | Viscoelastic wall, focal abdominal bulge, throat deformation |
| `tests/biology-organs.test.mjs` | 39 checks: orgasm coupling, distension session, 21-day bruise, deformation |

## Interface contract (all organs)

```js
organ.tick(dtSeconds, stimuli) -> events[]   // stimuli are named per organ
organ.getState() -> plain object             // renderers/scenes read this
```

Stimuli vocabulary: `arousal01`, `squeeze01`, `distendMl`, `orgasmPattern`
(`'I' | 'II' | 'none'`), `orgasmActive`, `gapeMode` (`'passive'|'active'`).
Parameters come from her `biology-profile/v1` JSON (resting anal pressure,
pelvic squeeze, lubrication onset/gain, compliance delta, cycle length) or
from the cited population constants in each file. Per-character individuality
is preserved: Adri (resting 48 mmHg, squeeze 22 cmH2O, dry-leaning) and
Megami (high lubrication gain, squeeze 52) run the same code to different
bodies.

## Module 1 — organ reactivity

**Orgasm is ONE generator.** Bohlen's instrumented data: anal and vaginal
contraction waveforms synchronise 1:1, same count, anal amplitude higher.
`PelvicContractionTrain` is the single clock; each organ reads it with its
own gain. Intervals start ~0.6 s and lengthen ~+0.1 s per contraction
(the flat 0.8 s figure is Masters & Johnson's uninstrumented observation,
kept as a label only). Amplitude peaks ~7th–8th contraction. Pattern types:
I (~13 s regular), II (~50.6 s, irregular tail), and `none` — 2/11 women
showed no regular contractions despite reported orgasm; that is a valid
profile outcome, not an error. Uterus sync is an **ASSUMPTION** (never
measured simultaneously — Meston) and every uterine orgasm event says so.
The orgasm "insuck" claim is **CONTESTED** (evidence favours little/no
role) — exposed as a flag, never a mechanism. Uterine orgasm pressure is
**SINGLE-SOURCE** (Fox 1970, n=1).

**Uterus** peristalsis by cycle phase (cine-MRI meta, n=365): menses
0.33–3.0/min fundus→cervix @13.6 mmHg; late follicular 3–6/min
cervix→fundus @2.9 mmHg; late luteal 0.8–1.8/min. Resting IUP ~18 mmHg,
amplitude ~86 (36–156). Oxytocin 2.5→4.4 pg/mL at orgasm, elevated at
5 min, baseline ~30 min. Position recovery 3–4 min (displacement UNMEASURED).

**Vaginal canal**: HPZ ~31 mmHg rest / ~50 squeeze (Guaderrama; device
frames never mix — Peritron cmH2O stays on its own scale). Lubrication
onset from her profile (10–30 s population window), tenting from her
aroused length gain, resolution clocks PARTIAL (M&J: platform 5–10 min,
colour/rugae 10–15 min, full 15–30 min with orgasm vs 2–6 h without).

**Rectal canal**: resting/squeeze from her profile; IAS ~85% of resting
tone; RAIR at ~20 mL threshold, ~95% IAS relaxation, 22–26 s duration;
compliance 11.5±4.6 mL/mmHg (Rao), capacity 200–500 mL @40 mmHg
non-linear; motor complexes 2–3/min; fatigue — squeeze increment decays
within 20 s, voluntary ceiling ~3 min, recovery beyond 60 s rest
UNMEASURED (modelled conservatively, flagged).

**Training is relaxation, not stretching** (practice study 2026-11-09):
the internal sphincter releases after 30–90 s of stillness; capacity
progression is a per-character **relaxation-skill curve**, never tissue
permanently stretching. **HARD RULE: there is no permanent-loosening
accumulator** — no source supports one; long-term manometry conflict
(Miles vs Chun) reads as learned relaxation. Baseline resting pressure is
never mutated by a session (test-asserted). Size ladder documented in
code (start Ø 2–2.5 cm → large 4.5–6 cm; fist class = palm circumference
18.7 cm F / 21.2 cm M, ANSUR II).

**Gape** is state with a mode: PASSIVE (residual relaxation) vs ACTIVE
(produced on cue) — visually identical, functionally opposite. Timing is
two-component decay: peak τ≈20–60 s **[INFERENCE — no measured gape
timing exists]**, residual ~2 h **[LORE]**. Both labels ship in the events.

**BDSM state model** (exported as `CONTROL_LAYERS`): (1) performed
resistance = theatre; (2) performed loss-of-control = skilled relaxation
(more control); (3) real reflex loss = RAIR, fatigue, orgasmic train.
Only layer 3 is physiology.

## Module 2 — tissue response

**Bruising is a stochastic state machine, deliberately NOT a colour
chart.** Langlois & Gresham (369 bruises): the only definite rule is
yellow ⇒ >18 h — encoded as the machine's single hard constraint.
Maguire's systematic review: clinicians age bruises to 24 h with <40%
accuracy; colour ageing "has no scientific basis" as a clock. So phase
windows (red → blue/purple; green, yellow, brown as breakdown branches)
are jittered ±50% per bruise, and **haemosiderin (brown) is a parallel
branch**, not a sequence end (research correction 2026-11-09). Deep
bruises surface 1–2 days late or never; on dark skin early phases are
invisible and tenderness precedes visibility (both encoded). Capillary
failure ~85 kPa is an FE model estimate, flagged. Repeat impacts
**superpose** — cumulative dose-response is UNMEASURED and no multiplier
is invented. Resolution ~14–21 days.

**Petechiae** are the negative-pressure sibling with a verified gate:
palatal lesions need forceful contact **plus** negative pressure —
adult oral suction alone (−31…−90 mmHg, straw tasks) is below dose and
produces nothing in this model. Lesions appear ~2 days post-event, peak
days 2–5, resolve <7 days (≤2 weeks series); mucosal marks skip the
skin green/yellow stages. Skin suction values (cupping: −300 mmHg ×
5 min → petechiae/ecchymosis) are a **labelled analogue only** — hickey
dose-response has NO measured studies.

## Module 3 — deformation

- **Canal wall**: two-phase distension — unfolding at ~zero strain first,
  then true stretch. Viscoelastic creep/relaxation uses the in-vivo skin
  τ≈270 s (−44% force @300 s, −65% @1800 s; creep span +30% @5 min,
  +42% @30 min; perineum −40%/900 s at 75% strain). Rupture strain 223%
  and levator stretch 3.55 are encoded as **LIMITS**, never operating
  ranges. Vaginal wall 2.0–2.9 mm.
- **Abdominal bulge is FOCAL**, not uniform (+10 mm girth ≈ +1.6 mm mean
  radius): anterior protrusion 14±2 mm at +0.3 L with diaphragm descent
  12±3 mm doing the visible work; presentation builds over ~60 min.
  Fat damping is a **DERIVED** low-pass (no measured transfer function
  exists; abdominal subcut fat mean 15.7 mm, range 1–39). Laplace helpers
  included; bladder dome radius 2.9→4.6 cm over 100→400 mL (DERIVED sphere).
- **Throat**: the resting pharynx is a slit (retropalatal gap 0.6±0.2 cm).
  External displacement during distension is **NO-DATA** (confirmed
  twice) — the realistic set holds a sub-cm ceiling labelled as such;
  the staged set (2–5 cm travelling protrusion) is a separate exported
  object labelled "NOT measurements", opt-in by name only.

## Provisional / flagged values (drop-in refinement points)

All constants live in per-file tables with a status each
(MEASURED / DERIVED / SINGLE-SOURCE / PARTIAL / ASSUMPTION / INFERENCE /
LORE / NO-DATA / PROVISIONAL-RESEARCH), so refined research replaces
rows, not logic. Remaining PROVISIONAL items: anal-gain magnitude (1.3),
squeeze/rest ratio (1.8), rectal recovery beyond 60 s, wall elastic
fraction (0.45), unfolding fraction (0.35), wall recovery τ (300 s),
bruise tenderness peak window (24–48 h), petechiae dose curve, bulge
saturation shape. NO-DATA items (kept empty on purpose): gape timing
measurements, throat external displacement, lube volume per session,
hickey dose-response.

**Generalisation limit (binding citation)**: most sex-physiology data
are n=9–26, 1966–1994, young nulliparous lab samples. Population anchors
are starting points; her profile is the authority for her body.
Within-group variation exceeds between-group differences — individuals
are parameterised, never group stat blocks.

## Sources

living-organ-reactivity report 2026-11-09; soft-tissue-deformation-science
report 2026-11-09; extreme-anal-bdsm-practice-study report 2026-11-09 §6;
extreme-play-physiology report 2026-11-09; BIOLOGY-SYSTEM.md;
GAG-VOMIT-SCIENCE.md. (Research notes live under ~/workspace/research_notes/;
fabricated SEO sources flagged by the deformation report were excluded.)
