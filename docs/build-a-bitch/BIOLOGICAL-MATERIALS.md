# BIOLOGICAL MATERIALS — colour & consistency of every bodily material, researched and wired

**Status: LANDED (2026-11-09).** Owner order (2026-11-09 ~10:53 CST): expand
all the biological mechanics vertically and horizontally, down to *what
creates* bowel texture and consistency and the colours and consistency of
every bodily fluid — sebaceous, seminal/ejaculate, urine, vomit, stool,
sweat, mucus, saliva — with a lot of real variance: bright colours, dark
colours, wild pinks, greens, purples, yellows, oranges. Cute/fun/imaginative
is welcome; **every colour and consistency below traces to a real researched
mechanism.** A colour with no mechanism is excluded, not invented.

This doc is the parameter spec for the materials layer — the spec for
the `describeMaterials` descriptor system. It has a sibling:
FLUID-VARIANCE-SPEC.md, the spec + wiring contract for the ENGINE path
(body-state events). Both describe the SAME low-level engine
(`fluid-appearance.mjs`) at two layers — see §11 for how they fit
together. (History: an earlier draft of this doc said the variance
spec "was merged into this doc and dropped at landing" — that was
wrong. The variance spec landed in parallel (PR #133) and is live on
main; its pigment-vocabulary and meal-anchor tables are ALSO folded
into Appendix A/B below, and its body-state wiring contract WAS
carried out — by PR #133, not by this doc's lane. Corrected
2026-11-09, docs-reconciliation pass.)

| File | Role |
|---|---|
| `biology-runtime/fluid-appearance.mjs` | Low-level appearance engine: pigment vocabulary + clocks, Armstrong urine ramp, bile-pigment stool pathway, vomit meal/bile mixing, genital fluids, sebum/sweat |
| `biology-runtime/materials-data.mjs` | The data: per-material palettes, the horizontal driver table, medication colour routes — every entry mechanism-bound and labelled |
| `biology-runtime/materials.mjs` | The API: `describeMaterials(profile, snapshot, inputs)` → per-material descriptors `{colour_hex, colour_label, consistency_class, viscosity, chunkiness, opacity, mechanism, confidence_label}` |
| `tests/materials.test.mjs` | 12 anchor checks (`node docs/build-a-bitch/tests/materials.test.mjs`) |
| `biology-runtime/sweep-fluid-appearance.mjs` | Standalone proof sweep over the materials layer (hydration ramp, dyed-meal vomit series, beeturia gate, surface set, per-character divergence); writes the swatch sheet |
| `biology-runtime/sweep-fluid-appearance-swatches.html` + `sweep-fluid-appearance-output.txt` | The sweep's visual proof: swatches rendered from the layer's own hex outputs + captured run output |
| `biology-runtime/sweep-fluid-appearance-swatches.png` | EARLIER GENERATION (PR #133): the first-generation 28-colour swatch sheet. Superseded by the HTML sheet above (29 colours, current). The current sweep writes HTML only and cannot regenerate this PNG; kept as history, not current proof |

**Labels (binding):** MEASURED = published measurement / validated scale /
clinical anchor · DERIVED = computed from measured anchors by a stated rule ·
CONVENTION = representative value for a documented phenomenon (mechanism
real, exact hex/number a design read) · LORE = popular claim with no
controlled evidence — recorded only so it can be labelled and excluded.

**Honesty rules carried from the fluids inventory:** sebum has NO acute
route (slow endocrine only); blood/pathology states are input HOOKS, default
off — the engine has no injury or disease model and this layer invents none;
per-character susceptibility traits sampled from population figures are
DESIGN seeds, and for real-person-based characters are fictional game
attributes, never claims about the person.

---

## 1 · STOOL — the bile-pigment pathway, read over time

**Formation → composition.** Stool colour is a readout of three intersecting
systems: bile production/release, intestinal transit time, and diet. Bile
carries bilirubin (yellow-orange, from haemoglobin breakdown) into the gut;
colonic bacteria reduce it through biliverdin (green) to **stercobilin**,
the brown pigment of normal stool. How long the contents dwell in the colon
sets how complete that reduction is. **[MEASURED — clinical stool-colour
reviews; UAB MLS physical-testing reference]**

**Consistency.** Form is the **Bristol Stool Scale** (Lewis & Heaton,
Bristol Royal Infirmary, 1997, *Scand J Gastroenterol*): 7 types from
separate hard lumps (1) to entirely liquid (7), validated against intestinal
transit time and sensitive to transit-changing drugs. Consistency is at
least as informative as colour, and both are functions of colonic water
reabsorption over dwell time. Water fraction by Bristol type is a
**DERIVED** mapping from the form ↔ water/transit relation.

**Colour determinants.**
- *Green / green-yellow* — biliverdin not yet reduced: fast transit
  (diarrhoea is often green for exactly this reason), or chlorophyll /
  green dye intake. **[MEASURED]**
- *Dark brown deepening* — long dwell: extended reduction + water loss.
  **[DERIVED]**
- *Clay / pale grey (acholic)* — bile pigment never reaches the gut
  (biliary obstruction route); travels with jaundice and dark urine —
  the wired layer fires both ends together. **[MEASURED]**
- *Pale yellow, greasy, floating (steatorrhea)* — unabsorbed fat
  (malabsorption hook). **[MEASURED]**
- *Black, tarry (melena)* — upper-GI blood digested by acid and enzymes
  in transit; ~50–100 mL of blood suffices; sticky/tarry is what separates
  it from its mimics. **[MEASURED — hook]**
- *Black but formed* — iron, bismuth subsalicylate, activated charcoal:
  the benign melena mimics, wired as medication/diet routes so the game
  can tell them apart from bleeding. **[MEASURED]**
- *Red* — lower-GI blood (hematochezia hook), red food colourants at high
  dose, or betacyanin (see below). **[MEASURED]**
- *Betacyanin red/pink* — beetroot pigment in stool is **not**
  population-gated (unlike urine — "beet poop is far more common",
  Cleveland Clinic). **[MEASURED]**

## 2 · URINE — one pigment, many dilutions, plus guests

**Formation → composition.** The base colour carrier is **urochrome**
(urobilin) from haemoglobin breakdown, produced at a roughly constant
rate — so shade is a concentration read. The **Armstrong 8-point urine
colour scale** (Armstrong et al., *Int J Sport Nutr* 1994, PMID 7987361)
is validated against specific gravity (1.002–1.030) and osmolality;
grades 1–3 = euhydrated, 7–8 = severe deficit. RGB anchors are Hahn et
al.'s photographic lab values as republished open-access (*Front Nutr*
2021). **[MEASURED]**

**Guest pigments (the wild end of the range — all documented):**
- *Fluorescent neon yellow-green* — **riboflavin** (B2/B-complex/energy
  drinks): surplus excreted renally within ~30 min–a few hours, overrides
  the hydration read while active. **[MEASURED]**
- *Pink → deep red* — **beeturia**: betanin escapes breakdown in
  **10–14% of the general population** (StatPearls, "Beeturia", 2025);
  higher in untreated iron deficiency (66–80%, *Lancet* 1999). Onset
  2–8 h, lasts 24–48 h. Wired as a per-character susceptibility hook
  (profile field, else a DESIGN seed from the population figure).
  **[MEASURED]**
- *Orange / orange-red* — **rifampin** and **phenazopyridine** pigment
  excretion (rifampin colours other body fluids too). **[MEASURED]**
- *Blue → green* — **methylene blue** and blue colourants: blue pigment
  mixing with yellow urochrome reads green; also propofol (green, phenol
  metabolites) and *Pseudomonas* pyocyanin (pathology hook, not modelled).
  **[MEASURED]**
- *Purple* — **purple urine bag syndrome (PUBS)**: dietary tryptophan →
  gut indole → hepatic indoxyl sulfate → urinary bacteria with indoxyl
  sulfatase/phosphatase cleave it to **indigo (blue) + indirubin (red)**,
  which stain catheter plastic purple. Predisposed by constipation,
  catheterisation, alkaline urine (Barlow & Dickson, *Lancet* 1978;
  Dealler et al., *J Clin Microbiol* 1988;26:2152–6; case-review
  literature incl. PMC5411640). Wired as an illness hook. **[MEASURED]**
- *Port-wine red-brown* — **porphyria**: porphyrin intermediates
  (clinical reviews of abnormal urine colour). **[MEASURED — hook]**
- *Dark tea + yellow foam* — **bilirubinuria**; pairs with acholic stool
  (§1). **[MEASURED — hook]** · *Brown* — nitrofurantoin route.
  **[MEASURED]** · *Red* — hydroxocobalamin route; hematuria hook.
- *Near-clear* — dilute fluid: bladder fluid emptied during arousal is
  dilute (Salama 2015), which is why squirting reuses the urine function
  with `dilute` set (see §7).

## 3 · VOMIT — the meal, partly digested, then the bile takes over

**Formation → composition.** Vomitus is gastric contents: a solid fraction
that keeps the meal's identity and a liquid fraction trending to pale
gastric fluid. The engine's **meal-colour rule** (GAG-VOMIT-SCIENCE) is the
colour law: early expulsions carry the meal's colour — which is how bright
pink (berry/dye), orange (curry/carotene), green and purple (dyed drinks)
vomit are all real: the pigment is expelled before digestion touches it.
**[MEASURED rule; per-colour hexes CONVENTION]**

**Over a series.** As the stomach empties, solid fraction falls and the
**bile fraction takes over** — biliverdin yellow-green deepening to bile
green. The engine's discrete flip to 'bile-green' is now a continuous
mix in `fluid-appearance.mjs`'s `vomitAppearance` (bile fraction
≈0.12 at full solids → 0.9 late-series) — the same function the
engine's expulsion events call directly (see §11). **[MEASURED
mechanism; mix DERIVED]**

