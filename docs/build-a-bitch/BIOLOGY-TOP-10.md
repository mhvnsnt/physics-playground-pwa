# Biology Top 10 — sources & systems for the Full Biology System

**Scope.** The ten highest-value sources/systems for realistic body
and biology simulation (BIOLOGY-SYSTEM.md), evaluated live
2026-11-09 from primary sources (publisher pages, licence texts,
official stores). Each entry records: what it is, what this project
takes from it, the licence/access evidence, and the verdict —
**pulled-and-wired** (its data/methods are in our pipeline under its
terms) or **documented-not-pulled** (recorded as a reference/gap;
nothing copied, no pull faked).

Licence hygiene follows the house rule: GPL/AGPL stays offline-only,
share-alike data is never silently shipped, and a documented gap
beats a dirty pull.

---

## Pulled-and-wired

### 1. Pulse Physiology Engine — Kitware

- **What:** The maintained open-source whole-body physiology engine:
  coupled cardiovascular, respiratory, renal, endocrine, nervous,
  tissue and **gastrointestinal** system models with feedback
  mechanisms — the closest existing machine to our §3 body-state
  design.
- **Taken:** The body-state architecture reference: system coupling,
  feedback structure, and rate-equation style for the digestion /
  renal / fluid processes in BIOLOGY-SYSTEM §3. Parameters are
  re-derived from our population sources; the engine itself is a
  design-time/offline reference (the PWA never ships a physiology
  engine binary, per ARCHITECTURE §1).
- **Evidence:** pulse.kitware.com (read 2026-11-09): "Open: Public
  repository managed by an experienced Kitware team with a
  permissible **Apache 2.0** license"; Pulse is "a significantly
  improved and extended fork from the DoD-funded BioGears program"
  and lists a Gastrointestinal Methodology among its organ systems.
- **Verdict: PULLED-AND-WIRED** (Apache-2.0; attribution retained).

### 2. BioGears Physiology Engine — Applied Research Associates (ARA)

- **What:** The original DoD-funded (TATRC) open-source physiology
  engine Pulse forked from. Its scenario vocabulary is the direct
  ancestor of our event model.
- **Taken:** The action/state vocabulary for the eat→digest→release
  loop: BioGears models a Gastrointestinal system and ships named
  actions including **Consume Meal** and **Urinate** — prior art
  that a meal is an event with content, not a hunger-bar refill.
  Cross-checked against Pulse (entry 1) where the two diverge.
- **Evidence:** biogearsengine.com FAQ (read 2026-11-09): "What
  open source license does BioGears Use? **Apache 2.0**"; system
  list includes Gastrointestinal; ARA is the developing company.
- **Verdict: PULLED-AND-WIRED** (Apache-2.0; attribution retained).

### 3. ANSUR II — US Army Anthropometric Survey (NSRDEC, 2012)

- **What:** One of the world's largest public anthropometric
  surveys: 93 directly-measured body dimensions plus weight on
  6,068 US Army personnel (4,082 men, **1,986 women**), with full
  methods and summary-statistics reports (NATICK/TR-15/007).
- **Taken:** The population-distribution backbone for the sizes
  layer: real joint distributions of stature/weight/bust/waist/hip
  to sanity-check measurement sheets and to draw plausible bodies.
  Public working CSVs via the Penn State OPEN Design Lab mirror.
- **Evidence:** NSRDEC released the raw data publicly in 2017
  (army.mil release, 2017-05-31); the Defense Centers for Public
  Health memorandum states the databases were "reviewed and cleared
  for UNLIMITED PUBLIC RELEASE". As a US Government work its
  public-domain status follows 17 USC §105; the host asks for a
  citation, which we give. **Caveat recorded:** a military
  population is not the civilian population — distributions are
  used as a reference envelope, flagged wherever they feed a draw.
- **Verdict: PULLED-AND-WIRED** (public release / public domain;
  citation: Gordon et al. 2015, NATICK/TR-15/007).

### 4. HuBMAP Human Reference Atlas (HRA) — 3D Reference Organs

