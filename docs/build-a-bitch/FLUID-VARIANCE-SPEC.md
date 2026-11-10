# FLUID VARIANCE SPEC — colour + consistency of every output

**Status: LANDED 2026-11-09.** Runtime: `biology-runtime/fluid-appearance.mjs`
(pure appearance functions) wired into `biology-runtime/body-state.mjs`
(every excretory event carries an `appearance` payload). Proof:
`biology-runtime/sweep-fluid-appearance.mjs` (+ captured output beside it).

**Layer note (2026-11-09, docs reconciliation):** this spec covers the
ENGINE path — `fluid-appearance.mjs` wired into `body-state.mjs`. A
second layer sits on the same engine: `biology-runtime/materials.mjs`
(`describeMaterials(profile, snapshot, inputs)`, data in
`materials-data.mjs`, spec = BIOLOGICAL-MATERIALS.md) composes these
same functions into per-material descriptors. Its live consumers are
the sweep + materials tests; it is NOT wired into body-state (engine
events carry the `fluid-appearance` payloads defined in §7 below, not
`describeMaterials` output). Two docs, two layers, one engine —
neither supersedes the other.
Research trail: workspace `research-notes.md` batches 1–4 (2026-11-09);
this spec is the distilled, citable form.

Owner's order (2026-11-09): expand ALL biological mechanics vertically and
horizontally, research-backed — bowel texture/consistency drivers, body
fluids, sebaceous and seminal fluids, urine and vomit — their COLORS and
CONSISTENCY based on real research, with a lot of variance: bright colors,
dark colors, wild pinks, greens, purples, yellows, oranges. Cute/fun/
imaginative presentations are allowed — the DRIVERS stay real.

**Design rule:** appearance is a *computed output* of the same inputs the
physiology runs on — her state (hydration, transit, cycle phase), her
profile (susceptibilities, classes) and her recent inputs (meals/drinks
carry pigment loads exactly as they carry fat and fibre). Nothing in this
layer is a per-character constant the author picked for looks.

---

## 1. The input model

### 1.1 Pigment loads (the variance vocabulary)
A meal or drink declares `pigments: [{id, dose 0..1}]`. The body clock ages
each load on a trapezoid window (ramp in over `onsetH`, hold, decay to
`clearH`); while active, the load tints the fluids in its target set.

| id | source foods | urine anchor | stool anchor | onset→clear (h) | gate |
|---|---|---|---|---|---|
| betacyanin | beetroot, red dragon fruit | #CE3366 pink-red | #A4133C | 2 → 36 | urine: beeturia hook only |
| riboflavin | B2 / B-complex / energy drinks | #DDE82A fluorescent yellow-green | — | 0.5 → 6 | none |
| anthocyanin | blackberry, blueberry, rhubarb, ube | #B04A6E | #45304E blue-purple | 3 → 30 | none (urine tint is pH-dependent) |
| chlorophyll | leafy greens, matcha, spirulina | — | #3E6B2F | 6 → 48 | none |
| curcumin | turmeric / curry | #E3C93B | #C9A227 | 2 → 24 | none |
| carotene | carrot, sweet potato, squash | #E8A33D | #C77B3A | 6 → 48 | none (chronic loads) |
| dye_blue | FD&C Blue 1 class colourants | #2E6E8E blue-green | #2F5D50 | 1 → 24 | none |
| dye_red | Red 40 class colourants | #C23B4E | #B03030 | 2 → 36 | none |
| charcoal | activated charcoal | — | #191919 uniform black | 6 → 48 | none |
| iron_bismuth | iron supplements, bismuth | — | #232323 black-green | 8 → 60 | none |
| senna | senna-class laxatives | #A67C2E yellow-brown | — | 4 → 24 | none |

Sources: beeturia prevalence/window — StatPearls "Beeturia" (Sauder & Rout
2025), Watts et al. Pharmacogenetics 1993; riboflavin fluorescence window —
urinalysis biomarker reviews; dye/charcoal/iron colour routes — standard
clinical urinalysis + stool-colour teaching (benign blood mimics).

### 1.2 Per-character variance hooks (`deriveVarianceHooks`)
Read from `biology-profile/v1` fields when present; otherwise sampled ONCE
from the population figure, seeded by subject, and frozen — a **DESIGN
seed**, flagged as such in `beeturiaBasis`.

| hook | profile field | population anchor | default |
|---|---|---|---|
| beeturiaSusceptible | `beeturia_susceptible` | 10–14% excrete betanin visibly in urine (66–80% in untreated iron deficiency) | seeded at 12% |
| chromhidrosisClass | `chromhidrosis_class` | case-report rare (StatPearls NBK554395) | `'none'` — never seeded on |
| lipofuscinOxidation | `lipofuscin_oxidation` | colour deepens with oxidation state | 0.5 |

