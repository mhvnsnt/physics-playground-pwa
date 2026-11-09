# Full Biology System — per-character biological individuality

**Status:** DESIGN + POPULATION NUMBERS LANDED 2026-11-09. The
system design, schemas and derivation rules below are final; the
population distributions they sample from are now filled from the
landed population-science report —
`research_notes/character-biology-variation-science-20261109-0503/
report.md` (cited below as **BIO-RESEARCH** with report section
numbers) — and every field's `distribution_source` names it. Fields
with **no** population distribution in the literature (arousal
lubrication volume is the standing example) are marked
`DESIGN-PARAMETER` with the research report's own flag — they are
design draws fitted to qualitative literature, never measured fact.

**Owner order (2026-11-08, substance):** every model gets real
measurements in every way — weight, waist, cup sizes, clothing sizes
and fits, scientific mass and scale — plus full internal biology
(organs, fluids, digestion: eating, getting full, releasing —
urination, defecation, vomiting), gag-reflex variation, lubrication
variation, pelvic/anal tone variation, and individual reaction
profiles to types of play — all different per character like real
people, from research and from each character's established bio.

## Boundary (hard, read first)

Biology profiles are **simulation design parameters sampled from
population research**. For characters based on real people, profile
values are **fictional game attributes** — they are never researched
facts about that person, and no document or data file in this system
may state or imply otherwise. The measurements layer (§1) is the
opposite case: it computes only from the character's measurement
sheet, under the Foundation rule (ARCHITECTURE.md) — unmeasured
inputs produce null outputs with a reason, never a guess.

No FLAME/SMPL-family data or code is used anywhere in this system.

---

## 1. SIZES layer — derived from the measurement sheet

