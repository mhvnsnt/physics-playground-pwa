# Bio-Response Simulation — Design (staged, not landed)

**Status:** STAGED ONLY. Module + tests live in `~/workspace/bio-response/`. Nothing pushed, nothing live.
**Date:** 2026-11-05. Jay's order: real physics, real simulation — not animation-based like HS2.
**Sources:** `RESEARCH-PHYSIOLOGY.md` (published research, cited) + `MEASUREMENTS.md` (our own tracked videos, recomputed). Read both before changing a number.
**Language rule:** system-level throughout, plain words first. No graphic detail, no erotica.
**Labelling rule:** every number is **[MEASURED]** (with source) or **[PROPOSED]** (tuning starting point). A number with no label is a bug.

---

## 1. What the module does

`bio-response.js` simulates how stimulation drives the body's reactions, in four coupled systems:

1. **Arousal build-up** — stimulation input (toy + zone + intensity + contact) raises arousal 0–1. Rates are [PROPOSED]; the principles are [MEASURED]: clitoral is the reliable route for most women, deep is slowest and needs high arousal first, holding a working rhythm matters.
2. **Spasm / tremor chains** — orgasm is a contraction series: 3–15 contractions at ~0.8 s intervals, pelvis-first propagation. Interval + count + order are [MEASURED]; tremor amplitude/frequency and inter-group delays are [PROPOSED] (no tremor Hz is measured anywhere — see §4).
3. **Fluids** — a state machine (dry → wetting → wet → resolution) for lubrication, plus two separate release events at orgasm: small-volume prostatic ejaculate (~0.9 mL, n=1) and large-volume bladder-sourced squirt (50–900 mL range, typical ~121 mL). Both are per-character [PROPOSED] flags; volumes are case-report values, never population constants.
4. **Vitals proxy** — heart rate / breathing from arousal. Endpoints [MEASURED] (plateau 100–160 bpm, peak up to 180 bpm lab ceiling, breathing up to 40+/min lab max); interpolation [PROPOSED]. The sim never pegs every orgasm at 180 bpm.

