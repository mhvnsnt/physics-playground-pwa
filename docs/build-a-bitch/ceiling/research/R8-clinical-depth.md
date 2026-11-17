# R8 — CLINICAL / SCIENTIFIC DEPTH

**Lane:** R8, CEILING-100 program · **Date:** 2026-11-16 · **Status:** RESEARCH ONLY — zero repo writes, zero PRs, no purchases, no sign-ins, no downloads of paid/cracked tools. Public docs/pages/papers only.
**Owner order behind this lane:** CEILING program 2026-11-16 ~11:14–11:17 EST + clarification ~11:20 EST + go-ahead ~11:25 EST (full list confirmed, research stays OPEN — new finds keep getting ranked and wired as they land).
**The bar (owner's words):** "they must hook a finger in the cheek and stretch it; fart / butthole opens; actually take a shit, a piss, throw up — and you can TELL." Backend very scientific and physics-based; frontend fun / experience / immersion.

## Method + evidence labels (same as the realism-stack log)

- **FETCH-VERIFIED** — page bytes fetched in this run (browser.open). Only two sources reach this in this lane: the CMU FACS table and the Open Anatomy Project homepage.
- **SEARCH-VERIFIED** — page text seen in search results, no direct fetch. Ranked, but a pull lane must direct-fetch before trusting it.
- **UNVERIFIED** — fetch failed or not attempted this run. Never ranked. Exact reason recorded.
- **BROWSER-GATED** — needs a live-browser check (login/JS/download button). Listed, never faked.
- **Licence never gates a pull-in** (owner law) — licence is logged honestly next to every item.
- **Clinical rule (this lane):** every parameter carries source + value + unit. No invented physiology, no guessed numbers. Where the literature has no number, the parameter is a named GAP, not a filled-in guess.

## §0 — What already exists (read first; this lane BUILDS ON it, does not redo it)

Read from `origin/main` of `mhvnsnt/physics-playground-pwa` (local clone is on stale branch `v71-models`; the biology dirs do not exist in the working tree — a pull lane must work from `main`):

- **`docs/build-a-bitch/biology-profiles/` — 46 profiles, schema `biology-profile/v1`.** Adri (`adri-biology-profile-v1.json`) is the model: 46 fields, every field `{class, value, unit, sampled_percentile, distribution_source, confidence: "design-seed"}`. Existing fields R8 reuses (do NOT duplicate): `gastric_capacity_class` (800 mL), `gastric_emptying_halftime_solids_min` (110 min), `gastric_emptying_halftime_liquids_min` (30 min), `whole_gut_transit_h` (30–65 h), `bowel_events_per_week` (4), `stool_form_typical` (Bristol 2), `bladder_capacity_class` (320 mL), `urge_threshold_fraction` (0.35), `urine_production_rate_class` (0.55 mL/kg/h), `void_frequency_typical_per_day` (5), `gag_reflex_class` (sensitive), `gag_threshold` (0.15, 0–1), `gag_adaptation_rate` (slow), `vomit_threshold` (0.45, 0–1), `lubrication_class/onset_s/rate_gain/modifiers`, `rectal_mucus_baseline`, `arousal_fluid_coupling` (0.7 gain), `vaginal_length_anterior_resting_cm` (5.6), `vaginal_length_posterior_fornix_cm` (8.2), `aroused_length_gain_cm` (2.4), `pelvic_floor_tone_class` (22 cmH2O squeeze), `vaginal_compliance_class` (high — **flagged in-profile: quantitative compliance curves do NOT exist in open literature**), `anal_sphincter_tone_class` (48 mmHg resting), `compliance_arousal_delta` (0.5), `tone_recovery_rate` (0.5/h), `saliva_rate_class` (0.7 L/day), `sweat_rate_class`, `sebum_level_class`, `cervical_mucus_pattern` (20–60 → 600 mg/day), `discharge_baseline` (1.2 mL/day), `cycle_length_days` (33), `cycle_weight_water_range_kg` (0.3–1.1), `cycle_effects`, habit axes, `health_flags` (ibs-leaning).
- **`reaction_profile` (computed, §4 of BIOLOGY-SYSTEM):** `oral`, `impact`, `stretch`, `bdsm_restraint` — computed from the classes above, never an authored script. **Concordance rule (binding, carries into every new field below): physical signs are never coded as desire/consent** (genital–subjective concordance r~0.26, Chivers 2010). New R8 fields must feed `reaction_profile` as physical-parameter ranges only.
- **`docs/build-a-bitch/biology-runtime/`:** `body-state.mjs` (BODY-STATE.md event model), `deformation.mjs`, `tissue-response.mjs`, `organ-reactivity.mjs`, `emission-patterns.mjs` + data, `fluid-appearance.mjs`, `materials.mjs` + data, `mass-models.json`, `derive_mass_models.py`. The runtime today outputs **numbers + approximations (fluid appearance ramps, colours, capacities) — NOT sims** (realism-stack log §"WHAT ALREADY EXISTS"). R8's parameters are the numbers that turn those approximations into sim inputs.
- **`docs/build-a-bitch/BIOLOGY-SYSTEM.md` (642 lines):** design + population numbers, sourced from in-repo `research_notes/character-biology-variation-science-20261109-0503/report.md` (BIO-RESEARCH). Sizes layer is a pure function of the measurement sheet (US Navy / Siri / Brozek / de Leva 1996 female segment masses). **No FLAME/SMPL-family data or code anywhere in this system** — R8 honours that: no SMPL/FLAME-derived parameter is proposed.
- **`docs/build-a-bitch/BIOLOGY-TOP-10.md`:** already pulled/wired — Pulse Physiology Engine (Kitware), BioGears (ARA), ANSUR II, HuBMAP HRA 3D Reference Organs, BodyParts3D/Anatomography (DBCLS). Documented-not-pulled — Visible Human Project, SCUM metabolism sim, ISO 8559, **Zygote 3D Anatomy (paid — methods reference only)**, Complete Anatomy (3D4Medical/Elsevier, paid). R8 does not re-rank these; it adds what they don't cover.
- **`docs/build-a-bitch/INVOLUNTARY-TOP-10.md`:** already ranked — NeuroKit2 (physiology signals), Py-Feat (FACS AU analysis), OpenSeeFace, L2CS-Net (gaze), pymovements, HeartPy (HR/HRV), MuJoCo, OpenSim, Rhubarb Lip Sync, CREPE. R8 does not re-rank these; it adds the reflex-arc physiology and the face/body parameters they consume.
- **`docs/build-a-bitch/GAG-VOMIT-SCIENCE.md` (556 lines):** already covers the emetic sequence + phases, the one direct human pressure dataset, gag reflex, volumes, stream velocity/range (never measured), throat distension/"throat bulge" evidence status, mess physiology production caps, the gagging face (FACS), risk limits as data, 3D reproduction. R8 adds only what it lacks: swallow timing (ASPEKT), LES/UES pressures, CTZ receptor detail.
- **`docs/build-a-bitch/ORGAN-REACTIVITY-SCIENCE.md`, `LIVING-ORGANS.md`, `DEFORMATION-SCIENCE.md`, `BIOLOGICAL-MATERIALS.md`, `FACE-PARAMS-SCHEMA.md`, `FLUID-VARIANCE-SPEC.md`, `EMISSION-PATTERNS.md`, `EXPANSION-ENVELOPES.md`, `THROAT-GAP-HUNT.md`:** read by heading only this run; R8's new parameters are written to slot into them, not to restate them.
- **Realism-stack living log** (`~/workspace/_realism-stack-20261116/REALISM-STACK.md` v1.3): clinical depth was logged there as order only (2026-11-16 ~09:15, ~09:19 anatomy scope) with no ranked clinical sources yet — R8 is the first ranked clinical source list. Its §2 (facial expressions) already ranks OpenFaceFX, three-mediapipe-rig, Audio2Face-3D, CodeTalker — R8's FACS section complements, does not duplicate.

**Net effect:** the existing system already has the profile schema, the runtime shell, the gag/vomit science, the FACS tooling, and the physiology engines. What it does NOT have — R8's job — is: (1) sphincter mechanics as sim numbers (squeeze, RAIR, canal length), (2) vaginal/orgasm timing numbers, (3) swallow/LES/UES timing + pressures, (4) a vagus-nerve reflex-arc model tying gag/vomit/defecation/micturition together, (5) skin/fat/muscle stretch constitutive numbers, (6) male-side fluid numbers (all 46 profiles are female), (7) pupil/blink/blush involuntary face numbers, (8) a ranked atlas list beyond BodyParts3D/HRA.

---

## §1 — SPHINCTER (anal + urethral)

The owner's bar item #2 ("fart / butthole opens") is an orifice state machine: resting tone → RAIR relaxation → voluntary squeeze → distension opening. The existing profile has ONE anal number (`anal_sphincter_tone_class`, 48 mmHg resting). The rest is missing.

### Ranked sources

| Rank | Source | Covers | Licence | Pullability | Evidence |
|---|---|---|---|---|---|
| 1 | **London Classification + standardised HR-ARM protocol** (Carrington et al., *Neurogastroenterol Motil* 2020; BSG ARM template report) — normal values: mean resting 45 mmHg (range 33–101), incremental squeeze 118 mmHg (45–315), anal canal length 3.6 cm (2.3–4.9), endurance squeeze 30 s | The standard test protocol + the normal-value tables a sim calibrates against | Paper: journal copyright; values are facts, citable | SEARCH-VERIFIED (BSG template PDF text seen) — pull lane: fetch Carrington 2020 via PMC | SEARCH-VERIFIED |
| 2 | **Sharma et al. 2021, multicentre portable-manometry normals** (via Medspira mcompass guideline, Table of Reference Normal Values) — female <50 y: resting 58–90 mmHg; female ≥50 y: 44–59 mmHg; male resting 64–88 mmHg; squeeze female <50 y ≥123 mmHg, ≥50 y ≥99 mmHg, male ≥174 mmHg; IAS provides 75–80% of resting pressure | Sex/age-stratified resting + squeeze — directly feeds per-character draws | Guideline PDF: vendor doc, values cite Sharma 2021 | SEARCH-VERIFIED (PDF text seen) | SEARCH-VERIFIED |
| 3 | **Normal values of HRAM in healthy Indians** (JNM 2022, PMC9274462) — median resting 88 mmHg (M) / 94 mmHg (F), max squeeze 165 / 147 mmHg, squeeze increment 90 / 66 mmHg, endurance squeeze 136 / 127 mmHg, balloon expulsion | Independent HRAM cohort, confirms the ranges above with n=93 | Open access (PMC) | SEARCH-VERIFIED (PMC abstract + Table 2 seen) | SEARCH-VERIFIED |
| 4 | **StatPearls / NCBI Bookshelf — Physiology, Defecation; Physiology, Micturition** (free, CC BY) | RAIR mechanism, defecation reflex arc, detrusor/sphincter coordination | CC BY (NCBI Bookshelf) | SEARCH-VERIFIED — direct-fetch Bookshelf pages in pull round | SEARCH-VERIFIED |
| 5 | **Levin — anorectum continence/defecation hypothesis** (pelviperineology.org / anorectalmalformations.com) — 4-level rectal pressure model: BRP → TLP-1 (RAIR) → TLP-2 (urge) → TLP-3 (defecation); RAIR provoked by 20–50 cm³ rectal air | The only threshold-ladder model found — maps straight onto a state machine | Free web article, licence unclear — log as unclear | SEARCH-VERIFIED | SEARCH-VERIFIED |

### Implementable parameters

| Parameter | Value | Unit | Source |
|---|---|---|---|
| `anal_resting_pressure_mean` (population) | 45 | mmHg (range 33–101) | Carrington et al. 2020 via BSG template |
| `anal_resting_pressure_female_lt50` | 58–90 | mmHg | Sharma 2021 via Medspira |
| `anal_resting_pressure_female_ge50` | 44–59 | mmHg | Sharma 2021 via Medspira |
| `anal_squeeze_incremental_mean` | 118 | mmHg (range 45–315) | Carrington 2020 via BSG |
| `anal_squeeze_min_female_lt50` | 123 | mmHg (lower bound) | Sharma 2021 via Medspira |
| `anal_squeeze_max_median_F` | 147 | mmHg (range 83–259) | JNM 2022 HRAM cohort |
| `anal_canal_length` | 3.6 | cm (range 2.3–4.9; general 3–4) | BSG template; BHN |
| `ias_share_of_resting_pressure` | 75–80 | % | Medspira guideline |
| `endurance_squeeze_duration` | 30 | s (maintained ≥50% max) | BSG template; Medspira |
| `rair_trigger_volume` | 20–50 | cm³ rectal air/distension | Levin anorectum hypothesis |
| `rair_effect` | IAS relaxation on rectal distension; EAS + puborectalis contract (inhibitory reaction), then adaptation | — (mechanism) | Levin; RAIR definition (Brainscape/standard teaching) |
| `recto_vesicourethral_reflex_latency` | 16.8 ± 2.4 | ms (range 14–21) | Shafik et al., PMC2032007 (n=22) |
| `recto_vesicourethral_reflex_threshold` | 100 | mL rectal distension (50 mL: no response) | Shafik et al., PMC2032007 |
| `basal_vesical_pressure` | 7.2 ± 1.2 | cmH2O | Shafik et al., PMC2032007 |
| `posterior_urethral_pressure_basal` | 63.7 ± 4.8 | cmH2O | Shafik et al., PMC2032007 |

### Mapping onto the existing schema

- `anal_sphincter_tone_class` — EXISTS (Adri 48 mmHg). **Recalibrate, don't replace:** 48 mmHg sits inside Carrington 33–101 but below Sharma female <50 y 58–90 — the profile's Chaliha-2007 scale (mean 59, 95% range 29–90) is a different manometry generation; add a `manometry_system` tag to the field so generations aren't mixed.
- **NEW FIELD NEEDED:** `anal_squeeze_pressure_max_mmHg` (value + unit + source, same `{class, value, unit, ...}` shape).
- **NEW FIELD NEEDED:** `anal_canal_length_cm`.
- **NEW FIELD NEEDED:** `rair_present` (bool/class) + `rair_trigger_volume_mL` — feeds `reaction_profile.stretch` and the defecation state machine in `body-state.mjs`.
- **NEW FIELD NEEDED:** `urethral_sphincter_pressure_cmH2O` (basal posterior urethral pressure) — feeds the micturition state machine.
- **NEW:** a `sphincter_state_machine` in `biology-runtime/` (resting → RAIR → urge → void/defecate → recovery), driven by the Levin TLP ladder — new runtime module, not a profile field.

### Gaps

- No published curve of anal **diameter vs pressure** (how wide the orifice opens at a given rectal pressure) — the "butthole opens" visual has no citable aperture curve. Design-parameter until measured.
- No sex-stratified RAIR latency numbers found this run.
- Flatus: no verified daily volume / per-event volume number found this run (searched, no citable figure surfaced) — GAP, do not guess.

---

## §2 — VAGINAL ANATOMY + THE SCIENCE OF ORGASM

Existing profile already has lengths (5.6 cm anterior, 8.2 cm posterior fornix, +2.4 cm aroused gain), pelvic-floor tone (22 cmH2O), compliance class (flagged: no quantitative curves exist). R8 adds widths, arousal geometry, and orgasm timing.

### Ranked sources

| Rank | Source | Covers | Licence | Pullability | Evidence |
|---|---|---|---|---|---|
| 1 | **Barnhart et al. 2006, "Baseline dimensions of the human vagina", *Hum Reprod* 21(6):1618–22, PMID 16478763** — MRI, 28 women, 77 scans | The baseline dataset: length, 3 widths, variation | Journal copyright; abstract + values citable via PubMed | SEARCH-VERIFIED (PubMed abstract seen) — pull lane: fetch full text/PMC | SEARCH-VERIFIED |
| 2 | **Levin et al. 2016, ICSM Committee 13A, *J Sex Med* 13(5):733–759** — physiology of female sexual function (consensus review) | Arousal expansion, vagino-cervical elevation, what is/isn't evidenced | Journal copyright | SEARCH-VERIFIED (cited in secondary sources) | SEARCH-VERIFIED |
| 3 | **Schultz et al. 1999, *BMJ* 319:1596–1600** — MRI of genitals during coitus/arousal | Uterus rises ~2.4 cm, anterior wall lengthens ~1 cm; M&J 50–100% uterine-volume claim NOT reproduced | BMJ — free to read | SEARCH-VERIFIED (secondary summary seen) | SEARCH-VERIFIED |
| 4 | **Bohlen et al. 1982, *Arch Sex Behav* 11(5):367–386, PMID 7181645** — pelvic contractions in 11 women, self-stimulated orgasm | The orgasm timing numbers: intervals, 3 patterns, 2/11 no regular contractions | Journal copyright | SEARCH-VERIFIED (cited in ICS workshop + secondary) | SEARCH-VERIFIED |
| 5 | **Masters & Johnson 1966, *Human Sexual Response*** — 0.8 s contraction intervals, 3–15 contractions, arousal depth 7–8 → 11–12 cm | The canonical timing + depth numbers (old, small-n, still the reference) | Book, copyrighted | SEARCH-VERIFIED (cited widely; full text not fetched) | SEARCH-VERIFIED |
| 6 | **Janssen et al. 2008, *Arch Sex Behav* 37:279–285** — 8–13 Hz rectal-pressure fluctuations as objective orgasm marker (n=23, 94% recognition) | An objective, measurable orgasm signal usable as a runtime detector | Journal copyright | SEARCH-VERIFIED (ResearchGate abstract seen) | SEARCH-VERIFIED |

### Implementable parameters

| Parameter | Value | Unit | Source |
|---|---|---|---|
| `vaginal_length_mean` | 62.7 | mm (range 40.8–95.0) | Barnhart 2006 |
| `vaginal_width_proximal` | 32.5 | mm | Barnhart 2006 |
| `vaginal_width_pelvic_diaphragm` | 27.8 | mm | Barnhart 2006 |
| `vaginal_width_introitus` | 26.2 | mm | Barnhart 2006 |
| `vaginal_depth_unaroused_MJ` | 7–8 | cm | Masters & Johnson 1966 |
| `vaginal_depth_aroused_MJ` | 11–12 | cm | Masters & Johnson 1966 |
| `uterine_rise_arousal` | ~2.4 | cm | Schultz 1999 |
| `anterior_wall_lengthening_arousal` | ~1 | cm | Schultz 1999 |
| `orgasm_contraction_interval` | ~0.8 | s (first intervals; lengthens ~0.1 s per contraction, Bohlen) | Masters & Johnson 1966; Bohlen 1982 |
| `orgasm_contraction_count` | 3–15 | contractions | Masters & Johnson 1966 |
| `orgasm_contraction_patterns` | 3 patterns (few regular; ~2× regular; none despite reported orgasm — 2/11) | — (categorical) | Bohlen 1982 |
| `orgasm_rectal_pressure_alpha_band` | 8–13 | Hz fluctuations; 94% (29/31) recognition | Janssen 2008 |
| `orgasm_accompaniments` | sex flush maximal at orgasm; HR/BP/respiratory rate rise; myotonia then resolution | — (mechanism) | Meston et al. 2004 via de Sutter 2014; Masters & Johnson |

### Mapping onto the existing schema

- `vaginal_length_anterior_resting_cm` (5.6) — EXISTS; Barnhart mean 6.27 cm is the population anchor — keep per-character draw, note the anchor.
- **NEW FIELD NEEDED:** `vaginal_width_proximal_mm`, `vaginal_width_introitus_mm` (Barnhart widths — needed for any distension/deformation sim; length alone can't drive it).
- **NEW FIELD NEEDED:** `orgasm_contraction_interval_s` (default 0.8) + `orgasm_contraction_count_typical` (3–15) — feeds `reaction_profile` as a NEW `orgasm` output block (physical event timing only; concordance rule applies — contractions are a physical sign, never desire/consent).
- **NEW FIELD NEEDED:** `orgasm_pattern_class` (Bohlen types 1/2/3) — per-character variation, same design-seed shape.
- `vaginal_compliance_class` — EXISTS but flagged no-curves; **gap stands** (see Gaps).
- `pelvic_floor_tone_class` — EXISTS (22 cmH2O); Bohlen/Kegel link (stronger PC → stronger contractions) is qualitative — do not convert to a number without a source.

### Gaps

- **Quantitative vaginal compliance curves (pressure–volume / stress–strain) do NOT exist in open literature** — already flagged in Adri's profile; confirmed again this run. Any stretch sim uses a design-parameter curve labelled as such.
- No open dataset of vaginal wall thickness / rugae geometry usable as a mesh input.
- Clitoral anatomy dimensions: not searched deeply this run — GAP for a follow-up (O'Connell 2005 MRI clitoral anatomy is the known citation; not verified this run, do not rank).

---

## §3 — THROAT (swallowing, gag pathway, UES/LES)

GAG-VOMIT-SCIENCE.md already covers gag/vomit deeply. R8 adds swallow timing + sphincter pressures, which that doc does not parameterise.

### Ranked sources

| Rank | Source | Covers | Licence | Pullability | Evidence |
|---|---|---|---|---|---|
| 1 | **StatPearls — "Physiology, Swallowing" (NCBI Bookshelf, free)** | 3 phases; pharyngeal wave 20–40 cm/s; esophageal peristalsis 3–4 cm/s; swallow apnea 0.5–1.5 s; pharyngeal phase ~1 s, all-or-none | CC BY (StatPearls via NCBI) | SEARCH-VERIFIED (full article text seen in search) | SEARCH-VERIFIED |
| 2 | **StatPearls — "Physiology, Lower Esophageal Sphincter"** | LES tonic 15–30 mmHg; swallow relaxation ~5 s; TLESR 10–45 s, nadir 2 mmHg; gastric distension → vagovagal TLESR | CC BY | SEARCH-VERIFIED (article text seen) | SEARCH-VERIFIED |
| 3 | **Steele et al. 2019, ASPEKT method + 2023 reference values (via JSLHR 2024, PMC11253801)** | Swallow reaction time <400 ms (thin liquids), <800 ms (extremely thick); vallecular aggregation <1 s; frame-level timing method | PMC open access | SEARCH-VERIFIED (PMC article text seen) | SEARCH-VERIFIED |
| 4 | **StatPearls — "Physiology, Gag Reflex" (NBK554502, PMID 32119389)** | Afferent IX / efferent X, NTS; posterior pharynx/tonsil/base-of-tongue trigger zones | CC BY | SEARCH-VERIFIED (Bookshelf text seen) | SEARCH-VERIFIED |
| 5 | **StatPearls — "Physiology, Chemoreceptor Trigger Zone" (NBK537133)** | CTZ/area postrema receptors (5-HT3, D2, NK-1, opioid mu/kappa, H1/H2); NTS final common pathway; emetic CPG in retrofacial nucleus | CC BY | SEARCH-VERIFIED (Bookshelf text seen) | SEARCH-VERIFIED |

### Implementable parameters

| Parameter | Value | Unit | Source |
|---|---|---|---|
| `swallow_oral_phase_duration` | ~1 | s | StatPearls Swallowing; VFS teaching |
| `swallow_pharyngeal_phase_duration` | ~1 (range 1–2) | s | StatPearls Swallowing |
| `swallow_esophageal_phase_duration` | ~8–10 | s | StatPearls Swallowing; VFS teaching |
| `pharyngeal_wave_speed` | 20–40 | cm/s | StatPearls Swallowing |
| `esophageal_peristalsis_speed` | 3–4 | cm/s | StatPearls Swallowing |
| `swallow_apnea_duration` | 0.5–1.5 | s | StatPearls Swallowing |
| `swallow_reaction_time_thin` | <400 | ms | Steele 2019 via JSLHR 2024 |
| `swallow_reaction_time_thick` | <800 | ms (IDDSI Level 4) | Steele 2019 via JSLHR 2024 |
| `les_tonic_pressure` | 15–30 | mmHg (about 30 per StatPearls intro) | StatPearls LES |
| `les_relaxation_duration_swallow` | ~5 | s | StatPearls LES |
| `tlesr_duration` | 10–45 | s (nadir 2 mmHg) | StatPearls LES |
| `gag_afferent` / `gag_efferent` | IX / X via NTS | — (mechanism) | StatPearls Gag Reflex |
| `ctz_receptors` | 5-HT3, D2, NK-1, opioid mu/kappa, H1, H2 | — (mechanism) | StatPearls CTZ |

### Mapping onto the existing schema

- `gag_reflex_class` / `gag_threshold` / `gag_adaptation_rate` / `vomit_threshold` — EXIST. Add timing: **NEW FIELD NEEDED:** `swallow_pharyngeal_duration_s`, `swallow_reaction_time_ms` (per-character draws around the Steele norms) — feeds `reaction_profile.oral` alongside the existing gag fields.
- **NEW FIELD NEEDED:** `les_pressure_mmHg` (tonic, 15–30) — feeds a throat/UES/LES state machine in `biology-runtime/` (new module; GAG-VOMIT-SCIENCE §10's 3D reproduction section is the consumer).
- `saliva_rate_class` — EXISTS (0.7 L/day); swallow frequency (500–700/day) surfaced only in a weak secondary source (social video) — **not used; GAP** until a citable source is found.

### Gaps

- UES (upper esophageal sphincter) resting pressure: not verified this run — GAP (known literature exists; needs a fetch round).
- No citable number for throat distension diameter during a swallow ("throat bulge") — GAG-VOMIT-SCIENCE §6 already flags this as evidence-weak; stands.
- No citable swallow-frequency-per-day number from a primary source this run.

---

## §4 — VAGUS NERVE (the reflex-arc hub)

This is the new system R8 adds: the vagus is the single nerve tying gag, vomit, defecation urge, micturition inhibition, heart-rate, breathing, and blush-adjacent autonomic state together. The existing system has no vagus model — HeartPy (HRV) and NeuroKit2 are in INVOLUNTARY-TOP-10 but nothing wires them to a nerve model.

### Ranked sources

| Rank | Source | Covers | Licence | Pullability | Evidence |
|---|---|---|---|---|---|
| 1 | **StatPearls — "Neuroanatomy, Vagal Nerve Nuclei" (NBK545209)** | 4 medullary nuclei (DMNV, nucleus ambiguus, NTS, + spinal trigeminal); NTS = gag/cough/carotid-sinus/vomit afferent hub; area postrema → NTS → DMNV/ambiguus/rostral medulla | CC BY | SEARCH-VERIFIED (Bookshelf text seen) | SEARCH-VERIFIED |
| 2 | **Chang, Mashimo & Goyal 2003, *Am J Physiol Gastrointest Liver Physiol* 284(3):G357–66, PMID 12576302** — "Musings on the wanderer IV: vagal efferent projections to the gut" | Vago-vagal reflexes: LMN (nucleus ambiguus → striated orad gut) vs preganglionic DMNV (smooth muscle/secretory, parallel inhibitory + excitatory pathways); explains esophageal peristalsis, LES, pyloric sphincter | Journal copyright | SEARCH-VERIFIED (PubMed abstract seen) | SEARCH-VERIFIED |
| 3 | **Berthoud & Neuhuber 2000, *Auton Neurosci* 85:1–17, PMID 11189015** — functional/chemical anatomy of afferent vagal system | Afferent map (nodose ganglion → NTS) — the sensory half of every reflex below | Journal copyright | SEARCH-VERIFIED (cited in vagus literature) | SEARCH-VERIFIED |
| 4 | **StatPearls — "Neuroanatomy, Cranial Nerve 10 (Vagus Nerve)" (Kenny & Bordoni)** | Full CN X course: parasympathetic to all viscera neck → 2nd segment transverse colon (except adrenals); gag efferents; 5-HT3 gut afferents → vomiting; cervical stimulation → vasovagal response | CC BY | SEARCH-VERIFIED (cited in NBK545209 refs) | SEARCH-VERIFIED |

### Implementable parameters (mechanism-level — the vagus gives architecture, not per-character numbers)

| Parameter | Value | Unit | Source |
|---|---|---|---|
| `vagus_extent` | neck → 2nd segment of transverse colon; all viscera except adrenal glands | — (anatomy) | StatPearls CN X; Wikipedia vagus (secondary) |
| `vagal_nuclei` | DMNV (motor/secretory), nucleus ambiguus (branchiomotor: swallow/phonation), NTS (sensory hub), area postrema (CTZ, no blood–brain barrier) | — (anatomy) | StatPearls NBK545209 |
| `vago_vagal_limbs` | afferent: nodose ganglion → NTS; efferent LMN (ambiguus) + preganglionic (DMNV) | — (mechanism) | Chang 2003; Berthoud 2000 |
| `vagal_gag_limb` | efferent vagus fibres to pharynx/back of throat = gag reflex | — (mechanism) | StatPearls CN X |
| `vagal_vomit_limb` | 5-HT3 afferent stimulation in gut → NTS → emetic CPG | — (mechanism) | StatPearls CN X; StatPearls CTZ |
| `vasovagal_chain` | extreme catecholamine → paradoxical vasodilation + sympathetic withdrawal + parasympathetic (vagal) activation → hypotension, dizziness, syncope | — (mechanism) | PMC8661735 (COVID/autonomic review) |
| `vagal_satiation` | vagal afferents signal satiation; receptor knockout → hyperphagia | — (mechanism) | StatPearls CN X (cited) |

### Mapping onto the existing schema

- **NEW RUNTIME MODULE NEEDED (not a profile field):** `vagus.mjs` in `biology-runtime/` — a hub that takes one autonomic state (sympathetic/parasympathetic balance, driven by HeartPy HRV + NeuroKit2 signals already ranked in INVOLUNTARY-TOP-10) and fans out to: gag threshold modifier, vomit threshold modifier, LES relaxation, gastric motility, heart rate, respiratory rate, blush. This is the architectural win: today each reflex has its own threshold; the vagus model makes them co-vary like a real body.
- **NEW FIELD NEEDED (per-character):** `vagal_tone_class` (low/typical/high — design-seed class; HRV RMSSD is the measurable correlate, HeartPy already ranked) — feeds `reaction_profile` as a cross-system modifier.
- `gag_threshold`, `vomit_threshold`, `gastric_emptying_halftime_*` — EXIST; the vagus module becomes their shared upstream driver rather than each being independent.

### Gaps

- No open, implementable quantitative model of vagal tone → reflex-threshold gain (no equation, no gain coefficient in the literature found). The hub must ship with a labelled design-parameter gain until a source is found.
- HRV↔vagal-tone mapping (RMSSD norms by age/sex) not verified this run — follow-up fetch (HeartPy docs + Shaffer & Ginsberg 2017 HRV review).

---

## §5 — GI / BLADDER / INTESTINES (reflex arcs + flows)

Existing profile already has gastric capacity/emptying, transit, bowel frequency, Bristol form, bladder capacity/urge/production/void frequency. R8 adds the reflex arcs and the flow numbers that make "actually take a shit, a piss" readable.

### Ranked sources

| Rank | Source | Covers | Licence | Pullability | Evidence |
|---|---|---|---|---|---|
| 1 | **StatPearls — "Physiology, Defecation" / "Physiology, Micturition" (NCBI Bookshelf, free)** | Defecation reflex, RAIR, micturition reflex arc (PAG → PMC → sacral parasympathetic; Onuf's nucleus inhibition) | CC BY | SEARCH-VERIFIED (existence + standard content; direct-fetch in pull round) | SEARCH-VERIFIED |
| 2 | **Sakakibara et al. 2011, PMC3171780** — bladder/bowel/sexual dysfunction in Parkinson's (normal micturition circuitry review) | Storage reflex (pontine storage centre), voiding reflex (PAG + PMC, glutamate facilitatory / GABA+glycine inhibitory to Onuf's nucleus), detrusor M2/M3 + beta-3 receptors | PMC open access | SEARCH-VERIFIED (PMC text seen) | SEARCH-VERIFIED |
| 3 | **Shafik et al., PMC2032007** — recto-vesicourethral reflex (n=22) | Rectal distension ≥100 mL → vesical pressure down, urethral pressure up; latency 16.8 ms; why defecation aborts micturition | PMC open access | SEARCH-VERIFIED (PMC text seen) | SEARCH-VERIFIED |
| 4 | **Uroflowmetry nomogram (Indian population, PMC)** — Qmax by age/sex/volume | Peak urine flow numbers (see table) | PMC open access | SEARCH-VERIFIED (table text seen via secondary) | SEARCH-VERIFIED |

### Implementable parameters

| Parameter | Value | Unit | Source |
|---|---|---|---|
| `urine_flow_qmax_female_premenopausal` | 21.8 | mL/s (mean) | Uroflowmetry nomogram |
| `urine_flow_qmax_female_postmenopausal` | 17.6 | mL/s (mean) | Uroflowmetry nomogram |
| `urine_flow_qmax_normal_range` | 11–20 | mL/s (typical adult) | Clinical teaching (Dr Schoeman) |
| `urine_flow_avg_female_premenopausal` | 12.0 | mL/s | Uroflowmetry nomogram |
| `urine_output_daily` | 800–2000 | mL/day | Standard vitals teaching |
| `bladder_first_sensation` | 150–200 | mL (already in profile as urge_threshold_fraction 0.35) | BIO-RESEARCH §3.4 (profile source) |
| `micturition_arc` | PAG → PMC → sacral parasympathetic (detrusor contraction) + GABA/glycine inhibition of Onuf's nucleus (sphincter relaxation) | — (mechanism) | Sakakibara 2011 |
| `defecation_arc` | rectal distension → RAIR (IAS relax, EAS/PRM contract) → adaptation → urge (TLP-2) → Valsalva + levator ani opens canal (TLP-3) | — (mechanism) | Levin; standard teaching |
| `whole_gut_transit` | 10–73 h, median ~28 h (already in profile) | h | BIO-RESEARCH §3.2 |

### Mapping onto the existing schema

- `bladder_capacity_class`, `urge_threshold_fraction`, `urine_production_rate_class`, `void_frequency_typical_per_day`, `bowel_*`, `whole_gut_transit_h`, `stool_form_typical` — EXIST.
- **NEW FIELD NEEDED:** `urine_flow_qmax_mL_s` (per-character draw around 21.8 pre-menopausal mean) — the number that makes a piss stream's speed/diameter readable; feeds `emission-patterns.mjs` + `fluid-appearance.mjs`.
- **NEW RUNTIME MODULE NEEDED:** `elimination.mjs` — one state machine for defecation + micturition sharing the Levin TLP ladder and the recto-vesicourethral cross-inhibition (can't do both at once — Shafik reflex). Consumes `body-state.mjs` events.
- `fiber_sensitivity`, `bowel_variance`, `habitual_fiber_class`, `hydration_habit_class`, `caffeine_use` — EXIST as modifiers.

### Gaps

- No citable stool volume/weight per event in the sources checked (Bristol form is in-profile; mass is not) — GAP.
- Colonic peristalsis speed: not verified this run (esophageal 3–4 cm/s is NOT colonic) — GAP, do not substitute.
- No citable flatus volume/velocity — GAP (see §1).

---

## §6 — BODY FLUIDS (incl. seminal fluids)

Existing profile has saliva, sweat, sebum, cervical mucus, discharge, rectal mucus, lubrication (flagged design-parameter). R8 adds the male-side numbers (all 46 profiles are female — male fluids need a schema extension) and the fluid physics anchors.

### Ranked sources

| Rank | Source | Covers | Licence | Pullability | Evidence |
|---|---|---|---|---|---|
| 1 | **WHO laboratory manual for the examination and processing of human semen, 6th ed. (2021)** — lower reference limits + medians | The semen standard (see table) | WHO publication (free to read) | SEARCH-VERIFIED (values corroborated across 4 secondary tabulations) | SEARCH-VERIFIED |
| 2 | **StatPearls / NCBI Bookshelf — physiology of lacrimation, salivation** (free) | Tear/saliva production mechanisms | CC BY | SEARCH-VERIFIED (existence; direct-fetch in pull round) | SEARCH-VERIFIED |
| 3 | **Existing in-repo: FLUID-VARIANCE-SPEC.md, FLUIDS-INVENTORY.md, EMISSION-PATTERNS.md, fluid-appearance.mjs** | Already-built fluid appearance/emission system | In-repo | Read by heading; R8 parameters feed these | In-repo |

### Implementable parameters

| Parameter | Value | Unit | Source |
|---|---|---|---|
| `semen_volume_lower_limit` | 1.4 | mL (95% CI 1.3–1.5; median 3.0) | WHO 2021, 6th ed. |
| `semen_concentration_lower_limit` | 16 | million/mL (CI 15–18; median 66) | WHO 2021 |
| `semen_total_count_lower_limit` | 39 | million/ejaculate (CI 35–40; median 210) | WHO 2021 |
| `semen_total_motility_lower_limit` | 42 | % (CI 40–43) | WHO 2021 |
| `semen_progressive_motility_lower_limit` | 30 | % (CI 29–31; median 55) | WHO 2021 |
| `semen_vitality_lower_limit` | 54 | % live (CI 50–56; median 78) | WHO 2021 |
| `semen_normal_forms_lower_limit` | 4 | % (CI 3.9–4.0; median 14) | WHO 2021 |
| `semen_ph_threshold` | >7.2 | pH | WHO 2021 (consensus) |
| `saliva_rate` | 0.5–1.5 | L/day (Adri draw 0.7) | BIO-RESEARCH §6 (profile source) |
| `tear_volume_total` | 6.5–8 | µL | Teaching flashcard set — WEAK, mark SEARCH-VERIFIED (low confidence) |
| `schirmer_normal` | ≥15 | mm wetting / 5 min (abnormal <5; equivocal 5–10) | Ophthalmology teaching (Springer TED chapter, open access) |
| `tear_breakup_time_normal` | 10 | s | Ophthalmology teaching |
| `urine_output_daily` | 800–2000 | mL/day | Standard vitals teaching |
| `cervical_mucus` | 20–60 → 600 | mg/day (→ ovulation) | BIO-RESEARCH §6 (profile source) |
| `discharge_baseline` | 1–5 | mL/day (Adri 1.2) | BIO-RESEARCH §6 (profile source) |

### Mapping onto the existing schema

- Female fluids — EXIST in profile. **No new female fluid fields needed** except tying `semen_*` nowhere (no male profiles exist).
- **NEW SCHEMA EXTENSION NEEDED:** male biology profiles (`biology-profile/v1` is female-only today; 46/46 female). Semen parameters belong in a male-profile extension with the same `{class, value, unit, distribution_source, confidence}` shape — do NOT bolt male fields onto female profiles.
- **NEW FIELD NEEDED (female):** `ejaculate_fluid_volume_mL` — female ejaculation fluid volume has NO population distribution in the sources checked (same standing gap as lubrication volume) — mark DESIGN-PARAMETER if added, never a measured claim.
- Feeds: `emission-patterns.mjs`, `fluid-appearance.mjs` (viscosity/colour/rate inputs now have citable anchors instead of pure design draws).

### Gaps

- Female ejaculation volume: no citable population data found — GAP (like lubrication volume).
- Vomit volume per event: GAG-VOMIT-SCIENCE §4 covers volumes — defer to it, not re-derived here.
- Sweat rate per-body-region (face vs torso) for blush/sweat visuals: not verified — GAP.

---

## §7 — FACIAL EXPRESSIONS / FACS (incl. involuntary face: blink, pupil, blush)

Defect 5 (facial expression accuracy) is R1's lane; R8 supplies the clinical coding layer R1 consumes. The realism-stack §2 already ranks OpenFaceFX / three-mediapipe-rig / Audio2Face-3D / CodeTalker as drivers. R8 ranks the CODING STANDARD + the open implementations + the involuntary face numbers.

### Ranked sources

| Rank | Source | Covers | Licence | Pullability | Evidence |
|---|---|---|---|---|---|
| 1 | **FACS AU table — CMU (cs.cmu.edu/afs/cs/project/face/www/facs.htm), Ekman & Friesen 1978, 2002 revision** | Full AU→muscle table (AU 1,2,4,5,6,7,9,10,11,12,13,14,15,16,17,18,20,22,23,24,25,26,27,28,41–46, head 51–58, eye 61–64), intensity A–E | FACS manual itself is paid (Paul Ekman Group); the AU→muscle table is public knowledge, reproduced at CMU | **FETCH-VERIFIED** (page fetched 2026-11-16, full table read) | FETCH-VERIFIED |
| 2 | **OpenFACS (Cuculo & D'Amelio 2019, Univ. of Milan, github.com/phuselab/openFACS)** — FACS-based 3D face animation system + Python API; AU intensity + activation speed; DAZ3D base model; 12-AU detector set (1,2,5,9,12,14,15,17,20,23,25,26) | The only open FACS→3D-face animator found: AU numbers in, expression out, real-time API | MIT | SEARCH-VERIFIED (repo + ResearchGate paper text seen) — pull lane: fetch repo | SEARCH-VERIFIED |
| 3 | **Py-Feat v2 (py-feat.org; Cheong et al. 2023)** — face detection, landmarks, AUs, emotions, gaze, head pose, 478-pt MediaPipe FaceMesh; pyfeat-live desktop app | AU detection from video (the measurement side) | Code MIT; weights/datasets separate terms | SEARCH-VERIFIED (site text seen) — already in INVOLUNTARY-TOP-10; listed here as the FACS consumer | SEARCH-VERIFIED |
| 4 | **OpenFace 2.2 (Baltrusaitis et al. 2018, CMU)** — AU extraction pipeline; pyfaceau Python port | Reference AU detector; validated | Models: CMU academic/non-profit/non-commercial ONLY; pyfaceau code CC BY-NC 4.0 | SEARCH-VERIFIED — **licence-gated for commercial use** (log honestly; research use fine) | SEARCH-VERIFIED |
| 5 | **Emotion prototypes (Cohn, Ambadar & Ekman 2005, via FACS literature)** | Happy 6+12; Sadness 1+4+15 (+6,11,17 variants); Surprise 1+2+5B+26/27; Fear 1+2+4+5+20+25/26; Anger 4+5+7+23; Disgust 9 (+15,16,17); Contempt R12A+R14A | Literature, citable | SEARCH-VERIFIED (table text seen) | SEARCH-VERIFIED |
| 6 | **GAG-VOMIT-SCIENCE.md §8 (in-repo)** — the gagging face, FACS-coded | Already-built gagging-face AU set | In-repo | In-repo — R8 does not redo | In-repo |

### Implementable parameters — FACS core (from the FETCH-VERIFIED CMU table)

| AU | Name | Muscle | Use in sim |
|---|---|---|---|
| 1 | Inner Brow Raiser | frontalis, pars medialis | sadness/surprise/fear |
| 2 | Outer Brow Raiser | frontalis, pars lateralis | surprise |
| 4 | Brow Lowerer | corrugator, depressor supercilii/glabellae | anger, sadness, effort, pain |
| 5 | Upper Lid Raiser | levator palpebrae superioris | surprise, fear, arousal widening |
| 6 | Cheek Raiser | orbicularis oculi, pars orbitalis | genuine smile (6+12), squint |
| 7 | Lid Tightener | orbicularis oculi, pars palpebralis | anger, effort |
| 9 | Nose Wrinkler | levator labii superioris alaeque nasi | disgust |
| 10 | Upper Lip Raiser | levator labii superioris | disgust, contempt |
| 12 | Lip Corner Puller | zygomaticus major | smile |
| 13 | Cheek Puffer | levator anguli oris (caninus) | cheek puff — **cheek-tent adjacent** |
| 14 | Dimpler | buccinator | contempt, cheek tension |
| 15 | Lip Corner Depressor | depressor anguli oris | sadness |
| 17 | Chin Raiser | mentalis | disgust, effort, pout |
| 18 | Lip Puckerer | incisivii labii | kiss/pout |
| 20 | Lip Stretcher | risorius + platysma | fear, grimace |
| 23 | Lip Tightener | orbicularis oris | anger, suppression |
| 25/26/27 | Lips Part / Jaw Drop / Mouth Stretch | depressor labii / masseter-relaxed / pterygoids+digastric | graded mouth opening — **gag/vomit/throat coupling** |
| 43/45 | Eyes Closed / Blink | levator relaxation + orbicularis palpebralis | blink driver |
| 51–58 | Head turn/up/down/tilt/forward/back | — | head pose codes |
| 61–64 | Eyes turn left/right/up/down | — | gaze codes |

Intensity scale: **A (trace) → E (maximum)** appended to AU number (e.g. AU 12C). Temporal segments: onset → apex → offset (FACS standard; no fixed ms values in the public table — timing is per-expression, see gaps).

### Implementable parameters — involuntary face (pupil, blink, blush, vitals)

| Parameter | Value | Unit | Source |
|---|---|---|---|
| `blink_rate_rest` | 15–20 | blinks/min (conversation 15–20; screen 5–7; driving 10–12) | Ophthalmology teaching (Springer TED ch., open access) |
| `blink_rate_screen` | 5–7 | blinks/min | Same |
| `pupil_latency` | 0.21 | s (±0.02) | MDPI Sports 2024 PLR study (adolescent rugby, n≈149) |
| `pupil_max_diameter_healthy` | 4.01 | mm (control mean; concussed 4.83) | Master et al., JAMA Ophthalmol 2020;138:1135–41 |
| `pupil_min_diameter_healthy` | 2.63 | mm (control mean) | Master et al. 2020 |
| `pupil_pct_constriction_healthy` | 33.66 | % | Master et al. 2020 |
| `pupil_avg_constriction_velocity_healthy` | 2.50 | mm/s (concussed 3.08) | Master et al. 2020 |
| `pupil_peak_constriction_velocity_healthy` | 3.91 | mm/s | Master et al. 2020 |
| `pupil_T75_redilation` | 1.51 | s (time to 75% redilation) | Master et al. 2020 |
| `blush_mechanism` | sympathetic → adrenaline → beta-adrenergic receptors dense in facial veins → vasodilation; visible in seconds; lasts seconds–minutes | — (mechanism) | Drummond 1997, Psychophysiology; Mellander 1982 (buccal veins) via secondary |
| `blush_distribution` | cheeks, ears, neck, upper chest | — (anatomy) | Standard teaching |
| `heart_rate_rest` | 60–100 | bpm | Medscape vitals; AHA/ACC |
| `respiratory_rate_rest` | 12–20 | breaths/min (12–18 per Medscape) | Medscape vitals; AHA/ACC |
| `blood_pressure_normal` | 90/60–120/80 | mmHg | Medscape vitals |

### Mapping onto the existing schema

- `FACE-PARAMS-SCHEMA.md` + GNM 383-param expression space (realism-stack §2) — EXIST. **Mapping:** FACS AU → ARKit-52 → per-model morph table is the integration path already specified in realism-stack §2. R8 adds: the AU table itself (FETCH-VERIFIED, citable) and the rule that **AU 13 (cheek puffer) + AU 14 (dimpler, buccinator) are the FACS codes for the cheek-tent defect** — defect 1's "dramatic lateral skin tenting" is AU 13/14 territory, not just contact drag.
- **NEW FIELD NEEDED:** `blink_rate_rest_per_min`, `pupil_latency_s`, `pupil_constriction_velocity_mm_s`, `blush_responsiveness_class` (design-seed class: low/typical/high — no population distribution found; label DESIGN-PARAMETER) — all feed a new `reaction_profile.involuntary_face` block.
- **NEW FIELD NEEDED:** `facs_au_weights` — per-character AU intensity caps (e.g. a character whose AU 12 maxes at C vs E) — design-seed, feeds the face driver.
- OpenFACS is the reference implementation for AU→mesh: pull lane ports its AU→morph-target table concept (MIT) onto the PP morph pipeline; do NOT port its DAZ3D base model (licence + topology-floor rules).

### Gaps

- FACS gives NO muscle-activation→millimetre-displacement numbers (the Wikipedia/FACS note is explicit: "FACS does not provide bio-mechanical information about the degree of muscle activation"). AU→mm displacement per model must be measured per model (R1's dense-tracking job) — GAP, not a literature number.
- No citable AU onset/apex/offset durations in ms for individual AUs in the public sources checked — GAP (timing must come from measured performance, e.g. Py-Feat/OpenFace traces).
- The FACS Manual itself (500+ pp, Ekman/Friesen/Hager 2002) is PAID — methods reference only; the CMU table + OpenFACS are the free working surface.
- Blush: no citable blood-flow (mL/min) or skin-redness (Δa* colorimetry) numbers found this run — GAP; blush ships as a design-parameter ramp (onset seconds, decay minutes) until measured.

---

## §8 — INVOLUNTARY REACTIONS (the reflex-arc layer)

Everything above converges here. The existing system already has NeuroKit2 / HeartPy / Py-Feat / OpenSeeFace (INVOLUNTARY-TOP-10) and `reaction_profile` (oral/impact/stretch/bdsm_restraint). R8 adds the arcs and the whole-body involuntary signals those tools measure.

### Ranked sources

| Rank | Source | Covers | Licence | Pullability | Evidence |
|---|---|---|---|---|---|
| 1 | **StatPearls (NCBI Bookshelf, CC BY)** — gag reflex, CTZ, vagal nuclei, swallowing, LES, defecation, micturition | The full reflex-arc set, free, citable | CC BY | SEARCH-VERIFIED | SEARCH-VERIFIED |
| 2 | **Chang 2003 (vago-vagal), Sakakibara 2011 (micturition circuitry), Shafik PMC2032007 (recto-vesicourethral)** | The three cross-organ reflex papers | Journal / PMC | SEARCH-VERIFIED | SEARCH-VERIFIED |
| 3 | **Bohlen 1982 + Janssen 2008 + Masters & Johnson 1966** | Orgasm as involuntary event (contractions, alpha-band marker) | Journal / book | SEARCH-VERIFIED | SEARCH-VERIFIED |
| 4 | **Master et al. 2020 PLR norms; Drummond 1997 blush; Mellander 1982** | Pupil + blush as autonomic readouts | Journal | SEARCH-VERIFIED | SEARCH-VERIFIED |

### The reflex-arc table (one row = one implementable state machine)

| Reflex | Afferent | Centre | Efferent | Effect (readable) | Latency / timing (sourced) |
|---|---|---|---|---|---|
| Gag | IX (post. pharynx, tonsil, tongue base) | NTS | X (nucleus ambiguus) | pharyngeal contraction, retch | — (no ms number found; GAP) |
| Vomit | CTZ (blood/CSF toxins) + gut 5-HT3 vagal afferents + vestibular + cortical | NTS → emetic CPG (in the retrofacial nucleus of the reticular formation) | diaphragm + abdominal wall + LES relaxation (TLESR 10–45 s) | retch → expulsion | TLESR 10–45 s; LES relax ~5 s (StatPearls) |
| Swallow | IX/X (palatoglossal arch) | medullary swallow centre | V, VII, IX, X, XII | pharyngeal wave 20–40 cm/s; apnea 0.5–1.5 s | SRT <400 ms thin (Steele) |
| Defecation | rectal stretch (pelvic splanchnic S2–S4) | sacral cord + brainstem | RAIR (IAS relax) + Valsalva + levator ani | IAS relax, canal opens, expulsion | RAIR trigger 20–50 cm³ (Levin) |
| Micturition | bladder stretch (pelvic S2–S4) | PAG → PMC | parasympathetic detrusor + Onuf's inhibition | detrusor contracts, sphincters relax, Qmax ~22 mL/s (F) | — (no ms number found; GAP) |
| Vasovagal | cervical vagal / pain / emotion | NTS → DMNV | vagal parasympathetic surge | hypotension, dizziness, syncope | catecholamine chain (PMC8661735) |
| Cough | X (airway irritant) | NTS | phrenic + intercostal + abdominal | explosive expiration | — (not parameterised this run; GAP) |
| Pupil light reflex | II (retina) → pretectal → Edinger-Westphal | midbrain | III (parasympathetic) | constriction | latency 0.21 s; T75 1.51 s (Master 2020) |
| Blush | social-threat → amygdala → sympathetic | cervical sympathetic ganglia | beta-adrenergic facial veins | visible reddening, seconds onset | onset seconds; lasts seconds–minutes (Drummond) |
| Orgasm | genital/pelvic afferents | spinal + brainstem + cortical | pelvic striated muscle (involuntary) | 0.8 s-interval contractions ×3–15; 8–13 Hz rectal-pressure alpha | 0.8 s; 8–13 Hz (Bohlen; Janssen) |
| Sex flush | arousal vasocongestion | sympathetic/parasympathetic | cutaneous vasodilation | chest/face flush, maximal at orgasm | — (qualitative; GAP for numbers) |

### Mapping onto the existing schema

- `reaction_profile` — EXISTS with 4 blocks. **NEW BLOCK NEEDED:** `reaction_profile.involuntary` (gag/vomit/swallow/defecation/micturition/vasovagal/pupil/blush/orgasm as computed physical outputs) — same rule: outputs are physical parameter ranges, never desire/consent.
- **NEW RUNTIME MODULE NEEDED:** `reflex-arcs.mjs` in `biology-runtime/` — the arc table above as code, driven by the `vagus.mjs` hub (§4). Consumers: `body-state.mjs` events, `organ-reactivity.mjs`, `emission-patterns.mjs`.
- HeartPy HRV + NeuroKit2 (already ranked) become the MEASUREMENT inputs to the vagus hub; Py-Feat/OpenFace (already ranked) become the MEASUREMENT inputs to the FACS layer.

### Gaps

- Gag-reflex latency (ms), micturition-reflex latency, cough latency: no citable ms numbers found this run — GAP.
- No open model of how arousal state modulates gag/vomit thresholds quantitatively (Adri's profile has `gag_threshold` 0.15 + `vomit_threshold` 0.45 as static draws; stress/arousal modifiers are qualitative) — GAP; the vagus hub ships with labelled design-parameter gains.
- Sex flush: no colorimetry/flow numbers — GAP.

---

## §9 — HOW THE TOP SYSTEMS IMPLEMENT THIS (methods reference only)

Paid systems are methods-reference only (never a purchase list, never download/crack). What each actually does, from verified sources:

| System | Clinical-depth mechanism (verified) | Licence | What we take (method, not code) |
|---|---|---|---|
| **Virt-A-Mate (MeshedVR, Unity)** | Soft-body physics + skin-accurate collisions + joint simulation; characters bend/jiggle/react to touch; VR-controller mocap recording; Naturalis plugin: softness/quickness/joint-mass per breast/glute, mass auto-estimated from actual volume, local-distortion + depth physics, mesh pressure (internal pressure force prevents volume loss on grab/collision) | Paid (free download, premium build; hub assets creator-owned) | Volume-preserving soft physics with internal pressure — the exact mechanism defect 1 (cheek tent) and the orifice work need; morph-driven deformation keyed to collision |
| **SexLab P+ (SLP-Community, Skyrim SE)** | Framework, not a sim: animation registry (SLSB JSON → compiled .slr, unlimited animations), stage/position tags, enjoyment system that detects interaction types via 3D physics + stage/position tags + arousal/sexuality/relationship, per-actor enjoyment, stamina/magicka minigame | Community framework; animation packs carry their own licences; LoversLab-hosted | Tag-driven stage/position animation registry + per-actor state (arousal as a state variable, not a script) — the registry/tag pattern ports to `reaction_profile`; the enjoyment minigame does NOT port (it gamifies arousal — concordance rule forbids coding physical response as desire) |
| **OStim NG (Skyrim SE, LoversLab)** | Smoother animations, motion detection, no FNIS dependency; modern SexLab alternative | Community mod | Motion-detection-driven scene sync — method note only |
| **DAZ Genesis 8/9 (DAZ Studio, free app; content paid)** | Morph-driven figures; dForce cloth/hair physics; bridges to Blender/UE/Unity; Genesis 8 is Kiriko's base (246 joints) — the biggest native morph ecosystem for face/body | DAZ EULA; morphs per-asset licence | Morph-target face/body as the deformation carrier (our models already work this way); dForce as the cloth/hair reference |
| **MetaHuman (Epic, free via UE)** | Creator blends preset faces; full rig + Animator (real-time facial capture from webcam); Mesh-to-MetaHuman from scan/footage | UE EULA (free to use; Epic terms) | Blendshape-based face + live capture pipeline as the benchmark for defect 5; sample data + rig/face spec to port (per PULL-100% order P1) |
| **Ziva VFX / ZivaRT (Unity, paid)** | FEM soft-tissue (muscle/fat/skin) trained offline, real-time runtime; the industry bar for anatomical deformation | Paid, proprietary | FEM-training-then-realtime pattern — matches the FEBio/Taichi offline-bake → runtime-driver pattern already in the realism log |
| **Koikatsu / Honey Select (Illusion, paid, Japan)** | Character-maker + pose/animation studio; morph-driven bodies; extensive modding (KKManager, plugins) | Paid, proprietary | NOT VERIFIED this run — no search attempted; do not rank until fetched |
| **Wild Life / Project H (paid adult games)** | — | Paid | NOT VERIFIED this run — do not rank until fetched |

**Honest summary:** no adult system found this run publishes a clinical/physiological model (no sphincter pressures, no reflex arcs, no vagus model — they all fake it with morphs + soft-body + canned animation). VaM's Naturalis mesh-pressure is the closest real mechanism. **That is the gap R8 fills and the reason the backend must be built from the physiology literature above, not copied from any adult game.** The adult systems supply interaction architecture (registries, tags, soft-body, morph carriers); the physiology supplies the numbers.

---

## §10 — RANKED MASTER LIST (pull order for the coordinator)

| # | Item | Licence | Pullability | Evidence | Feeds |
|---|---|---|---|---|---|
| 1 | FACS AU→muscle table (CMU) | Public table (manual paid) | **FETCH-VERIFIED** — already have it | FETCH-VERIFIED | Face driver, defect 5, cheek AU 13/14 |
| 2 | Open Anatomy Project (openanatomy.org) + OABrowser + 3D Slicer | Free/open; Slicer BSD-style open source | **FETCH-VERIFIED** (homepage) | FETCH-VERIFIED | Atlas reference; Slicer = mesh pipeline |
| 3 | StatPearls set (swallowing, LES, gag, CTZ, vagal nuclei, defecation, micturition) — NCBI Bookshelf | CC BY | SEARCH-VERIFIED; direct-fetch next | SEARCH-VERIFIED | Reflex arcs, throat, vagus |
| 4 | BodyParts3D 4.0 + Human Atlas explorer (MIT code, CC BY data) + Lorea atlas | MIT / CC BY 4.0 | SEARCH-VERIFIED; fetch repo next | SEARCH-VERIFIED | 3D anatomy meshes in-browser (Three.js — PWA-native) |
| 5 | OpenFACS (MIT) | MIT | SEARCH-VERIFIED; fetch repo next | SEARCH-VERIFIED | AU→mesh reference implementation |
| 6 | Barnhart 2006 (PMID 16478763) + Bohlen 1982 + Janssen 2008 + Schultz 1999 + Levin 2016 | Journal copyright (values citable) | SEARCH-VERIFIED; fetch via PubMed/PMC | SEARCH-VERIFIED | Vaginal/orgasm parameters |
| 7 | London Classification / Carrington 2020 + Sharma 2021 + JNM 2022 HRAM normals | Journal copyright (values citable) | SEARCH-VERIFIED | SEARCH-VERIFIED | Sphincter parameters |
| 8 | WHO semen manual 6th ed. 2021 | WHO (free to read) | SEARCH-VERIFIED | SEARCH-VERIFIED | Male fluid parameters |
| 9 | Py-Feat v2 (MIT code) | MIT code; weights separate | SEARCH-VERIFIED (already in INVOLUNTARY-TOP-10) | SEARCH-VERIFIED | AU measurement |
| 10 | Z-Anatomy (Blender template, CC BY-SA 4.0) + Open3Dmodel Leiden (CC BY-SA) | CC BY-SA 4.0 | SEARCH-VERIFIED | SEARCH-VERIFIED | Blender anatomy meshes |
| 11 | SOFA Framework + FEBio (open source) | SOFA: LGPL-ish open; FEBio: MIT-ish (verify at pull) | SEARCH-VERIFIED (already in realism log §8 #10 for FEBio) | SEARCH-VERIFIED | Offline soft-tissue FEM bake |
| 12 | VaM Naturalis docs (methods ref) | Paid product docs (free to read) | SEARCH-VERIFIED | SEARCH-VERIFIED | Mesh-pressure mechanism |
| 13 | SexLab P+ wiki/docs (methods ref) | Community docs (GitHub) | SEARCH-VERIFIED | SEARCH-VERIFIED | Registry/tag architecture |

**NOT RANKED (UNVERIFIED — do not use until fetched):** Koikatsu/Honey Select internals; Wild Life / Project H; Zygote free content (BIOLOGY-TOP-10 already lists Zygote as paid — methods reference only); Complete Anatomy (paid); OpenFace 2.2 models for commercial use (academic/non-commercial only — research use OK, ship use NO); flatus volume/velocity; UES resting pressure; colonic peristalsis speed; clitoral MRI dimensions (O'Connell 2005 — citation known, not verified this run).

---

## §11 — LIVING-LOG FINDINGS (fold-in format for REALISM-STACK.md)

Each finding: what, source, licence, status, gap.

1. **WHAT:** Sphincter sim numbers exist and are citable (resting 45 mmHg Carrington; female squeeze ≥123 mmHg Sharma; canal 3.6 cm; RAIR trigger 20–50 cm³; IAS 75–80% of resting). **SOURCE:** Carrington 2020 / Sharma 2021 / JNM 2022 / Levin. **LICENCE:** journal values, citable. **STATUS:** SEARCH-VERIFIED, ready for pull-round fetch. **GAP:** no diameter-vs-pressure aperture curve — "butthole opens" visual has no citable curve.
2. **WHAT:** Vaginal baseline + orgasm timing are citable (Barnhart 62.7 mm; M&J 0.8 s × 3–15; Bohlen 3 patterns; Janssen 8–13 Hz alpha marker, 94%). **SOURCE:** Barnhart 2006 / Bohlen 1982 / Janssen 2008. **LICENCE:** journal, citable. **STATUS:** SEARCH-VERIFIED. **GAP:** no quantitative vaginal compliance curves in open literature (already flagged in Adri profile).
3. **WHAT:** Swallow timing + LES pressures are citable and free (pharyngeal ~1 s at 20–40 cm/s; esophageal 3–4 cm/s; LES 15–30 mmHg, relax ~5 s; SRT <400 ms thin). **SOURCE:** StatPearls (CC BY) + Steele ASPEKT. **LICENCE:** CC BY / PMC open. **STATUS:** SEARCH-VERIFIED. **GAP:** UES pressure + throat-bulge diameter unverified.
4. **WHAT:** The vagus nerve is the hub tying gag/vomit/defecation/micturition together (NTS → DMNV/ambiguus; vago-vagal LMN vs preganglionic paths). **SOURCE:** StatPearls NBK545209 / Chang 2003. **LICENCE:** CC BY / journal. **STATUS:** SEARCH-VERIFIED. **GAP:** no quantitative vagal-tone→threshold gain equation — hub ships with labelled design gain.
5. **WHAT:** FACS AU table is FETCH-VERIFIED (CMU) and OpenFACS (MIT) is the open AU→mesh animator; AU 13/14 are the cheek-tent codes for defect 1. **SOURCE:** CMU FACS page / Cuculo & D'Amelio 2019. **LICENCE:** public table / MIT. **STATUS:** FETCH-VERIFIED (table) / SEARCH-VERIFIED (OpenFACS). **GAP:** FACS gives no AU→mm displacement numbers; timing must come from measured performance.
6. **WHAT:** Involuntary face numbers are citable (blink 15–20/min; pupil latency 0.21 s, T75 1.51 s, avg constriction 2.50 mm/s; blush = beta-adrenergic facial-vein dilation, seconds onset). **SOURCE:** Master 2020 / Drummond 1997 / ophthalmology teaching. **LICENCE:** journal / teaching. **STATUS:** SEARCH-VERIFIED. **GAP:** no blush colorimetry/flow numbers.
7. **WHAT:** WHO 2021 semen numbers are the male-fluid standard (volume 1.4 mL lower limit, median 3.0; concentration 16M/mL; total 39M). **SOURCE:** WHO 6th ed. 2021. **LICENCE:** WHO free-to-read. **STATUS:** SEARCH-VERIFIED. **GAP:** all 46 profiles are female — male-profile schema extension needed before these land anywhere.
8. **WHAT:** No adult system publishes a clinical model — they fake it with morphs + soft-body + canned animation; VaM Naturalis mesh-pressure is the closest real mechanism. **SOURCE:** VaM docs / SexLab P+ wiki (search-verified). **LICENCE:** methods reference only. **STATUS:** SEARCH-VERIFIED. **GAP:** the physiology backend must be built from literature, not copied from any adult game.
9. **WHAT:** New runtime modules needed (not profile fields): `vagus.mjs` (autonomic hub), `reflex-arcs.mjs` (arc table as code), `elimination.mjs` (defecation+micturition state machine), `sphincter_state_machine` (Levin TLP ladder). **SOURCE:** this report §§1,4,5,8. **LICENCE:** n/a (own build). **STATUS:** design — build lane. **GAP:** none; blocked only on build-lane scheduling.
10. **WHAT:** New profile fields needed: `anal_squeeze_pressure_max_mmHg`, `anal_canal_length_cm`, `rair_trigger_volume_mL`, `urethral_sphincter_pressure_cmH2O`, `vaginal_width_proximal_mm`, `vaginal_width_introitus_mm`, `orgasm_contraction_interval_s`, `orgasm_contraction_count_typical`, `orgasm_pattern_class`, `swallow_pharyngeal_duration_s`, `swallow_reaction_time_ms`, `les_pressure_mmHg`, `urine_flow_qmax_mL_s`, `vagal_tone_class`, `blink_rate_rest_per_min`, `pupil_latency_s`, `pupil_constriction_velocity_mm_s`, `blush_responsiveness_class`, `facs_au_weights`, + `reaction_profile.involuntary` block. **SOURCE:** this report. **LICENCE:** n/a. **STATUS:** schema v2 proposal — needs coordinator + schema owner sign-off before any profile is edited (RESEARCH ONLY lane: no edits made here).

---

## §12 — OPEN FINDINGS (owner go-ahead 2026-11-16 ~11:25 EST: research stays OPEN)

Anything else found that helps what we're building, ranked the same way (licence + pullability + gap) for a later wiring round:

| # | Finding | Source | Licence | Pullability | Gap / note |
|---|---|---|---|---|---|
| O1 | **Human Atlas explorer** (ashemag/human-atlas + llm-junkie/ha fork): BodyParts3D 4.0 as 2,234–2,444 selectable Three.js meshes, 15 systems, 3,432 concepts, ~33 MB, offline-capable, no account | GitHub (search-verified) | MIT code; CC BY 4.0 data | SEARCH-VERIFIED | Directly PWA-relevant (Three.js, same stack as PP) — the anatomy viewer PP doesn't have; female model is experimental (HRA-based) |
| O2 | **Lorea 3D Human Body Atlas** (lorea.app): BodyParts3D male + HRA female, 2,234 structures, 15 systems, browser, no account | Lorea (search-verified) | CC BY 4.0 datasets; MIT packaging | SEARCH-VERIFIED | Reference implementation of O1's data as a finished viewer |
| O3 | **Open3Dmodel (Leiden UMC / Utrecht / Maastricht / KU Leuven)**: open 3D anatomy model for education, CC BY-SA, built on BodyParts3D → Z-Anatomy lineage | anatomytool.org (search-verified) | CC BY-SA | SEARCH-VERIFIED | Teaching-grade meshes; licence is ShareAlike — log honestly |
| O4 | **3D Slicer + SlicerOpenAnatomy extension**: open-source medical imaging platform that produced all Open Anatomy atlases; one-click atlas export | slicer.org / PerkLab GitHub (search-verified via OAP pages) | Open source (BSD-style) | SEARCH-VERIFIED | The mesh pipeline for turning atlases into sim meshes |
| O5 | **ASPEKT method (Steele 2019)**: frame-level swallow-event timing from videofluoroscopy, open (ImageJ) | JSLHR / PMC11253801 | PMC open | SEARCH-VERIFIED | Timing method for throat work; also a template for timing other reflexes |
| O6 | **London Classification for HR-ARM**: standardised anorectal testing protocol + reporting template (BSG) | BSG template PDF | Clinical guideline (free) | SEARCH-VERIFIED | Standardises §1's numbers across labs/systems |
| O7 | **Rectal-pressure alpha-band orgasm marker (Janssen 2008)**: objective detector, not self-report | Arch Sex Behav 37:279–285 | Journal | SEARCH-VERIFIED | Gives the runtime an objective orgasm-event signal; concordance rule still applies (signal ≠ desire/consent) |
| O8 | **Schirmer / TBUT / tear volume**: eye-fluid numbers for crying/tearing visuals (≥15 mm/5 min; TBUT 10 s; 6.5–8 µL) | Ophthalmology teaching (open-access Springer ch.) | Teaching | SEARCH-VERIFIED (tear volume weak — flashcard source) | Crying is an involuntary expression the face system doesn't parameterise yet |
| O9 | **Taichi / MeshTaichi MLS-MPM GPU soft-body** (already in realism log ritual finding #2) | — | Apache-2.0 | Already logged | Not re-ranked; noted here because the cheek/pelvic-floor offline bake (§§1–2) is its first clinical use-case |
| O10 | **Zygote Body free content**: NOT verified free this run — Zygote is a paid library (BIOLOGY-TOP-10 already lists it as documented-not-pulled) | — | Paid | UNVERIFIED as free | Do not present as free; methods reference only if a pull lane confirms a free tier |

**Open-research standing note:** the named list is done and this report is complete, but per the 11:25 EST go-ahead the research stays open — if a later fetch round verifies O1–O10 (or finds better sources for the §1–§8 gaps: aperture curve, compliance curves, UES pressure, colonic peristalsis, flatus volume, gag/micturition latency, blush colorimetry, clitoral MRI), those findings get ranked the same way and folded into the living log. Nothing in this report was invented to fill a gap; every gap is named above.