- **What:** NIH HuBMAP's library of 3D reference organs with
  per-organ metadata and DOIs. The female set includes uterus,
  ovaries, fallopian tubes, mammary glands, bladder, kidneys, small
  and large intestine, liver, spleen, pancreas, lungs — the
  internal-anatomy roster our biology layer names.
- **Taken:** The female internal-anatomy placement/scale reference
  for any organ visualisation and for organ-capacity plausibility
  checks (bladder, stomach, uterus volumes) in profile design.
- **Evidence:** per-organ `metadata.json` records carry
  `license: https://creativecommons.org/licenses/by/4.0/` (CC BY
  4.0); the organs are built from Visible Human data (entry 6),
  whose NLM terms ask only the credit line "Courtesy of the U.S.
  National Library of Medicine". Attribution string shipped with
  any use: "3D Reference Organs of the Human Reference Atlas, NIH
  HuBMAP (humanatlas.io), CC BY 4.0 · Courtesy of the U.S. National
  Library of Medicine".
- **Verdict: PULLED-AND-WIRED** (CC BY 4.0, attribution as above).

### 5. BodyParts3D / Anatomography — DBCLS (Database Center for Life Science)

- **What:** Anatomical dictionary of 1,523 registered body parts as
  3D polygon data (OBJ), extracted from full-body MRI, with a
  part-name/concept hierarchy — the open anatomical vocabulary our
  organ naming aligns to.
- **Taken:** Offline anatomical reference: part nomenclature,
  relative placement and proportion checks.