Everything in this layer is a **pure function of a
`body-measurements/v1` sheet** (MEASUREMENTS-SCHEMA.md, "Computed
sizes" section). No hand-entered sizes anywhere: if a size exists in
data, its derivation is reproducible from the sheet.

### 1.1 Weight and composition

Two routes, in priority order:

- **Route A — measured.** A scale weight recorded in the sheet as a
  normal measurement. Used as-is.
- **Route B — derived estimate.** Only when stature AND bust, waist
  and hip circumferences are all present:
  1. Segment volumes from a frustum model over the sheet's segment
     lengths and circumferences, `V = (h/3)(A1 + A2 + √(A1·A2))`,
     `A = C²/4π` per segment end.
  2. Body density from the two-compartment model. Body-fat fraction
     from the US Navy circumference method (Hodgdon & Beckett, 1984;
     women's form, circumferences and height in cm):
     `Db = 1.29579 − 0.35004·log10(waist + hip − neck) + 0.22100·log10(height)`.
  3. Siri (1961): `%BF = (4.95/Db − 4.50) × 100`. Brozek (1963)
     cross-check: `%BF = (4.57/Db − 4.142) × 100`. The two estimates
     are both stored; the derived weight carries the wider interval
     of the two.
  4. `weight_kg = volume × Db`; `fat_mass_kg` and `lean_mass_kg`
     split by %BF. Tissue densities used: fat 0.900 g/cm³, fat-free
     mass 1.100 g/cm³ (the Siri two-compartment constants).
- Output feeds the real-physics program: total mass plus per-segment
  masses from the de Leva (1996) female segment table (trunk 42.57%,
  thigh 14.78% per side, head 6.68%, upper arm 2.55%, forearm 1.38%,
  hand 0.56%, shank 4.81%, foot 1.29% of total mass — one table used
  consistently, never mixed with Dempster, whose thigh value differs
  by >40%). Segment-mass derivation method: `character-mass-soft-
  tissue-biomechanics` research report (2026-11-09, in repo research
  notes).

Confidence on every Route-B output: `derived`, with `method` naming
the formulas. Route B is an estimate with a real error band (±3–4
body-fat points is the published accuracy of the Navy method) — the
band is stored, not hidden.

### 1.2 Bra / cup size

Two band/cup methods are computed and **both stored**, because they
genuinely disagree and the disagreement is data, not an error.

**Modern measured-band method (primary; BIO-RESEARCH §1.3):**

- **Band (US/UK):** snug underbust in inches, rounded to the nearest
  even inch.
- **Cup:** Δ = bust − underbust, in inches — one letter per inch:
  <1″ AA, 1″ A, 2″ B, 3″ C, 4″ D, 5″ DD, 6″ DDD/F, … The US and UK
  ladders diverge after D (US DD/DDD vs UK DD/FF/G) — past D the two
  outputs are stored separately, never merged into one "converted"
  letter.
- **Band (EU):** underbust in cm rounded to the nearest 5 cm
  (65, 70, 75, …); cup in ~2.5 cm steps on the same Δ.
- The legacy **+4/+5 method is NOT used**: White & Scurr (Ergonomics
  2012) found it overestimates band and underestimates cup, worse at
  larger bands (BIO-RESEARCH §1.3).

**EN 13402-3:2017, Table A.9 (metric cross-check;** as published in
industry references summarising that standard — the standard itself
is a paid CEN document, see BIOLOGY-TOP-10.md; the method
implemented here is the published table, not copied standard text):

- **Cup (EU):** Δ = bust − underbust, in 2-cm steps:

  | Δ (cm) | 10–12 | 12–14 | 14–16 | 16–18 | 18–20 | 20–22 | 22–24 | 24–26 | 26–28 |
  |---|---|---|---|---|---|---|---|---|---|
  | Cup | AA | A | B | C | D | E | F | G | H |

The methods' own worked example body (underbust 89 cm, bust 108 cm,
Δ = 19 cm) is **EU 90D** and **UK 36F** — the spread between systems
is normal. All computed labels (EU, US, UK) ship in the derived
block.

**Cup letter is not a volume — this is binding on every consumer of
this layer.** McGhee & Steele (water displacement, n=104): mean
volume per breast **642 mL, range 125–1,900 mL**; the same letter at
different bands differs hugely (~350 mL at 34D vs ~1,100 mL at 38D —
BIO-RESEARCH §1.3). Sister sizes trade band against cup letter at
similar volume (±1 band ≈ ∓1 letter). Any volume value in the
derived block is computed from the band-specific anchors in
MEASUREMENTS-SCHEMA.md, never from the letter alone — the sampling
recipe forbids `cup-letter → volume without band` (BIO-RESEARCH
§7.2 step 8).

**No national measured cup census exists.** Retail claims of an
"average" cup (e.g. 34DD/36DD) are fitting-practice and sales bias,
not population data (BIO-RESEARCH §1.3). This system makes no
population cup claim; it states sizes "by the named method" for a
specific measured body — nothing more.

### 1.3 Clothing sizes and fits

Computed against the project's fixed reference chart
`REF-CHART-WOMENS-v1` (body measurements in cm; a conventional
ASTM-style chart — brand vanity sizing is documented variance,
deliberately not modelled):

| US dress | 0 | 2 | 4 | 6 | 8 | 10 | 12 | 14 | 16 |
|---|---|---|---|---|---|---|---|---|---|
| Bust | 81 | 84 | 86 | 89 | 92 | 95 | 100 | 105 | 110 |
| Waist | 61 | 64 | 66 | 69 | 71 | 76 | 81 | 86 | 91 |
| Hip | 86 | 89 | 91 | 94 | 97 | 102 | 107 | 112 | 117 |

- **Cross-system labels (conventional, BIO-RESEARCH §1.4):**
  UK = US + 4; EU (French-style) = US + 32; EU (German-style) =
  US + 30. The one-size FR/DE ambiguity is real and is stored as
  brand noise, not resolved away.
- **Brand variance is ±1–2″ (±2.5–5 cm) at the same label** — real,
  documented (BIO-RESEARCH §1.4), and modelled as noise on any
  label, never on the body measurements.
- **Two waists exist and are never mixed.** Clothing "waist" above
  is the *natural waist* (ISO 8559-1 landmark: indentation between
  lowest rib and iliac crest). The NHANES population waist is
  measured at the **iliac crest** and reads typically 5–15 cm
  larger on the same person (BIO-RESEARCH §1.4). The measurement
  sheet stores both as separate fields (`waist_circumference` =
  natural; `waist_iliac_circumference` = NHANES protocol — see
  MEASUREMENTS-SCHEMA.md); population comparisons use the iliac
  field, clothing derivation uses the natural field, and no code
  path may substitute one for the other.

Alpha bands: XS (US 0–2), S (4–6), M (8–10), L (12–14), XL (16).

- **Dress size:** smallest chart size whose bust, waist AND hip are
  all ≥ the body's. If no single size satisfies all three, the dress
  size is set by the largest zone and the other zones report their
  own fit class (a body can be "size 10 by hip, fitted at waist") —
  mixed fits are normal bodies, not errors.
- **Top size:** by bust zone. **Bottom size:** by waist and hip
  zones. **Jeans waist:** waist circumference in inches, rounded to
  the nearest whole inch.
- **Fit class per zone** from ease = chart size midpoint − body
  measurement (cm): compressive < −4 · tight −4…0 · fitted 0…+4 ·
  regular +4…+9 · relaxed > +9. Knit garments shift all thresholds
  by −6 cm. Fit classes are what scenes and wardrobe logic consume
  ("her jeans are a tight fit at the hip"), not the raw numbers.

---

## 2. BIOLOGY PROFILE schema — `biology-profile/v1`

One profile per character, stored as JSON beside the measurement
sheet. Envelope mirrors `body-measurements/v1` discipline: every
field is typed, sourced, and confidence-rated.

```json
{
  "schema": "biology-profile/v1",
  "subject": "<character>",
  "basis": "Fictional design parameters sampled from population distributions. NOT facts about any real person.",
  "profile": {
    "<field>": {
      "class": "<class name or null>",
      "value": null,
      "unit": "<unit or null>",
      "sampled_percentile": null,
      "distribution_source": "BIO-RESEARCH §<n> (<short citation>)",
      "confidence": "population-cited | design-seed"
    }
  },
  "reaction_profile": { "...": "see section 4" },
  "notes": []
}
```

**Sampling rules.**

1. A character is one *draw* per field from the population
   distribution; the percentile drawn is recorded per field.
2. **Joint consistency is enforced.** Correlated traits are drawn
   together, never independently: bowel frequency ↔ whole-gut
   transit time ↔ stool water content; lubrication class ↔ cycle
   phase response; bladder capacity ↔ void frequency. The
   consistency pairs are part of the schema, listed per field.
3. An authored character may *pin* percentiles by design (the
   character's established bio says she is an outlier). A pin is
   recorded as `confidence: "design-seed"` with the percentile — an
   honest design decision, not a fake population claim.
4. Fields with **no population distribution in the literature**
   (arousal lubrication volume is the standing case — BIO-RESEARCH
   §5.4: no robust mL distribution exists) carry
   `distribution_source: "BIO-RESEARCH §<n> — NO population
   distribution exists; value is a DESIGN-PARAMETER fitted to
   qualitative literature"`. No field ships with an unsourced number
   presented as population fact.
5. **Joint sampling follows the BIO-RESEARCH §7.2 recipe:**
   height first → BMI (log-normal) → weight = BMI × height² →
   circumferences and breast volume derived from *shared*
   adiposity + shape factors (never sampled independently) →
   physiology traits sampled as mostly size-independent
   percentiles (Luo et al. 2016: size demographics explain ≤16% of
   vaginal-dimension variance). Enforced correlations and forbidden
   links are listed in §7.2 step 8; the forbidden list includes —
   absolutely — sexual-history → any anatomical variable.

### 2.1 Digestion

| Field | Classes / type | Notes |
|---|---|---|
| `gastric_capacity_class` | small / typical / large | Comfortable volume draw: empty stomach ~50 mL, comfortable accommodation ~1.0 L, capacity 1–2 L (BIO-RESEARCH §3.1) |
| `gastric_emptying_halftime_solids_min` | number (min) | Women ~90 min / men ~60 min on the comparative study; scintigraphy retention 37–90% @1 h, 30–60% @2 h, 0–10% @4 h; solids complete 2–5 h (BIO-RESEARCH §3.1). Modulated by meal fat/fiber in §3 |
| `gastric_emptying_halftime_liquids_min` | number (min) | Water T½ ~10–20 min; caloric liquids ~20–60 min (BIO-RESEARCH §3.1) |
| `whole_gut_transit_class` | fast / typical / slow | Joint with bowel frequency |
| `whole_gut_transit_h` | range (h) | Capsule ranges: gastric 2–5 h, small-bowel 2–6 h (median ~4.6 h), colonic 10–59 h, whole-gut 10–73 h, median ~28 h (Lee, Erdogan & Rao 2014 — BIO-RESEARCH §3.2) |
| `fiber_sensitivity` | low / typical / high | Per +1 g/day fibre: stool +1.76 g/day, transit −0.24 h, frequency +0.053 BM/week (Am J Clin Nutr SR of 113 RCTs — BIO-RESEARCH §3.3) |

### 2.2 Bowel

| Field | Classes / type | Notes |
|---|---|---|
| `bowel_frequency_class` | multiple-daily / daily / alternate-day / few-weekly | **NHANES (Mitsuhashi 2018, n=4,775): 95.9% of adults report 3–21 BM/week** — the 3×/day ↔ 3×/week envelope is the measured normal range; median draw ~7/week (BIO-RESEARCH §3.3) |
| `bowel_events_per_week` | number | Must be consistent with class + transit draw; sampled log-normal, median 7, 95% range 3–21 (BIO-RESEARCH §7.2) |
| `stool_form_typical` | Bristol 1–7 | Women: 90% report usual BSFS 2–6, modal 4 (BIO-RESEARCH §3.3); drifts with colon residence time in §3 |
| `bowel_variance` | low / typical / high | Habit/health axis: high = IBS-leaning design draw, day-to-day swings |

### 2.3 Bladder

| Field | Classes / type | Notes |
|---|---|---|
| `bladder_capacity_class` | small / typical / large | Functional capacity draw: typical void 300–500 mL, max 400–600 mL; sampling Normal(μ≈400, σ≈80 mL, clamp 250–650) (BIO-RESEARCH §3.4, §7.2) |
| `urge_threshold_fraction` | 0–1 | First sensation ~150–200 mL (~40% of capacity), urge escalates from there — a rising curve in §3, not a binary switch (BIO-RESEARCH §3.4) |
| `urine_production_rate_class` | low / typical / high | 0.5–1.0 mL/kg/h baseline; 0.8–2.0 L/day total (BIO-RESEARCH §3.4); hydration state multiplies |
| `void_frequency_typical_per_day` | number | Typical 4–8×/day, 0–1×/night (BIO-RESEARCH §3.4); emerges in §3, stored as the profile's expected value for validation |

### 2.4 Gag reflex & vomit pathway

| Field | Classes / type | Notes |
|---|---|---|
| `gag_reflex_class` | absent / low / typical / sensitive / hypersensitive | **Absent in 37% of healthy adults** (Davies et al., Lancet 1995, n=140; corroborated 31–33% absent palatal/pharyngeal — Leder series). Hypersensitive/problem gagging ~8–9% (dental-clinic samples). Population prior: absent ~30–37%, low/typical ~40–50%, sensitive ~15–20%, hypersensitive ~5–9% — the middle bins are an interpolation between the two measured anchors, labelled as such (BIO-RESEARCH §4) |
| `gag_threshold` | 0–1 | Stimulus intensity at which the reflex fires; trigger *location* dominates (palate / posterior tongue / pharynx ≫ anterior mouth — BIO-RESEARCH §4) |
| `gag_adaptation_rate` | none / slow / typical / fast | Reflex trains down with repeated non-traumatic exposure (and up with anxiety/anticipation); state in §3, trait cap here (BIO-RESEARCH §4) |
| `vomit_threshold` | 0–1 | Combined gastric-stress + gag load at which vomiting triggers. There is **no single "vomit threshold volume"** in physiology — susceptibility is a per-person trait × state interaction (BIO-RESEARCH §3.5); overdistension >~1–1.5 L is one input among gastric, vestibular, chemical (CTZ) and central pathways |

### 2.5 Arousal fluids & lubrication

| Field | Classes / type | Notes |
|---|---|---|
| `lubrication_class` | dry-leaning / typical / high | Baseline responsiveness draw — "some very wet, some dry" is a population axis, not a quality axis. **No population distribution for arousal lubrication volume exists** (BIO-RESEARCH §5.4) — this class is a DESIGN-PARAMETER draw, never a measured fact |
| `lubrication_onset_s` | number (s) | Onset ~10–30 s after effective stimulation (BIO-RESEARCH §5.4) |
| `lubrication_rate_gain` | number | Latent-rate multiplier, log-normal median 1.0, ~0.3×–3× 90% range — explicitly a design parameter fitted to qualitative literature (BIO-RESEARCH §7.2 step 6) |
| `lubrication_modifiers` | object | Direction-supported, magnitude-poorly-quantified multipliers: estrogen/cycle ↑ (periovulatory highest), menopause / breastfeeding / some hormonal contraception / SSRIs / anticholinergics / dehydration / anxiety ↓ (BIO-RESEARCH §5.4) |
| `rectal_mucus_baseline` | low / typical / high | Baseline mucus production; arousal/stimulation raises output in §3 |
| `arousal_fluid_coupling` | number | Gain tying fluid outputs to the involuntary-reaction system (ARCHITECTURE §6) arousal signal. **Concordance rule (binding): genital–subjective arousal correlation in women is r≈0.26 (Chivers et al. 2010, 132 studies) — fluid output is never coded as indicating desire or consent** (BIO-RESEARCH §5.4) |

### 2.6 Tone & compliance

Dimensions are **method-dependent numbers** — every stored value
carries its method, exactly like the measurement sheet (BIO-RESEARCH
§5.1): Barnhart 2006 MRI (n=28): anterior length mean **6.3 cm
(4.1–9.5)**, widths 2.6–3.3 cm; Pendergrass casts (distended): length
6.9–14.8 cm; Masters & Johnson (speculum, aroused): 11–12 cm.
Sampling: anterior resting length Normal(μ≈6.3, σ≈1.3 cm);
posterior-fornix depth = anterior + ~2–3.5 cm; aroused length =
resting + 2–4 cm (tenting) (BIO-RESEARCH §7.2 step 6). Never compare
across methods without naming them.

| Field | Classes / type | Notes |
|---|---|---|
| `vaginal_length_anterior_resting_cm` | number (cm) | Resting anterior-wall (cervix-to-introitus) length, **MRI definition** (Barnhart 2006); sampling Normal(μ≈6.3, σ≈1.3), observed 4.1–9.5 |
| `vaginal_length_posterior_fornix_cm` | number (cm) | Posterior-fornix depth = anterior + ~2–3.5 cm (Luo 2016 posterior wall mean 9.8 cm) |
| `aroused_length_gain_cm` | number (cm) | Arousal tenting gain +2–4 cm over resting depth (Masters & Johnson; BIO-RESEARCH §5.1) |
| `pelvic_floor_tone_class` | low / typical / high | Peritron scale anchor (Angelo 2017, n=288): maximal squeeze mean **35.1 ± 22.7 cmH₂O**; classes very weak 7.5–14.5 / weak 14.6–26.5 / moderate 26.6–41.5 / good 41.6–60.5 / strong >60.6; resting ~5 mmHg (~7 cmH₂O). Sampling Normal(μ≈35, σ≈20, clamp ≥5) (BIO-RESEARCH §5.3, §7.2). **Device scales are never mixed** (Kegel-perineometer values run lower) |
| `vaginal_compliance_class` | low / typical / high | Tissue compliance at rest. Quantitative pressure–volume compliance curves **do not exist** in open literature (BIO-RESEARCH §5.6) — class is a design draw; the arousal *direction* of change is measured physiology |
| `anal_sphincter_tone_class` | low / typical / high | Chaliha 2007 conventional-manometry scale (n=286): resting mean **59 mmHg (95% range 29–90)**, squeeze mean **106 (50–163)**; sampling Normal(μ≈60, σ≈15), squeeze = resting + Normal(μ≈47, σ≈20) (BIO-RESEARCH §5.5, §7.2). High-resolution manometry reads systematically higher — one device's distribution per build, never mixed |
| `compliance_arousal_delta` | number | Arousal → ↑ blood flow, ↑ transudate, proximal smooth-muscle relaxation, levator relaxation (if anxiety low) → ↑ distensibility and length, ↓ friction (BIO-RESEARCH §5.6). Anxiety/pain reverses the levator component while transudation may persist — another concordance dissociation |
| `tone_recovery_rate` | number | Return-to-baseline rate after stretch events (§3 state). Tone always recovers to the character's own baseline — see §4 honesty flags |

### 2.7 Background fluids & skin

| Field | Classes / type | Notes |
|---|---|---|
| `saliva_rate_class` | low / typical / high | Population 0.5–1.5 L/day; unstimulated flow ~0.3–0.4 mL/min, stimulated up to ~5× (BIO-RESEARCH §6) |
| `sweat_rate_class` | low / typical / high | Rest/temperate ~0.5–1 L/day; exercise/heat 0.5–2.0 L/h (women runners mean ~0.9 L/h) (BIO-RESEARCH §6); arousal-linked via the §3.2 arousal coupling |
| `sebum_level_class` | dry / typical / oily | Skin oiliness baseline; affects skin shading parameters |
| `cervical_mucus_pattern` | per-phase classes | 20–60 mg/day most of cycle → ~600 mg/day at ovulation; water content 93% → 98% at mid-cycle (BIO-RESEARCH §6); phase-driven in §3 |
| `discharge_baseline` | low / typical / high | Basal discharge ~1–5 mL/day (typical quoted ~1.5 mL/day) (BIO-RESEARCH §6); day-to-day baseline outside arousal |

### 2.8 Cycle

| Field | Type | Notes |
|---|---|---|
| `cycle_length_days` | number or null | Null = cycle not simulated for this character (recorded choice, not a gap). Adult normal range 21–35 days, within-woman SD ~2–4 days (BIO-RESEARCH §6, background) |
| `cycle_weight_water_range_kg` | range | **Measured: +0.45 kg at menstruation vs first week, extracellular water +0.474 kg, NO fat-mass change** (Kanellakis 2023, n=42 — BIO-RESEARCH §2.3). Model cycle weight as water compartment only, peak late-luteal / day 1–2, resolving ~day 5–7, per-character amplitude 0 to ~1 kg+. Multi-kg "period fat gain" is **unsupported** — never modelled |
| `cycle_effects` | object | Per-phase multipliers on lubrication, bowel motility, libido/arousal gain, water retention; breast swelling ~+50–100 mL total in the luteal half (order-of-magnitude, small-study — BIO-RESEARCH §1.3) |

### 2.9 Habits & health axes (slow variables)

`habitual_fiber_class`, `hydration_habit_class`, `activity_level_
class`, `caffeine_use`, `alcohol_use`, `health_flags` (design-level
strings, e.g. `ibs-leaning`, `high-metabolism`). These shift the
§2.1–2.3 baselines within capped ranges and drift §3 behaviour over
long timescales — two characters with identical trait draws still
live differently.

---

## 3. BODY-STATE simulation

The runtime state machine. One instance per character; all rates are
named parameters read from the profile — no magic numbers (same
convention as the real-physics program).

### 3.1 State variables

`stomach_fill_ml`, `stomach_contents` (list of meal records:
`{kcal, fat_g, protein_g, carb_g, fiber_g, volume_ml,
dominant_colour}`), `intestinal_load_ml`, `colon_fill_ml`,
`colon_water_fraction`, `bladder_fill_ml`, `satiety` (0–1),
`hydration` (0–1), plus coupled inputs/outputs: `arousal_level`
(0–1, input from the involuntary-reaction system), `lubrication_
current`, `tone_state` (per-orifice current compliance vs resting).

### 3.2 Processes

- **EAT(meal).** Adds the meal record to `stomach_contents`,
  `stomach_fill_ml += volume_ml`. Fill above the profile's
  comfortable capacity raises `gastric_stress`; extreme overfill is
  a vomit-pathway input (§3.3). Meal **colour is data**: the record
  keeps `dominant_colour`, and any later vomit output inherits the
  dominant colour of the stomach contents it came from.
- **Gastric emptying.** Each tick, stomach → intestines at a rate
  set by the content-weighted emptying halftime: liquids use the
  liquids halftime, fatty/fibrous solids stretch the solids
  halftime, per the profile's two halftime fields. First-order
  (exponential) decay per meal record, so mixed meals empty
  realistically unevenly.
- **Satiety.** Rises with stomach fill and with nutrient absorption
  from the intestines; decays as the stomach empties. Drives
  appetite-facing behaviour, not a script.
- **Intestinal transit.** Intestinal load splits continuously:
  absorbed fluid fraction → bladder route (adds to urine
  production); absorbable nutrients → satiety/energy; residue →
  colon. Transit speed = profile transit class × fiber and activity
  modifiers.
- **Bladder.** `bladder_fill_ml` grows from baseline urine
  production (profile rate × hydration) plus absorbed meal fluid.
  Urge events fire at `urge_threshold_fraction × capacity` and
  escalate; a release event empties to a small residual. Daily void
  count **emerges** — it is validated against the profile's
  `void_frequency_typical_per_day`, not scripted to it.
- **Bowel.** Colon fill grows from intestinal residue; water is
  absorbed over residence time, so `stool_form` (Bristol) hardens
  the longer contents sit — form is a *consequence*, not a draw.
  Release event at the profile's colon threshold. **Frequency
  emerges** from transit × intake × fiber: the fast-transit,
  high-intake draw defecates multiple times daily; the slow-transit
  draw a few times weekly — the owner's two observed extremes are
  the two tails of the same machine.
- **Vomit pathway.** Trigger load = gag stimulus (§4 oral) +
  `gastric_stress` + motion/illness flags; when the load crosses
  `vomit_threshold`, a vomit event fires: stomach contents expelled
  (colour inherited per EAT), stomach stress resets, a refractory
  period follows. A hypersensitive-gag character can reach the
  threshold on gag stimulus alone at low stomach fill; an
  absent-gag character essentially only vomits from gastric
  overload/illness. Both behaviours fall out of the same equation.
- **Arousal coupling.** `arousal_level` (ARCHITECTURE §6 system)
  drives: `lubrication_current` along the profile's onset + rate
  curve (with §2.5 modifiers); tissue compliance =
  resting class + `compliance_arousal_delta × arousal_level`;
  mucus and sweat outputs scaled by `arousal_fluid_coupling`.
  Post-event, lubrication decays and tone returns to resting at
  `tone_recovery_rate` — state has memory, scenes have aftermath.
- **Cycle clock.** When simulated, cycle phase advances daily and
  applies §2.8 multipliers (water retention shifts derived weight
  within the stored kg band; lubrication and bowel motility shift
  with phase; mucus pattern follows phase).

### 3.3 Time model

Simulation ticks on game time. Every process rate is expressed per
real hour at 1× and scaled by the scene's time rate, so a compressed
scene and an idle day run the same machine. Long-horizon drift:
habit axes (§2.9) move baselines slowly within caps; nothing drifts
unboundedly.

---

## 4. REACTION PROFILES — play types as parameter ranges

The reaction profile is **not a separate authored table per
character** — it is computed from §2 classes, so a character's
reactions are her biology, not a script. Each play type reads named
profile fields and produces an output range:

| Play type | Reads | Outputs (range behaviour) |
|---|---|---|
| Oral | `gag_reflex_class`, `gag_threshold`, `gag_adaptation_rate`, `saliva_rate_class`, `vomit_threshold`, stomach state | Stimulus depth/intensity tolerated before gag; adaptation across a scene (threshold rises by adaptation rate, capped by class); vomit risk = §3.2 pathway; saliva output during scene |
| Impact | `sebum_level_class` (skin response), flush gain (from §6 system), `tone_recovery_rate` | Surface redness/flush response magnitude and fade time; mark persistence class is a design parameter, flagged as such |
| Stretch / gaping | `vaginal_compliance_class` / `anal_sphincter_tone_class`, `compliance_arousal_delta`, `tone_recovery_rate`, current arousal | Comfortable stretch range at current arousal; how much arousal widens it; time to return to resting tone afterwards |
| BDSM / restraint | stress modifier on lubrication (§2.5), `sweat_rate_class`, circulation/comfort parameters | Stress suppresses lubrication per profile modifier; sweat response; endurance/comfort envelopes |

**Honesty flags (binding on all content built on this system):**

- Arousal increasing lubrication and tissue compliance is measured
  physiology. The compliance *delta* is real; it is also temporary.
- **The permanent-"looseness" belief is not supported by
  measurement.** Vaginal and anal dimensions vary with arousal,
  state and individual anatomy — and with childbirth and age — not
  as cumulative damage from activity. Tone classes in §2.6 are
  anatomical draws. No system output may present a character's tone
  as the *result* of her sexual history. This is a **forbidden
  sampling link** (BIO-RESEARCH §7.2 step 8): sexual-history →
  dimensions is FORBIDDEN, full stop. What measurement actually
  associates with self-reported laxity is vaginal birth (OR 2.62
  for one, 7.14 for >1) and menopause (OR 2.23) — parity and
  menopause may modulate pelvic-floor draws modestly; sexual
  activity may not (BIO-RESEARCH §5.2). Perceived "tightness" is
  dominated by pelvic-floor tone × arousal relaxation × anxiety
  guarding (BIO-RESEARCH §5.2) — there is no validated clinical
  "tightness" scale, and this system does not pretend one exists.
- Sphincter and pelvic-floor tone **recover**; `tone_recovery_rate`
  models return to the character's own baseline, always.
- Gag adaptation is real but bounded by class: an absent-gag draw
  has nothing to adapt; a hypersensitive draw improves within its
  cap, it does not become absent.
- Reaction outputs are physical parameter ranges. They are never
  coded as indicating desire or consent (the involuntary-system
  research is explicit: genital/subjective concordance in women is
  low, r≈0.26 — a body reacting is a body reacting).

---

## 5. Wiring

- `body-measurements/v1` sheet → §1 derived block (MEASUREMENTS-
  SCHEMA.md) → character recipe (sizes, weight, cup, fits travel
  with the recipe; Western Heart consumes the same formats under its
  own naming — the schema names here are data names, not the
  Physique-Lab-only system name).
- `biology-profile/v1` JSON sits beside the measurement sheet
  (`docs/build-a-bitch/biology-profiles/` in this repo).
- Body-state sim (§3) is a runtime module reading the profile;
  coupling points: ARCHITECTURE §6 involuntary-reaction system
  (arousal in, fluid/flush state out), the real-physics program
  (mass/fat distribution from §1.1), and wardrobe logic (fit classes
  from §1.3).
- Anatomy placement reference for internal-organ visualisation, if
  ever rendered: HuBMAP HRA female organ set (CC BY 4.0) and
  BodyParts3D — see BIOLOGY-TOP-10.md for terms and the recorded
  licence discrepancy on the latter. Runtime ships parameters, not
  anatomy meshes.

## 6. Seeds & status

- **Design:** landed (this document + BIOLOGY-TOP-10.md +
  MEASUREMENTS-SCHEMA.md computed-sizes section).
- **Seeds:** `biology-profiles/megami-biology-profile-v1.json` and
  `biology-profiles/adri-biology-profile-v1.json` — authored
  DESIGN-SEED examples demonstrating per-character variation across
  every axis. Every value in them is a design parameter.
- **Population distributions: LANDED.** Profile fields sample from
  the `character-biology-variation-science` report (BIO-RESEARCH,
  cited per field in §2). Honest gaps that remain, by the report's
  own flags: no population distribution exists for arousal
  lubrication volume, vaginal compliance curves, or "tightness"
  (design parameters, flagged in-schema); no national measured cup
  census exists; gag middle classes are interpolated between two
  measured anchors.
- **Pending:** the body-state runtime module is a later wiring
  phase, built against §3 as written.

---

## 7. Vomit-pathway event model — GAG-VOMIT wiring

Added 2026-11-09. This section wires the §3.2 **Vomit pathway**
process and the §4 **Oral** reaction row to the measured event
parameters in GAG-VOMIT-SCIENCE.md (cited below as **GAG-RESEARCH**
with that document's section numbers). It extends the landed
design; nothing above is changed. Inputs are the §2.4 profile
fields (`gag_reflex_class`, `gag_threshold`,
`gag_adaptation_rate`, `vomit_threshold`) and the §3.1 state
(`stomach_fill_ml`, `stomach_contents`). Everything emitted here
is event state, not new profile fields. Labels follow
GAG-VOMIT-SCIENCE.md: VERIFIED / DERIVED / CONVENTION — never
upgraded.

### 7.1 Event phases

When the §3.2 trigger load crosses `vomit_threshold`, the pathway
runs the measured three-phase programme (GAG-RESEARCH §1),
exposed as `emetic_phase`:

| Phase | Body state | Emitter / face state |
|---|---|---|
| `prodrome` | Stomach relaxes, oesophagus shortens; the retrograde giant contraction propagates at 8–10 cm/s — it sets the delay between trigger and first retch. Pallor + cold sweat + hypersalivation (§7.5) | Emitter off. Face: closed stack rising (§7.4) |
| `retch` | Rhythmic pressure bursts, glottis closed (§7.2 curve) | **Emitter activation = 0 — retching expels nothing (the phase rule, GAG-RESEARCH §1).** Abdomen-compress morph and secondary jiggle follow the pressure curve |
| `expulsion` | One discrete expulsion event (§7.2, §7.3) | Emitter on for the event pulse only; face opens (§7.4) |
| `clearance` | Antegrade peristalsis clears residue; stomach drops back into the abdomen | Emitter off; face collapses to the residual stack |
| `refractory` | The §3.2 refractory period; trigger load must re-accumulate | — |

**Airway rule (GAG-RESEARCH §1, §6, §9):** during `retch` and
`expulsion` the throat system is in its closed/protected state
(glottis closed, soft palate raised) and the throat-fill morphs
are suppressed — the reflex programme assumes a clear, closable
airway, and expulsion against a non-yielding throat is the
dangerous configuration in the injury data. The realistic
parameter set enforces this; relaxing it is a STAGED choice,
recorded per §7.6.

### 7.2 Pressure curve — `emetic_pressure_mmhg`

One curve drives abdomen compression, secondary jiggle, skin
colour (§7.5) and emitter velocity (§7.3):

- Retch pulses at **mean 69 mmHg**, spikes to 281 rare; expulsion
  at **mean 82 mmHg**, with 290 the dataset maximum (Iqbal 2008 —
  GAG-RESEARCH §2, VERIFIED).
- Animation-weight normalisation: 82 mmHg ≈ 0.3, 290 mmHg ≈ 1.0 —
  peaks are *rare*, not the baseline (GAG-RESEARCH §10).
- **Gag stimulus is depth/site-mapped, never pressure-mapped:**
  no pressure/force gag threshold exists in the literature
  (GAG-RESEARCH §3). `gag_threshold` is read against stimulus
  depth class and trigger zone (posterior pharynx > posterior
  tongue), scaled by `gag_reflex_class` — an `absent` draw
  contributes ~no gag load at any depth; a `hypersensitive` draw
  can enter `prodrome` on gag load alone at low stomach fill (the
  §3.2 behaviour, now with its event model).
  `gag_adaptation_rate` raises the effective threshold across
  repeated stimuli, within its class cap (§4 honesty flags).

### 7.3 Expulsion event — emitter behaviour

| Output | Rule | Source |
|---|---|---|
| `expelled_volume_ml`, event 1 | Bounded by `stomach_fill_ml`; the measured induced-episode band is **0.4–1.35 L** — fill below the band expels what is there; fill above it cannot exceed gastric capacity (~1–1.5 L comfortable, §2.1) | GAG-RESEARCH §4 (VERIFIED) |
| Subsequent events | **Steeply declining series** — each event a fraction of the previous, trending to gastric juice / saliva / mucus / bile only, **unless an EAT process refills the stomach** (§3.2). Equal full volumes on repeat events are the STAGED set (§7.6) | GAG-RESEARCH §4 (binding rule) |
| Colour | Inherited from the `stomach_contents` dominant colour per the §3.2 EAT rule; later events shift toward bile tones as RGC-delivered duodenal content dominates the remaining fill | §3.2 + GAG-RESEARCH §1 |
| Emitter velocity | **2–3 m/s** initial. Exit velocity has **never been measured**; this is derived from the single 1.2 m bulk-range case | GAG-RESEARCH §5 (DERIVED) |
| Event duration | **~0.6–2.0 s** decaying pulse (continuity: a ~2 cm stream at 2.2 m/s ≈ 0.69 L/s against the §4 volumes) | GAG-RESEARCH §5 (DERIVED) |
| Stream character | Viscous/chunky, solid fraction from the meal records in `stomach_contents`; stream breaks up within ~0.5 m; the in-mouth segment is a morph/mesh, never particles | GAG-RESEARCH §10 |

### 7.4 Face sequence — FACS stack over the event

Driven from the same pressure curve (§7.2), in the ARCHITECTURE
§6 expression space (ARKit-52 channel names; GAG-RESEARCH §8,
§10):

| Event moment | FACS (VERIFIED) | Rig channels |
|---|---|---|
| Gag contact / `prodrome` | Closed stack: AU9 + AU10 (+AU17, AU4), mouth shut | `noseSneer` strong, `mouthUpperUp` strong, `mouthShrugLower` moderate, `browDown` moderate; `jawOpen` ~0 |
| `retch` peaks | Closed stack held; AU6+AU7 squeeze, AU43 closure at the peak frame | + `eyeSquint`; brief eye closure slaved to curve peaks |
| `expulsion` onset | Transition AU25 → AU26; AU19 tongue protrusion | `jawOpen` mid, `tongueOut` rising |
| Expulsion peak | AU27 mouth stretch — **peak frames only** | `jawOpen` max, `tongueOut` full |
| `clearance` / pause | Collapse to AU9/AU10 residual + AU6/7 squeeze | Stack decays with the pressure curve |

A face that changes state reads as physiology; a face frozen in
the open stack reads as a pose. Sustained AU27 + tongue-out +
forced-wide eyes is the STAGED face (§7.6) — it fights the
verified AU set (GAG-RESEARCH §8).

### 7.5 Mess budgets — session caps

Scene state tracks spilled/pooled fluids against measured
production caps (GAG-RESEARCH §7). **Visibility is pooling, not
production:**

- **Saliva:** production follows `saliva_rate_class`, stimulated
  cap **1.5–2.0 mL/min** (~20 mL per 10 min, VERIFIED rates).
  Unswallowed saliva accumulates as a mouth pool and spills at
  head-tilt thresholds; drool renders as strands, not volume
  fluid.
- **Tears:** reflex tearing up to ~100× basal (~120 µL/min); the
  ocular surface holds ~8 µL, so cheek overflow begins within
  seconds of `prodrome`; session total ~1 mL per 10 min (DERIVED)
  — streaks and wet lashes, not sheets.
- **Skin colour:** **pallor is the prodrome baseline** (shader
  desaturation / pale subsurface shift). Congestion flush exists
  only transiently, locked to `retch`/`expulsion` pressure
  spikes, decaying between. Sustained redness is STAGED (§7.6).
- **Eye redness:** diffuse and transient with strain. A demarcated
  subconjunctival-haemorrhage patch, if a scene author invokes
  one, persists **1–2 weeks of story time** in long-horizon state
  — it never clears between shots (GAG-RESEARCH §7).
- **Nasal mucus:** background rate + tear drainage only — **no
  gag-specific rate exists** (NO DATA, GAG-RESEARCH §7). A minor,
  late element.

### 7.6 The STAGED parameter set — labelled, never silent

A production may select, per element, the STAGED column of
GAG-VOMIT-SCIENCE.md §11: bulge 2–5 cm moulded protrusion with a
travelling wave; constant weight-1.0 heaving with retch and
expulsion simultaneous; stream 6–10 m/s at 1–4 L per event with
no decline and a coherent laminar rod; tap-rate mess production;
the sustained open face. Rules:

- Selection is recorded in scene/recipe data as
  `parameter_set: "realistic" | "staged"` **per element** (bulge /
  retch / stream / mess / face may mix, and the mix is visible in
  the data).
- STAGED values are **CONVENTION** (GAG-RESEARCH §11) wherever
  they are stored or displayed — the label travels with the value,
  exactly as DESIGN-PARAMETER does in §2.
- The §7.1 airway rule and the §1 phase rule (retching expels
  nothing) are the two realistic-set rules a staged build most
  often relaxes; relaxing either is recorded the same way.