**Blood hooks.** *Coffee-ground* — blood held in the stomach is converted
by gastric acid to **acid hematin**: dark, granular. **[MEASURED — hook]**
*Bright red* — fresh hematemesis. **[MEASURED — hook]** Volumes, phase
discipline (retches expel nothing) and stream physics live in
GAG-VOMIT-SCIENCE / body-state, not here; this layer only colours what the
engine emits — including Adri's lime-green gag-probe drink, whose expulsion
stays reproducible through this layer (test anchor 2).

## 4 · SEBUM — the honest non-event

Sebum is a pale-yellow lipid; production is a **slow endocrine variable**
with no acute reflex — no stress/exertion/arousal route exists, and the
landed fluids inventory already established that acute stress-sebum claims
are unverified. The wired layer therefore exposes only a class descriptor
(sheen level from her `sebum_level_class`, film rebuild 1–2 h after
degreasing) and its function **accepts no acute input by design** — test
anchor 7 asserts rest and maximal exertion return identical descriptors.
**[MEASURED absence; hex CONVENTION]**

## 5 · SWEAT — colourless, except for one rare pigment system

Eccrine/apocrine sweat is colourless; odour develops later via skin
bacteria on apocrine secretion. Coloured sweat exists in three documented
forms (StatPearls, "Chromhidrosis", NBK554395): **apocrine chromhidrosis**
— oxidised **lipofuscin** runs yellow → green → blue → black with oxidation
state; **eccrine chromhidrosis** — ingested water-soluble pigments/dyes
excreted in sweat (rides the same pigment vocabulary as urine/stool);
**pseudochromhidrosis** — surface chromogens tint colourless sweat.
Case-report rare: default OFF for every character; a profile must carry
the class. **[MEASURED]**