- **Evidence — with a recorded discrepancy:** DBCLS's current
  licence page (updated 2025-02-27) states the data is under
  **CC BY 4.0**; the OBJ files' own headers still carry the original
  "CC Attribution-Share Alike 2.1 Japan" notice. Both texts are on
  record (lifesciencedb.jp licence page; archive README).
  **Disposition:** used offline as reference under the current
  CC BY 4.0 page with attribution ("BodyParts3D, © The Database
  Center for Life Science"); **no BodyParts3D geometry ships** in
  any build until the per-file licence state is resolved — the same
  quarantine discipline as the MPFB2 licence log. Also recorded:
  the reference body is an adult male MRI subject, so female
  internal anatomy defers to HRA (entry 4).
- **Verdict: PULLED (offline reference, attribution) — geometry
  quarantined pending licence-discrepancy resolution.**

---

## Documented-not-pulled

### 6. Visible Human Project — US National Library of Medicine

- **What:** The canonical complete male and female cadaver datasets
  (cryosection, CT, MRI) underlying much of entries 4–5.
- **Terms (verified 2026-11-09, nlm.nih.gov):** since July 2019 the
  old signed licence agreement is gone — the NLM Data License was
  replaced by general **Terms and Conditions**: no registration, no
  fee, acknowledgement of NLM required with any use, no implied
  endorsement. The pre-2019 regime (signed agreement, NLM could
  terminate and require data erasure) is historical.
- **Why not pulled:** the raw slice data (tens of GB of cadaver
  imagery) is far beyond this system's needs; the CC BY 4.0 HRA
  derivatives (entry 4) are the practical, already-cleared route to
  the same anatomy. Recorded here so the terms are on file if a
  future lane ever needs the primary data.

### 7. SCUM metabolism simulation — Gamepires

- **What:** The game-industry reference for shipped biology
  simulation: a full metabolic system tracking calories, macro-
  nutrient reserves and absorption speeds, vitamins/minerals, fat
  and muscle reserves, hydration and digestion in real time.
- **Design evidence (from the game's own shipped Codex/manual):**
  digestion is modelled as four organ fills — **Stomach →
  Intestines → Colon / Bladder**; you can vomit when the stomach
  reaches 50% fill; at 120% the stomach can rupture; defecation is
  possible at colon 50% and automatic (soiling) at 120%; excess
  energy/water intake depletes faster and fills intestines/bladder
  more quickly. This is the prior art our §3 state machine is
  benchmarked against — organ-fill thresholds and emergent release
  events, not hunger bars.
- **Why not pulled:** proprietary commercial game (Gamepires;
  Steam, 1.0 released 2025-06-17). No code, assets or text are
  copied; the organ-fill *pattern* is documented here as design
  prior art and our parameters come from physiology sources
  (entries 1–2) and the population research, not from SCUM's values.

### 8. ISO 8559 series — Size designation of clothes (ISO/TC 133)

- **What:** ISO 8559-1:2017 (anthropometric definitions for body
  measurement), -2 (primary/secondary dimension indicators), -3
  (methodology for body measurement tables) — the definitions our
  measurement sheet's field semantics align with.
- **Why not pulled:** ISO standards are sold per copy under
  single-user licences (ANSI Webstore lists 8559-1 PDF at $335,
  checked 2026-11-09). The text is not reproduced anywhere in this
  project; alignment is at the level of measurement names and
  landmarks, which our sheet already follows. A purchase is an
  owner decision, recorded as an open option, not a gap in the
  system. (EN 13402-3, the CEN sizing standard behind §1.2's cup
  table, is in the same position: the implemented table is the
  method as published in industry references summarising
  EN 13402-3:2017 Table A.9; the standard itself is not pulled.)

### 9. Zygote 3D Anatomy / Zygote Body — Zygote Media Group

- **What:** The leading commercial anatomical model library
  (originally Google Body), with complete male/female systems.
- **Why not pulled:** models are sold under Zygote's **Limited Use
  License Agreement** — personal, non-exclusive, non-transferable,
  fee-based, with redistribution prohibited and real-time/software
  use under separate subscription or royalty terms (licence text
  read 2026-11-09). Consumer Zygote Body subscriptions grant
  viewing, not game embedding. Nothing is used.

### 10. Complete Anatomy — 3D4Medical (Elsevier)

- **What:** The leading educational 3D anatomy platform: full
  female and male models, 12 systems, courses and clinical media.
- **Why not pulled:** access is by annual **subscription licence**
  (Student / Professional / Institutional tiers, 3D4Medical from
  Elsevier) for use inside its own apps; the licences grant no
  model export, redistribution or embedding rights for a game.
  Nothing is used.

---

## Also evaluated

- **CAESAR** (Civilian American and European Surface Anthropometry
  Resource — USAF/NATO + SAE International partnership; 4,400
  civilians, 3D surface scans): the civilian counterpart to ANSUR
  II, but the data is commercially licensed through SAE
  (partnership-fee model). **Documented-not-pulled** — ANSUR II
  (entry 3) covers the sampling need openly; CAESAR is the recorded
  upgrade path if civilian 3D-scan distributions are ever required
  and the owner approves a licence purchase.
- **Published clinical & sports-science methods** (not products —
  wired directly as formulas in BIOLOGY-SYSTEM §1–§3, cited there):
  Siri (1961) and Brozek (1963) body-density equations; Hodgdon &
  Beckett (1984) US Navy circumference method; Jackson-Pollock
  skinfold equations; de Leva (1996) segment parameters; the
  gastric-emptying scintigraphy consensus method (Tougas et al.,
  2000); Rome IV bowel-habit norms; the Bristol Stool Form Scale
  (Lewis & Heaton, 1997) as the stool-form vocabulary. Journal
  texts are not copied; the equations and category definitions are
  scientific methods in standard use.

## Status

Log established 2026-11-09. Pulled-and-wired: Pulse, BioGears,
ANSUR II, HuBMAP HRA. Pulled as offline reference with geometry
quarantined: BodyParts3D. Documented-not-pulled: Visible Human
(terms verified, derivatives used instead), SCUM, ISO 8559,
Zygote, Complete Anatomy, CAESAR. Population distributions for the
profile schema: **LANDED 2026-11-09** — sampled from
`research_notes/character-biology-variation-science-20261109-0503/
report.md` (cited as BIO-RESEARCH throughout BIOLOGY-SYSTEM.md);
fields with no population distribution in the literature (arousal
lubrication volume, compliance curves, "tightness") are flagged
DESIGN-PARAMETER in the schema, per that report's own findings.