For real-person-based characters these are fictional game attributes
sampled from population distributions — never claims about the person.

### 1.3 Meal colour anchors (`MEAL_COLOUR_HEX`)
Engine meals already carry `dominant_colour` as a name; the appearance
layer gives the names physical anchors (oat-brown #9A7B4F, garden-green
#4E7A2E, tomato-red #B33A26, bile-green #5A7A1E, beet-red #A4133C,
turmeric-gold #D9A41B, berry-purple #5B2A6E, charcoal-black #1E1E1E,
blue-dye #2456C8, curry-orange #C97A24, spinach-green #3E6B2F,
berry-pink #C23B6E, clear #E6E1CE, mixed #8A6D4B). A meal may carry
`colour_hex` directly, which wins — that is the dye route: dyed food
comes back out dyed.

**Mixing is linear in RGB — a documented approximation.** Pigment mixing
in a real fluid column is not linear; the anchors and the drivers are the
researched part, the blend arithmetic is presentation.

---

## 2. Urine — the Armstrong ramp
Base colour = the **Armstrong 8-point urine colour scale** (Armstrong et
al., Int J Sport Nutr 1994, PMID 7987361; validated 1998, PMID 9841955 —
colour tracked USG 1.002–1.030 / osmolality / body-water change). RGB
anchors are the Hahn et al. photographic lab values (Södersjukhuset),
republished open-access in Front Nutr 2021 and **verified
component-for-component 2026-11-09**:

| level | name | RGB | engine hydration |
|---|---|---|---|
| 1 | pale straw | 255,255,199 | 1.00 |
| 2 | pale straw-yellow | 255,251,186 | ~0.89 |
| 3 | straw yellow | 255,249,164 | ~0.77 |
| 4 | yellow | 255,232,77 | ~0.66 |
| 5 | dark yellow | 245,227,157 | ~0.54 |
| 6 | amber | 229,201,135 | ~0.43 |
| 7 | dark amber | 207,159,72 | ~0.31 |
| 8 | brown-amber | 147,140,74 | 0.20 |

The carrier is urochrome/urobilin from haemoglobin breakdown at ~constant
production — water sets the shade, so the engine's `hydration` state
(0.2..1) IS the scale position. Over the base: active pigment tints
(§1.1), a menstrual-contamination tinge (documented urinalysis
confounder), and two input hooks that default to 0 — **bilirubin**
(dark tea + yellow foam) and **blood/hematuria**. The engine has no
injury/liver model; the hooks exist so a state that legitimately sets
them gets the researched appearance. `dilute:true` is the Salama 2015
route: bladder fluid emptied during arousal is near-clear.

## 3. Stool — Bristol form + the bile-pigment pathway
- **Form** = Bristol type 1–7 (Lewis & Heaton 1997, Scand J Gastroenterol
  32(9):920-924, PMID 9299672 — form tracked marker-measured whole-gut
  transit better than frequency or weight, r = −0.54). The engine derives
  the type from her `stool_form_typical` ± her transit draw.
- **Water fraction by type** (0.62 → 0.93 ladder) is a **DERIVED mapping**
  from the form↔water/transit relation (measured water content climbs
  monotonically hard→loose; Blake et al. 2016 validation) — labelled
  DERIVED wherever it surfaces.
- **Colour** = the bile-pigment pathway: bile enters green-yellow
  (bilirubin/biliverdin); colonic bacteria reduce it to brown
  stercobilin. Transit time sets reduction completeness — fast transit
  stays green/yellow, slow transit darkens further. `bileFlow < 1` is the
  acholic route (clay #B3A58C). Pigment loads (§1.1) tint on top — beet
  stool is NOT beeturia-gated ("beet poop is far more common", Cleveland
  Clinic).
- **Hooks (default off):** steatorrhea (unabsorbed fat → pale #D6BC7A,
  greasy, floating), upper-GI blood (digested in transit → melena: black
  + tarry, dwell-time scaled), lower-GI blood (red streaking).

## 4. Vomit — the meal, partly digested, then bile
Vomitus = meal colour at the event's solid fraction over pale gastric
fluid (#CFC493); across an expulsion series (and at low solid fraction)
the **bile fraction** rises (0.12 → up to 0.9) and biliverdin green
(#66751F) takes over — the clinical picture (bile is yellow-green to
"cooked-spinach green"; the engine's earlier discrete flip to
'bile-green' is now a continuous mix). Texture strings ride the solid
fraction: chunky/recognisable → mixed solids → watery.
**Blood hooks (default unset):** `'coffee'` = blood + gastric acid →
acid hematin, dark granular "coffee-ground" (#2E1B10); `'fresh'` =
bright-red hematemesis (#9E1B1B). Dyed meals pass their dye straight
through via `colour_hex` — pink/green/purple vomit is a *meal* fact,
never an invented effect.

## 5. Genital fluids
- **Skene / female ejaculate:** clear-translucent #EFEDE6, thin, 1–4 mL
  class (INV §8, Pastor 2017) — distinct from squirting, which reuses the
  urine appearance with `dilute:true` (bladder origin, Salama 2015).
- **Discharge by cycle phase** (INV §7): menses #7A2E22 fluid blood;
  follicular creamy white #EFE7D2; periovulatory clear egg-white
  #F7F4EC, spinnbarkeit 3–5 cm (to 8+); luteal thick white #F2EFE6.
  Her `discharge_baseline` (mL/day) rides along as a driver string.
- **Semen** (INV §14 — spec/sweep surface only; the body-state engine is
  profiled on women): whitish-grey opalescent #ECEAE4; abstinence ageing
  → faint yellow cast; frequent ejaculation → clearer/thinner;
  hematospermia hooks fresh pink-red #C47474 → oxidised rust-brown
  #7A4A3A; leukocytospermia hook yellow-green #B9BC5E. Consistency:
  gel-like on emission, liquefies in 15–30 min (PSA-driven).

## 6. Skin surface — sebum + sweat
- **Sebum:** slow endocrine class descriptor ONLY (INV §5 honesty rule —
  there is no acute route, so `sebumSurface()` accepts no stress/
  exertion/arousal input by design). Output = sheen level by her
  `sebum_level_class` (absent 0.05 … oily 0.9), pale-yellow film note
  (#E8D9A0 at full coat), film rebuild 1–2 h after degreasing.
- **Sweat:** colourless by default (#F2F5F4). Coloured sweat exists in
  exactly three documented forms (StatPearls NBK554395): **apocrine
  chromhidrosis** — oxidised lipofuscin, ramp #D9B23A yellow → #8A8A3A →
  #5F7A3A green → #33536E blue → #1C2733 near-black, higher oxidation =
  darker; **eccrine chromhidrosis** — ingested water-soluble pigments
  (rides the §1.1 vocabulary conceptually); **pseudochromhidrosis** —
  surface chromogen hook (`surfaceDyeHex`). The apocrine form is
  profile-gated and defaults OFF for every character.

---

## 7. Wiring contract (body-state.mjs)
- Meals: `eat({…, pigments: [{id, dose}], colour_hex})` starts pigment
  clocks; `drink(ml, colour, pigments)` passes them through.
- Events carrying `appearance`: `void`, `void_involuntary`,
  `stress_leak`, `giggle_void`, `bowel_release` (all routes), `expulsion`,
  `female_ejaculate`, `squirt`, `sweat_onset`; `fear_evacuation` carries
  `appearance: {urine, stool}` (two fluids, one event).
- `state().fluid_appearance` exposes the live read: hooks, `urine_now`,
  `discharge_now` (her cycle phase), `sebum_surface`, `sweat_now`,
  `active_pigments` per target. The body's API also exposes
  `varianceHooks`.
- Pigment entries are pruned once past their clear window.

## 8. Visual evidence + gaps
Per the VISUAL-RESEARCH rule: `visual/` + VISUAL-INDEX.md already hold the
Bristol stool chart (Wikimedia Commons, CC BY-SA 3.0). **Armstrong urine-colour
chart — FILLED (2026-11-09):**
`visual/fluids/armstrong-urine-colour-chart.jpg` +
`armstrong-rgb-plate.png` (PR #141) and
`armstrong-urine-colour-chart-photo.jpg`, the Wardenaar photograph of
the physical chart (PR #143); **clinical chromhidrosis photograph —
FILLED (2026-11-09, owner LICENCE-NOT-A-GATE law):**
`visual/fluids/chromhidrosis-clinical-photo.jpg` — Alhudaif et al.,
"Facial Apocrine Chromhidrosis: A Case Report", Cureus 2024
(https://pmc.ncbi.nlm.nih.gov/articles/PMC10908344/, Figure 1), CC BY
4.0, byte-identical to the journal's Figure 1 image; no vomit-colour plate. The
sweep demo renders swatches from the module's own hex outputs as the
working visual proof. Current sheet:
`sweep-fluid-appearance-swatches.html` (29 colours, regenerated by
the current sweep). The `sweep-fluid-appearance-swatches.png` beside
it is the FIRST-generation sheet (28 colours, PR #133) — the current
sweep writes HTML only and cannot regenerate it; it is kept as
history, not current proof.

## 9. Honesty rules carried (binding)
Blood states are input hooks with defaults off — nothing here invents
bleeding. Chromhidrosis defaults off. Beeturia is a population-sampled
design seed unless her profile sets it. Bristol water fractions are
DERIVED. RGB mixing is an approximation; anchors + drivers are the
researched layer.