## 6 · SALIVA + CERVICAL MUCUS — water fraction is the story

**Saliva.** Serous (watery) vs mucous (ropy) fractions shift with autonomic
state and hydration: dehydration/sympathetic drive → viscous, ropy.
Per-character rate classes are landed profile fields (0.5–1.5 L/day
population band). **[MEASURED classes; ropy switch DERIVED]**

**Cervical mucus / discharge.** The cycle clock rendered as material:
follicular creamy/sticky → **periovulatory clear egg-white, ~98% water,
spinnbarkeit 3–5 cm (to 8+)** at the oestrogen peak → luteal thick
progesterone plug; menses = blood + shed lining. Quantities are landed
per-character fields (~20–60 mg/day most of cycle → ~600 mg/day at
ovulation). **[MEASURED]**

## 7 · SKENE FLUID vs SQUIRTING — two different materials

Female ejaculate (Skene glands): small-volume (1–4 mL class), clear-to-milky
(Pastor 2017 review). Squirting is a **different material**: bladder fluid
emptied during arousal — dilute urine (Salama 2015: bladder fills during
arousal, empties at squirting; dilute urine + PSA in 5/7). The wired layer
keeps them separate: `skene` has its own descriptor; squirt reuses the
urine descriptor with `diluteUrine` set. **[MEASURED]**