**What the module deliberately does NOT do:** it takes no vocalisation input — moaning is NOT an orgasm marker (Brewer & Hendrie 2011, n=71: orgasms peak in foreplay, vocalisation peaks around the partner's climax). It never mutates lust state — it SUGGESTS gains (capped at +6 and the stage cap) and the lust engine owns the meter. It never invents a belly-bulge threshold — the hook refuses to fire until the deformation system supplies a measured one (same pattern as `belly-bulge-hook.js`).

---

## 2. Per-toy effect table — measured vs proposed

| Toy | GLB on disk | Channel / zone | What is MEASURED | What is [PROPOSED] |
|---|---|---|---|---|
| Magic Wand (Hitachi-type) | MagicWand_phone.glb | clitoral / entry | 89/101 Hz, ~0.45 mm displacement, ~186 m/s² (Prause 2012, n=7 devices). 52.5% lifetime use; clinically best-documented route to orgasm for orgasm difficulty (Herbenick 2009 n=2,056). | Arousal rate 1.0 (reference rate — everything else is rated against the wand). Any time-to-orgasm number tied to wand speed. |
| Wand + internal attachment | MagicWand_phone.glb | internal / mid-anterior | NOTHING — no study tests attachments. Anatomy only: presses the CUV complex (Buisson 2014). | Rate 0.7. Any faster/slower/stronger claim vs external use. |
| Dildo — straight | DoggyDong_phone.glb | internal / mid-anterior | NOTHING per-shape. Penetration alone sufficient for 18.4% (Herbenick 2018). | Rate 0.6. Any shape-class bonus. |
| Dildo — curved / anterior-wall | DoggyDong_phone.glb | internal / mid-anterior | Anatomy only: curve presses the anterior wall, the CUV complex's vaginal face (Buisson 2014); 76% adjust angle to keep clitoral pressure (Hensel 2021 n=3,017). | Rate 0.7. Any measured advantage over straight — no head-to-head study exists. |
| Dildo — textured / ribbed | Corncob_phone.glb | internal / mid-anterior | NOTHING. No study measures texture effects. | Rate 0.6. Any texture bonus — pure invention. |
| Dildo — large / horse-style | HorseDilder_phone.glb | internal / deep | NEGATIVE finding: no optimal size exists; larger does not reliably increase pleasure (female-response.md §5). | Rate 0.5. Large is a peak ONLY when it matches her zone + rhythm; otherwise uncomfortable. Deep-zone gate applies. |
| Double-ended dildo | DoubleEnder_phone.glb | internal / mid-anterior | NOTHING. No tracked source. | Rate 0.6. |
| Floor / suction dildo | FloorDildo_phone.glb | internal / mid-anterior | NOTHING. No tracked source. | Rate 0.6. |
| Butt plug | (none — visible untracked in video 432) | anal / entry | NOTHING physiological. No anal-response lab study exists (RESEARCH §6.8). | Rate 0.4. Any arousal gain, any "fullness" number, any interaction with the vaginal contraction series. |
| Anal beads | BenWa_phone.glb (closest prop) | anal / entry | NOTHING. | Rate 0.4. |
| Suction / air-pulse | (none in Toybox 13) | clitoral / entry | NOTHING head-to-head vs vibration. "78% faster" is unverified; "under 3 min" is manufacturer research. | Rate 0.9 — promising, plausible, unproven vs vibration. NOT "faster". |
| Fingers / hands | (none) | both / mid-anterior | NOTHING tracked: video 433's hand is out of frame the whole segment. | Rate 0.7. Holding a working rhythm matters (consensus; no lab switch-point). |
| Cucumber (smooth rigid, oral) | (none) | oral / entry | THE ONLY object-tracked source: 24 stroke bursts, longest 8.5 s; tip–mouth FFT 1.66 Hz vs zero-crossing 2.98 Hz (episodic — report both); deepest hold f977; visibility 81.8%. (MEASUREMENTS.md §5) | Rate 0.6 — the track measures object timing, not arousal. Proximity is NOT contact. |
| Lube tube | LubeTube_phone.glb | none | Lubrication is a transudate, onset 10–30 s (M&J 1966). | Rate 0 — lube lowers friction, does not create arousal. |

**Bottom line:** the wand is the only toy with measured device numbers, and the cucumber is the only toy with measured use timing. Everything else in the table is anatomy-coupled guessing labelled [PROPOSED].

---

## 3. Reaction signatures — measured numbers + limits

### 3.1 From published research (RESEARCH-PHYSIOLOGY.md)

| Signature | Number | Source | Limit |
|---|---|---|---|
| Lubrication onset | 10–30 s after effective stimulation | Masters & Johnson 1966, lab n=694 | No volume in mL measured anywhere. |
| Orgasm contractions | ~0.8 s apart; 3–15 per orgasm (mild 3–5, intense 8–15); first 5–6 felt most; start 2–4 s after orgasm sensed | Masters & Johnson 1966 | Lab volunteers, 1960s cohort; averages, not per-person constants. |
| Spasm propagation | Pelvis first, then wider body (myotonia release) | Masters & Johnson 1966 | ORDER described; TIMING of spread NOT quantified. |
| Time to orgasm | 14 min partnered, 8 min solo (avg); difficulty group 17 min partnered | Rowland et al. 2018, n=2,304 self-report | Self-reported time; wide spread. Reference anchor, not a timer. |
| Clitoral necessity | 36.6% need it, 36.0% helps, 18.4% intercourse alone enough | Herbenick et al. 2018, n=1,055 probability sample | Survey, not lab. |
| Orgasm rate with/without clitoral stim | 51–60% vs 21–30% during intercourse | Shirazi et al. 2018, n=1,478 | Survey, online sample. |
| Wand device numbers | 89/101 Hz, ~0.45 mm, ~186 m/s² | Prause et al. 2012, n=7 devices | Lab accelerometer on housing, not in-body. |
| Ejaculate volume | ~0.9 mL, PSA ~3,990 ng/mL | Rubio-Casillas & Jannini 2011 | n=1 case report. Weakest sample in the file. |
| Squirt volume | ~121 mL typical; 50–900 mL via catheter | Rubio-Casillas 2011 n=1; Schubach 2001 n=7 | Bladder source confirmed (ultrasound Salama 2015 n=7; dye Inoue 2022 n=5). Prevalence 10–54% is definitional chaos (Pastor 2013: only 52 women objectively confirmed across 8 studies). |
| Heart rate | Plateau 100–160 bpm; peak up to 180 bpm | Masters & Johnson 1966 | 180 is a LAB MAXIMUM, not a norm (couples lab: rarely topped 130). |
| Breathing | Up to 40+ breaths/min at peak | Masters & Johnson 1966 | Lab maximum. |
| Vocalisation | NOT an orgasm marker | Brewer & Hendrie 2011, n=71 | 66% used vocal noises to help partner climax; 87% for partner's self-esteem. |
| Refractory | None in women; re-arousal in seconds–minutes; short post-orgasm sensitivity window | Masters & Johnson 1966 | Sensitivity duration unmeasured per person. |
| CUV coupling | Anterior wall + internal clitoris coupled; deep zone separate, slower (vagus route) | Buisson et al. 2014; Komisaruk 2004 (n=5 spinal-injury) | Coupling coefficients are extrapolation. |

### 3.2 From our own tracked videos (MEASUREMENTS.md)

Meter: 15-frame rolling-median detrend; FFT 0.5–12 Hz on runs ≥30 frames; teleport threshold 0.05 norm/frame; units normalised (proxy only, never tissue displacement, never cm).

| Signature | Number | Video | Limit |
|---|---|---|---|
| Oral rhythm | hip 1.25 Hz amp 0.0159 (episodic: two peaks, return to baseline) | 397 | No body-region CSVs; hip-centre proxy only; clip starts mid-act, no build-up measurable. |
| Oral rhythm | hip 1.41 Hz amp 0.0119 (flat, steady, no build) | 399 | Face blurred in source (1/2101). |
| Oral rhythm | hip 1.74 Hz amp 0.0225 (starts hot, decays) | 401 | Highest hip amplitude in the oral lane; starts mid-act. |
| Hold-phase oscillation | hip 2.60 Hz amp 0.0347 DURING the aperture hold | 429 | Hold has NO release in-window; face 32/2202. |
| Toy-engaged rhythm | hip 1.5–1.9 Hz amp 0.013–0.021, steady | 432 | Plug visible but untracked; aperture occluded/engaged. |
| Slow rhythm | hip 0.59–0.62 Hz amp 0.019–0.023 | 439 | Slowest in the set; 14.93 fps sampling. |
| Strike-cycle rhythm | hip ~1.0–1.09 Hz amp 0.0085–0.0138 | 442 | Individual strikes hand-keyed, not in CSVs; face 0/285. |
| Pegging rhythm | hip 0.95 Hz amp 0.0052 (cleanest track, 0 teleports) | 438 | Very small amplitude; face 0/250; prop untracked. |
| Cucumber bursts | 24 bursts, longest 8.5 s; FFT 1.66 Hz vs zero-crossing 2.98 Hz | masturhub-109026 | Oral only; pixels only; proximity ≠ contact. |
| Fluid events | NONE in any tracked video | 408, 409 | 408's excerpt is a pre-act domestic scene (act after the cut); 409's excerpt is a dating intro (no act at all). Both lane claims corrected — sub-variants stay OWED. |

**Corrections that must stick (do not re-cite the old numbers):** v155 "6.52 Hz hip" → 2.51 Hz jump-rope exercise (cross-segment mixed run ending in a tracker jump). v124 "6.06 Hz breast" → clothed posing motion, sides disagree (6.06 vs 1.33 Hz). v130 "breast 0.265" → turn/pose step in a dental ad. No peak above ~2.6 Hz survives as a stimulation tremor in any usable track.

---

## 4. What is NOT known (any number here would be invention)

From RESEARCH-PHYSIOLOGY.md §6 + MEASUREMENTS.md §7:

1. No per-toy-shape response data (no dildo/plug/bead shape-class study); no optimal size.
2. No tremor frequency/amplitude/propagation data for orgasm, per toy or otherwise.
3. No vibrator dose–response curve in humans; no human Krause tuning curve (40–80 Hz is mice).
4. No lubrication volume in mL; no per-stimulation-type latency table.
5. No suction-vs-vibration head-to-head trial.
6. No anal-stimulation response physiology.
7. No rhythmic-vs-constant head-to-head trial; no measured rhythm switch-point.
8. No desire-decay or refractory-duration numbers.
9. Ejaculation/squirting rests on n=1 + n=7 studies; prevalence is definitional chaos.
10. No lab vocalisation acoustics (Hz/dB norms do not exist).
11. No body-region channels exist for ANY stimulation video yet (batch-2 backfill owed).
12. No clean build → peak → decay single take with face + hip together exists.
13. No gaping hold WITH a release on camera (429's hold has none).
14. No fisting clip with the hand actually in frame (433 proves nothing).

---

## 5. Module API (`bio-response.js`)

- `createBioState(opts)` — arousal 0–1, stimSeconds, fluidState, lubrication, bladder, per-character variation (clitoralNeed, ejaculates, squirts, zoneSensitivity), orgasm/sensitivity state, clock.
- `tickBio(state, { toyId, zone, intensity, contact }, dt)` — one sim step (dt seconds). Returns events: `lubrication-onset`, `lubricated`, `deep-refused`, `too-sensitive`, `orgasm`, `fluid-ejaculate`, `fluid-squirt`. Deep zone refused below arousal 0.7 [PROPOSED threshold, MEASURED principle]. Sensitivity window blocks stimulation after orgasm.
- `startOrgasm(state, intensity)` — contraction series (count 3–15, 0.8 s intervals, pelvis-first groups, fading strength), fluid release (ejaculate if flagged; squirt if flagged + bladder ≥ 0.6), arousal drops to 0.3 (no male-style refractory), 60 s sensitivity window [PROPOSED].
- `fluidTick(state, dt, withStim)` — lubrication disperses (~15 min with orgasm, up to 3 h without) [MEASURED].
- `vitalsForArousal(arousal)` — HR/breathing from [MEASURED] endpoints, [PROPOSED] interpolation.
- `lustDeltaForEvent(event, lust)` — suggested gain, capped at HARD_CAP 6 and the stage cap. Orgasm → 6, fluid release → 2, first wetting → 1, refused → 0 (all [PROPOSED]). Never mutates lust state.
- `createBellyHook(opts)` / `handleBellyDisplacement(hook, event)` — mirrors `belly-bulge-hook.js`: threshold null (OWED) refuses to fire. Reference range [MEASURED]: Kiriko belly max 0.137 m, mean 0.0523 m.
- `TOY_PROFILES` — 14 entries (wand, wandAttachment, dildoStraight/Curved/Textured/Large, doubleEnder, floorDildo, plug, beads, suction, fingers, cucumber, lube) with `measured` (real numbers or null) + `arousalRate` [PROPOSED] + notes. GLB paths where the Toybox file exists.
- `MEASURED_RHYTHMS` / `rhythmForToy(toyId)` — measured hip-oscillation bands for the motion layer; null where nothing is measured (never invented).
- Constants: `LUBRICATION_ONSET_S`, `ORGASM_CONTRACTION_INTERVAL_S`, `ORGASM_CONTRACTIONS`, `TIME_TO_ORGASM_MIN`, `WAND_MEASURED`, `VITALS`, `FLUID_EJACULATE_ML`, `FLUID_SQUIRT_ML`, `CLITORAL_NEED`, `DEEP_ZONE_MIN_AROUSAL`, `STAGES`/`STAGE_THRESHOLDS`/`STAGE_CAPS`/`HARD_CAP` (mirror of the lust engine — that file is the authority).

Tests: `bio-response.test.mjs` — **19/19 pass** (`node --test bio-response.test.mjs` from `~/workspace/bio-response/`).

---

## 6. Wiring

- **Lust engine:** `lustDeltaForEvent` feeds suggested gains into the lust engine's existing cap system (stage caps 3/5/6/6/6, hard cap +6). Orgasm is a peak moment (suggested +6, still capped); a fluid release is memorable (+2, not a stage-jump by itself). Deep-refused costs nothing, per the design. The bio module never writes lust state.
- **Deformation pipeline:** `handleBellyDisplacement` accepts measured displacement events (metres) from the deformation system and fires only when a measured threshold is supplied. Kiriko belly v2 reference: max 0.137 m, mean 0.0523 m. The threshold itself is still OWED — same rule as `belly-bulge-hook.js`.
- **Motion layer:** `rhythmForToy` gives the motion layer measured hip-oscillation bands (oral 1.25–2.2 Hz, hold 2.6 Hz, toy-engaged 1.5–1.9 Hz, slow 0.59–0.62 Hz, impact ~1.0 Hz, cucumber bursts episodic). These are RHYTHM references, not orgasm tremor — the tremor itself is [PROPOSED] until a measurement exists.
- **Stages:** deep acts and fluid releases are stage-gated by the lust engine's existing rules (deep zone needs Frenzy+ context in the skyrocket design; the bio module enforces only the arousal gate, the lust engine enforces the stage gate).

---

## 7. Owed — clips Jay may need to send, and measurements still needed

**Clips (no tracked source exists — Jay may need to send):**
- Wand/vibrator in use (any) — the highest-value missing clip: the best-studied toy has ZERO tracked video.
- Dildo by shape class (straight, curved, textured, large/horse, double-ended, inflatable) — zero tracked clips for every class (Acts-25 lane A11).
- Fisting with the hand actually in frame (433's hand is out of frame the whole segment).
- A fluid-event window: squirting (408's act is after the tracked cut) or watersports (409's excerpt has no act at all).
- A gaping hold WITH a release on camera (429's hold has none).
- A clean build → peak → decay single take with face + hip together (none exists).
- Fingers/hands timing, sounding object timing, balloon/inflatable insertion, lemon/mouth-fill objects.

**Measurements (files exist, work owed):**
- Body-region backfill (batch 2) on 397/401/429/432 first — breast/mons channels for the stimulation videos.
- Track 429 source f0–10799 (dildo prep/insertion) and 408 source f185–625 / 409 act segment (only if Jay confirms the act is in those ranges — do not guess).
- Object track v2-style for the 432 plug and the 429 dildo.
- A per-frame hand-keyed fluid timing track (frame → event) for any future fluid video — labelled HAND-KEYED, never merged into a body CSV (fluid is a sim parameter, never a tracked channel).

**Design decisions still open (parent, not this module):**
- Per-character fluid flags (who ejaculates / squirts) — [PROPOSED] defaults are false; Jay's direction or measured clips decide.
- The belly-bulge displacement threshold — still OWED to the deformation system.
- Whether the sim's arousal time-scale compresses Rowland's 14/8-minute anchors (a design choice, not a research finding).