## 8 · SEMEN — measured anchors, and the LORE line

Whitish-grey opalescent baseline; **gel-like on emission, liquefying in
15–30 min** (PSA-driven). Colour routes: faint yellow cast with abstinence
ageing / urine admixture **[DERIVED]**; hematospermia — fresh pink-red →
oxidised rust-brown **[MEASURED — hook]**; yellow-green with
leukocytospermia (infection/inflammation hook) **[MEASURED — hook]**.
**Diet claims (pineapple sweetness etc.) have no controlled-trial
evidence** — they are carried in the palette as a hex-less **LORE** entry
and test anchor 12 asserts diet inputs cannot move semen colour.
**[LORE — excluded from mechanics]** (The profiled engine is female;
semen is spec/sweep surface here, as in `fluid-appearance.mjs`.)

---

## 9 · HORIZONTAL — shared drivers (one input, many materials)

The full table is data: `DRIVERS` in `materials-data.mjs`.

| Driver | Moves | Mechanism in one line |
|---|---|---|
| Diet pigments | urine, stool, vomit, sweat | each pigment has its own clock; vomit shows it first, urine/stool inside their onset windows |
| Hydration | urine, saliva, mucus, stool | urochrome concentration (Armstrong); saliva ropiness; mucus water %; colonic reabsorption firms stool |
| Transit time | stool, vomit | dwell sets biliverdin→stercobilin completeness + Bristol form; gastric dwell sets vomit solids and bile takeover |
| Cycle hormones | mucus, skene, sebum | oestrogen/progesterone mucus phases; sebum slow-endocrine ONLY — no acute route |
| Medications | urine, stool | `MED_ROUTES`: rifampin, phenazopyridine, methylene blue, nitrofurantoin, propofol, hydroxocobalamin, iron, bismuth, charcoal, barium |
| Illness hooks | urine, stool, vomit, semen | bleeding, biliary obstruction (stool+urine together), malabsorption, infection, PUBS — all default-off inputs |
| Exertion | sweat | rate + latency only; sweat colour never changes with exertion |
| Time / ageing | vomit, semen, stool | bile fraction rises across a series; blood oxidises red → rust; semen yellows with abstinence |
| Apocrine axis (ABCC11) | sweat, cerumen, sebum | one genetic axis: ABCC11 function sets cerumen wet/dry, gates apocrine secretion and its odour precursors; apocrine glands switch on at puberty under androgens (round-2 driver) |
| Airway inflammation | sputum, nasal mucus | neutrophil myeloperoxidase tints both yellow→green as cell load rises; colour tracks cell load, not pathogen identity (round-2 driver) |
| Lactation stage | breast milk | colostrum → transitional → mature; within a feed fat climbs foremilk → hindmilk; let-down gates flow, not composition (round-2 driver) |
| Emotion / tears | tears | emotion changes tear production rate (and, contested, composition) — never colour (round-2 driver) |

## 10 · The imaginative palette — bounded by mechanism

Palette sizes (every entry mechanism-bound, in `materials-data.mjs`;
counts verified against the data file 2026-11-09, round-2 expansion
included): urine **16**, stool **13**, vomit **8**, sputum **7**,
sweat **6**, semen **6** (incl. the hex-less LORE entry), breast milk
**6**, nasal mucus **5**, cervical mucus **4**, sebum **4**, menstrual
fluid **4**, discharge (clinical) **3**, tears **3**, cerumen **3**,
skene **3**, saliva **2**, Bartholin's **1** — **94 entries across 17
palettes**, plus **11** clocked dietary pigments, **10** medication
routes, **12** horizontal drivers in the data. (Round 1 of this doc
reported 55 entries / 9 palettes / 8 drivers; the round-2 expansion —
PR #141 — added the sputum, breast-milk, nasal-mucus, menstrual,
clinical-discharge, tear, cerumen and Bartholin surfaces plus the
apocrine-axis, airway-inflammation, lactation-stage and emotion-tears
drivers.) The wild
colours the owner asked for are all in there — neon B-vitamin yellow-green,
beet pink, PUBS purple, bile green, melena black, dye red — and each one
names the diet, drug, pigment or pathway that produces it. Nothing is in
the palette because it looks fun; several are in it *and* look fun.

## 11 · Wiring notes

- `describeMaterials(profile, snapshot, inputs)` is pure and deterministic;
  per-character variance comes from her landed profile (Bristol form,
  transit range, hydration/sebum/saliva/sweat classes, discharge baseline,
  mucus pattern) + seeded hooks (beeturia susceptibility 10–14%,
  chromhidrosis class default none).
- How the two layers actually fit (verified against the code on main,
  2026-11-09): this doc's lane did **not** touch `body-state.mjs` /
  `organ-reactivity.mjs` — but the parallel PR #133 lane DID wire the
  low-level engine into it. Engine events (`expulsion`,
  `bowel_release`, `void`, …) carry `appearance` payloads computed by
  `fluid-appearance.mjs` directly, and `state().fluid_appearance`
  exposes the live read — that wiring contract is FLUID-VARIANCE-SPEC
  §7, and it is the only appearance path in the live build (the lab
  imports `body-state.mjs`, not this layer). `describeMaterials`
  descriptors are NOT the engine's payload format: this layer's live
  consumers are the sweep and `tests/materials.test.mjs`. The
  snapshot/inputs shape above is designed to accept the engine's event
  payloads directly, so a future pass COULD feed engine snapshots
  through it — that pass has not happened; do not read this doc as
  claiming it has.
- Test anchors (12, all passing): bile-green after gastric emptying ·
  Adri lime-green reproducibility · melena flag · riboflavin neon urine ·
  defer/transit → Bristol · Adri↔Megami divergence · sebum no-acute rule ·
  PUBS purple · acholic+ bilirubinuria pairing · stool betacyanin ungated ·
  palette integrity · semen LORE exclusion.

## Sources

Armstrong et al. 1994, *Int J Sport Nutr* (PMID 7987361) + Armstrong 1998;
Hahn et al. urine-colour lab values, republished *Front Nutr* 2021 ·
Lewis & Heaton 1997, *Scand J Gastroenterol* (Bristol scale) ·
StatPearls: "Beeturia" (Sauder & Rout 2025); "Chromhidrosis" (NBK554395) ·
Watts et al. 1993, *Pharmacogenetics* (betacyanin excretion) · *Lancet*
1999 (beeturia in iron deficiency) · Barlow & Dickson 1978, *Lancet*
311:220-1 (purple urine bags) · Dealler et al. 1988, *J Clin Microbiol*
26:2152–6 (PUBS enzymatics) · PUBS case-review literature, incl.
https://pmc.ncbi.nlm.nih.gov/articles/PMC5411640/ · ACMT Toxicology
Visual Pearl (drug urine colours: rifampin, methylene blue,
hydroxocobalamin, porphyria), https://www.aliem.com/acmt-a-purplexing-finding/ ·
UAB MLS physical-testing reference (stool colour/consistency) ·
Salama et al. 2015 (squirting = bladder fluid) · Pastor 2017 (Skene
review) · Project-internal: FLUIDS-INVENTORY.md, GAG-VOMIT-SCIENCE.md,
character-biology-variation-science report (profile distributions).

---

## Appendix A · Pigment vocabulary (the variance engine's inputs)

A meal or drink declares `pigments: [{id, dose 0..1, atMin}]`; the clock
ages each load on a trapezoid window (ramp in over `onsetH`, hold, decay
to `clearH`); while active, the load tints the fluids in its target set.
(Folded in from the dropped FLUID-VARIANCE-SPEC draft, §1.1.)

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

Per-character variance hooks (`deriveVarianceHooks` in
`fluid-appearance.mjs`): read from `biology-profile/v1` fields when
present, else sampled ONCE from the population figure, seeded by
subject, and frozen — a DESIGN seed, flagged in `beeturiaBasis`.
Beeturia susceptibility: population anchor 10–14% (66–80% in untreated
iron deficiency), seeded at 12%. Chromhidrosis class: case-report rare,
default `'none'` — never seeded on. Lipofuscin oxidation: default 0.5.
For real-person-based characters these are fictional game attributes
sampled from population distributions — never claims about the person.

**Mixing is linear in RGB — a documented approximation.** Pigment mixing
in a real fluid column is not linear; the anchors and the drivers are
the researched part, the blend arithmetic is presentation.

## Appendix B · Meal colour anchors + visual proof

Meals carry `dominant_colour` as a name; the appearance layer gives the
names physical anchors (`MEAL_COLOUR_HEX` in `fluid-appearance.mjs`):
oat-brown #9A7B4F, garden-green #4E7A2E, tomato-red #B33A26, bile-green
#5A7A1E, beet-red #A4133C, turmeric-gold #D9A41B, berry-purple #5B2A6E,
charcoal-black #1E1E1E, blue-dye #2456C8, curry-orange #C97A24,
spinach-green #3E6B2F, berry-pink #C23B6E, clear #E6E1CE, mixed #8A6D4B.
A meal may carry `colour_hex` directly, which wins — that is the dye
route: dyed food comes back out dyed.

**Visual proof.** The sweep (`biology-runtime/sweep-fluid-appearance.mjs`)
renders its swatch sheet from the layer's own hex outputs — the working
visual proof of the palettes. VISUAL-INDEX.md already holds the Bristol
stool chart (Wikimedia Commons, CC BY-SA 3.0). **Gaps (logged):** the
Armstrong urine-colour chart figure gap is **FILLED (2026-11-09)** —
`visual/fluids/armstrong-urine-colour-chart.jpg` +
`armstrong-rgb-plate.png` (PR #141) and
`armstrong-urine-colour-chart-photo.jpg`, the Wardenaar photograph of
the physical chart (PR #143); **chromhidrosis
photograph — FILLED (2026-11-09, owner LICENCE-NOT-A-GATE law):**
`visual/fluids/chromhidrosis-clinical-photo.jpg` — Alhudaif et al.,
"Facial Apocrine Chromhidrosis: A Case Report", Cureus 2024
(https://pmc.ncbi.nlm.nih.gov/articles/PMC10908344/, Figure 1), CC BY
4.0, byte-identical to the journal's Figure 1 image; no vomit-colour
plate.
