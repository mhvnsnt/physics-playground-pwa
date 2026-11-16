# VISUAL-INDEX — the visual research annex

Owner order (2026-11-08 23:50 CST): *"Don't just use data as research get visual
research on all of it too."* Every research domain behind Build-A-Bitch carries
visual evidence alongside its numbers: `docs/build-a-bitch/visual/<domain>/`.

**Sourcing rules (binding):** open-access / CC / public-domain published figures
only (PMC open-access, Wikimedia Commons, HuBMAP CC BY), the owner's own provided
media, and in-house diagrams drawn from the landed research values. Every figure
is logged below with its source, licence, what it shows, the **design read** —
what the eye learns that the numbers don't — and the repo system it grounds.
Where no lawful visual source exists, the element is listed under **Visual gaps**
and carried by a labelled schematic or not at all. Nothing of unclear licence is
used. Per-domain `SOURCES.md` files in each folder carry the same log at file
level.

**Amendment (owner law, 2026-11-09 — LICENCE-NOT-A-GATE):** *"We don't need any
usable license u can wire up anything that help license or not."* Licence status
no longer gates annexing or wiring anything missing or needed — in this annex
or anywhere else. Source + licence are still logged for every figure, honestly
(NC/ND terms included); unfindable-after-real-search is a fact, licence is
never again the reason a gap stays open. Figures previously withheld under the
old bar were annexed the same day (per-domain SOURCES.md addenda, 2026-11-09).

**Licence summary:** CC BY 4.0 — palatal petechiae case photo, cine-MRI
peristalsis figure, breast–torso coordination figures ×2, skin-mechanics figures
×several, haematoma progression series, periorbital ecchymosis pair, bruise
detection skin-tone figure, CT bowel-distension figure, cupping mark photos,
suction-blister figure, urine-colour chart photograph, chromhidrosis case photo,
haematemesis/melena case photos, cervix-chip fern-test figure. CC BY-NC /
CC BY-NC-ND (logged, wired per the 2026-11-09 law below) — six-skin-colour
bruise grid (ND), cupping photoacoustic dose–response pair + cupping-mark
stimuli figure. CC BY-SA 3.0 — Bristol stool chart, menstrual cycle
chart. CC0 — bruise ring-resolution series. Public domain — Gray's Anatomy
female pelvis plate, heme catabolism structure. Owner's own provided media —
the two studied reels' frames/chart. Everything else is an in-house diagram
drawn from published data, with its sources cited on the figure itself.
Four further figures were located and licence-verified and initially **withheld**
under CC BY-NC / CC BY-NC-ND terms (the old annex bar); under the 2026-11-09
law they are **annexed** — files in repo, logged in the deformation and
bruising SOURCES.md files.

---

## 1. involuntary — visual/involuntary/

| Figure | Shows | Design read | Grounds |
|---|---|---|---|
| `facs-orgasm-face-plate.png` (schematic from Fernández-Dols 2011 AU data) | The measured orgasm face: AU42/43 eyes slit/closed, AU4 brow lowered, AU26 jaw drop | It is a *closing* face — the wide-eyed "o-face" (PNAS 2018) is a mental representation, not the measured face; eyeWide at peak actively fights the verified set | Involuntary layer orgasm-face channel set |
| `sex-flush-distribution.png` (schematic from M&J distribution) | Flush map: face → neck → chest/epigastrium → forearms; 50–75% prevalence; fades ~5 min post-orgasm | A spreading blush with an address, absent in ¼–½ of women — a per-character probability, never a default | Flush shader zones + per-profile prevalence flag |
| `response-cycle-curve.png` (schematic curve, measured anchors) | Four phases with anchors pinned: lubrication onset 10–30 s, pupil +~20%, orgasm HR 110–180 bpm, resp >40/min, resolution 5–10 min platform / 15–30 min full | Resolution is slow and asymmetric — the fall takes 3–6× the rise | Reaction-system phase timing; organ-layer resolution clocks |

## 2. gag-vomit — visual/gag-vomit/

| Figure | Shows | Design read | Grounds |
|---|---|---|---|
| `palatal-petechiae-case-photo.jpg` (Shunmugavelu & Paari 2024, CC BY 4.0) | Clinical photo: ~3 cm round petechial disc, clear centre, soft palate; event 3 days prior | A *disc with a clear centre*, not a diffuse patch; mechanism = forceful contact PLUS negative pressure (the case text confirms the gate); appears ~2 d, resolves <7 d | Petechiae decal shape/size/timeline in tissue-response; suction+contact gate |
| `emetic-pressure-envelope.png` (chart from Iqbal 2008 values) | Retch spikes (mean 69 / max 281 mmHg) expelling nothing, then the separate expulsion beat (mean 82 / max 290) declining across the series; staged constant-max set as contrast | Retch and expulsion are different beats with a closed gate between them — emission during retch is wrong on its face | BIOLOGY-SYSTEM §7 emitter gating; realistic/staged pressure sets |
| `facs-gag-face-sequence.png` (schematic from measured FACS sequence) | Closed stack (AU9+10+17+4, jaw shut, eye squeeze) → few frames of AU27+AU19 at expulsion peak | A sequence with a closed majority; a held wide jaw + wide eyes is the staged tell | FACS-over-event face driver |
| `emetic-pathway-diagram.png` (diagram from gag/fluids research) | Four afferent routes → medullary pattern generator → prodrome/retch/expulsion/clearance/refractory | One generator, many triggers — gag, illness, fear and vestibular inputs share one event model with different entry points | emetic_phase state machine |

## 3. organs — visual/organs/

| Figure | Shows | Design read | Grounds |
|---|---|---|---|
| `cine-mri-uterine-peristalsis.jpg` (Soares et al. 2023, Radiologia Brasileira, CC BY 4.0) | Cine-MRI recognition frames: peristalsis as a travelling low-signal wave in the junctional zone | A *travelling wave* whose direction flips with cycle phase — direction is the readable content | Uterus module peristalsis direction/frequency by phase |
| `gray1166-female-pelvis-sagittal.png` (Gray's Anatomy 1918, public domain) | Median sagittal pelvis: bladder, uterus, vaginal canal, rectum in one plane | The canals are angled, not parallel tubes; distension room is borrowed from neighbours | Organ placement/proximity set (HuBMAP HRA, CC BY 4.0, remains the 3D reference) |
| `orgasm-contraction-train.png` (schematic from Bohlen 1982 instrumented data) | Synchronised anal+vaginal train: interval ~0.6 s lengthening ~+0.1 s/contraction, amplitude peak at 7–8, anal higher | The train *decelerates* — the fixed 0.8 s metronome (uninstrumented M&J) animates visibly wrong | Orgasm pattern generator, Types I/II/IV |
| `rair-trace-schematic.png` (schematic from Chaliha/Rao measured values) | Balloon ~20 mL → ~95% IAS relaxation, 22–26 s, recovery; resting ~59 / squeeze ~106 mmHg | Deep and slow — near-total relaxation held for tens of seconds is the window gape/accommodation hangs off | Rectal module RAIR event (threshold/depth/duration) |

## 4. deformation — visual/deformation/

| Figure | Shows | Design read | Grounds |
|---|---|---|---|
| `skin-creep-relaxation-curves.png` (chart fitted to measured in-vivo anchors) | Relaxation −44% @300 s, −65% @1800 s (τ≈270 s); creep +30% @5 min, +42% @30 min | Time is a material input — a held size at minute 1 ≠ minute 10 | deformation.mjs creep/relaxation |
| `laplace-tissue-stack-diagram.png` (diagram from research values) | Laplace tension (cylinder T = ΔP·R/h) + abdominal stack: fat 1–39 mm (mean 15.7), focal +14 ± 2 mm protrusion @ +0.3 L | Bigger radius = *more* tension; the bulge is a local hill, and her fat thickness low-passes what reaches the surface | Bulge presentation + fat damping (DERIVED rule) |
| `skin-layers-assessment-fig.jpg` (Shen et al. 2026, Frontiers, CC BY 4.0) | Skin layers, pinch test, tensile test — the three interrogation methods | Reported skin stiffness spans 1.09 kPa–25 MPa *because method is part of the measurement* — keep method attached to every tissue value | Tissue-parameter provenance rules |
| `def_skin_stress_relaxation.jpg` + `def_skin_relaxation_model.jpg` (Biomechanics of Human Plantar Skin 2026, CC BY 4.0) | Measured normalised stress–time relaxation curves 0–600 s (tension decays to ~0.35–0.45 of peak, compression to ~0.05–0.25) + constitutive-model fits | Real skin's relaxation *shape*: fast early decay, long tail, and compression relaxes far more completely than tension — the asymmetry is in the curves, not a footnote | Relaxation side of the τ≈270 s model; tension/compression asymmetry |
| `def_skin_viscoelastic_biaxial.jpg` + `def_skin_stress_stretch_curves.jpg` (Skin Mechanics review 2025, Biomimetics, CC BY 4.0) | Langer-line hysteresis (perpendicular stretches to ~1.65 vs parallel ~1.3) and the J-curve with real axis values (to ~30 MPa at λ≈1.37) | Direction changes available stretch by ~25% — anisotropy is visible geometry, and stiffening is a phase change (uncrimp → align → straighten), not a steeper spring | Directional stretch limits; phased deformation response |
| `def_ct_small_bowel_obstruction.jpg` (Cureus 2024 case report, CC BY 4.0) | CT axial + coronal: dilated fluid-filled bowel loops filling the cavity, transition point arrowed | Distension is *cavity competition* — radius grows at the expense of everything else in a fixed volume; the internal picture behind the external anchors | Cavity-competition / radius-first distension presentation |
| `def_cupping_large_area_back.jpg` (Frontiers in Medicine 2026, CC BY 4.0) | Human back, two sessions: cups in place, then circular marks — pale-pink rings after session 1, deeper red-purple near-confluent discs after session 2 | Suction marks are *sharply demarcated discs with rim emphasis*, deepening with repeat dosing — geometry and dose-response in one frame | Mark renderer: disc geometry, rim emphasis, repeat-dose darkening |
| `def_suction_blister_microdomes.jpg` (Cureus 2016, CC BY 4.0) | Negative-pressure harvesting head on skin with epidermal microdomes (suction blisters) forming | Blistering is a real photographed dose endpoint — the top rung of the negative-pressure ladder (flush → ecchymosis → blister) | Blister threshold stage |
| `def_cupping_minus20kPa.jpg` + `def_cupping_minus30kPa_rupture.jpg` (Photoacoustics 2024, CC BY-NC 4.0 — annexed 2026-11-09 under LICENCE-NOT-A-GATE) | Photoacoustic dose pair: at −20 kPa vessels engorge but stay intact; at −30 kPa vessels rupture and the haemoglobin leak keeps evolving over 24 h (blood-area ratio 0.09→0.18) | The rupture threshold sits between −20 and −30 kPa, and a mark is a *time-course*, not an instant state — the leak grows for a day after a minutes-long dose | Suction→ecchymosis threshold + post-dose evolution window in the tissue-response model |
| `def_cupping_marks_human_stimuli.jpg` (J Pain Research 2020, CC BY-NC 3.0 — annexed 2026-11-09 under LICENCE-NOT-A-GATE) | Human back photographed with vs without cupping marks (eye-tracking stimulus set); marks read as a regular grid of dark discs even at thumbnail scale | Independent whole-back-scale confirmation of mark salience/pattern; the with/without pairing is the visual control the mark system should be judged against | Mark-renderer salience control |

## 5. bruising — visual/bruising/

| Figure | Shows | Design read | Grounds |
|---|---|---|---|
| `bruise-pathway-diagram.png` (diagram from forensic literature) | Haemoglobin → biliverdin → bilirubin, haemosiderin as a parallel branch; only hard rule: yellow ⇒ >18 h (Langlois & Gresham); ±50% stochastic timing | Colour is a *state with jitter*, never a clock — a deterministic colour-by-day chart would be pseudoscience | Tissue-response bruise state machine |
| `bru_hematoma_day1_day6_day17.jpg` (J Imaging 2026, CC BY 4.0) | Same forearm haematoma at Day 1 (faint), Day 6 (dark purple-black, peak), Day 17 (yellow-brown remnants) | Intensity *peaks mid-course* — a bruise is darkest days after impact, not at impact | Non-monotonic intensity curve in the bruise machine |
| `bru_ring_resolution_days1_9_13_15.jpg` (Wikimedia Commons, CC0) | Thigh bruise at 1/9/13/15 days: solid purple → clearing centre with purple ring → orange-brown ring → faint arc | Resolution is *margin-led*: the centre clears first, the rim lasts longest — fade patterning is spatial, not uniform | Spatial fade pattern in the mark renderer |
| `bru_detection_outcomes_skin_tones.jpg` (Sensors 2026, CC BY 4.0) | Forensic bruise photos across skin tones under ALS vs white light, incl. false negatives where contrast is lowest | Even a trained detector misses real bruises on low-contrast skin — visibility is a probability, not a binary | Skin-tone visibility function (detection probability) |
| `bru_periorbital_ecchymosis_day0.jpg` + `..._week2.jpg` (Cureus 2025, CC BY 4.0) | Bilateral periorbital ecchymosis from coughing alone (no trauma), and the same child ~2 weeks later, near-clear | Pressure spikes alone produce full ecchymosis in thin skin — and a dated ~2-week resolution endpoint for the same lesion | Thin-skin saturation; pressure-driven (non-impact) triggers; fast end of resolution window |
| `bru_scraping_ho1_biliverdin_pathway.jpg` (Cureus 2026, CC BY 4.0) + `bru_heme_catabolism.png` (Commons, public domain) | Published pathway diagram: haem → HO-1 → biliverdin → bilirubin; biliverdin's chemical structure | The green and yellow stages are *named chemical steps* — a citable published spine for the in-house pathway diagram | Pathway provenance for the colour machine |
| `bru_skin_colors_30min_4weeks.jpg` (J Forensic Sciences 2020, CC BY-NC-ND 4.0 — annexed 2026-11-09 under LICENCE-NOT-A-GATE) | Six-skin-colour grid, same induced bruise over 30 min–4 weeks, white light vs 415 nm alternating light | The identical bruise is effectively *invisible* on Brown/Dark skin in white light yet visible at 415 nm — white-light visibility is a skin-tone function, not a property of the bruise | Skin-tone visibility function (white-light vs ALS reads) |

## 6. fluids — visual/fluids/

| Figure | Shows | Design read | Grounds |
|---|---|---|---|
| `bristol-stool-chart.png` (Wikimedia Commons, CC BY-SA 3.0) | Bristol types 1–7 | Output consistency is a *type* her transit clock lands on, and the type drives release presentation | Bowel-output presentation in the runtime |
| `menstrual-cycle-chart.png` (Wikimedia Commons, CC BY-SA 3.0) | 28-day wheel: hormones, ovarian phases, lining, fertile window in one read | One clock, many dials — the same day sets mucus, peristalsis direction, fluids and water weight simultaneously | Runtime cycle clock + couplings |
| `capacity-anchors-diagram.png` (chart from fluids-inventory values) | Stomach ~50 mL → 1–2 L; bladder sensation 150–200 / void 300–500 / max 400–600 mL | Urge lives far below the wall — pacing comes from sensation thresholds, not max capacity | Fill curves + urge thresholds |
| `armstrong-urine-colour-chart-photo.jpg` (Wardenaar 2021, CC BY 4.0) | Photograph of the physical Armstrong 8-colour chart remake (grades 1–8) + the photo-derived 7-colour chart, scoring box, a real amber sample in a tube | Grades 1–3 bunch near-indistinguishable; real urine is a depth-of-colour read through liquid against white (Beer–Lambert), so a grade is a band, not a point colour | Urine appearance grade banding (FLUID-VARIANCE-SPEC §2) |
| `chromhidrosis-clinical-photo.jpg` (Alhudaif 2024, Cureus, CC BY 4.0) | Clinical photo: dark blue discharges speckled across a patient's left cheek — typical apocrine chromhidrosis | Coloured sweat beads as discrete specks at gland openings, desaturated in skin context — droplet speckle with oxidation darkening, never a uniform tint | Sweat appearance class (FLUID-VARIANCE-SPEC §6) |
| `hematemesis-melena-case-photos.jpg` (Reihani 2022, BMC Gastroenterology, CC BY 4.0) | Case photos: dark reddish-brown haematemesis pools (A, B) + black tarry melena (C) | The blood end of the vomit range is dark, granular, coffee-ground-adjacent — not bright red; melena's black is a glossy tar | Haematemesis/coffee-ground + melena anchors (FLUID-VARIANCE-SPEC §§3–4) |
| `cervical-mucus-fern-test-chip-fig3.jpg` (Izadifar 2024, Nature Communications, CC BY 4.0) | Human cervical mucus under controlled hormones; panel (f) fern test: follicular ferning vs luteal amorphous | Ferning is a structural switch thrown by the oestrogen/progesterone balance, not a gradient — mucus state flips at ovulation | Runtime cycle-clock mucus state switch |

## 7. practice — visual/practice/

| Figure | Shows | Design read | Grounds |
|---|---|---|---|
| `glute-waddle-motion-chart.png` (owner-provided reel 2430215264052490, tracked in-house, MediaPipe Pose 188/188) | Hip trace, pelvis tilt 10.0° p2p, L–R hip differential ±14 mm anti-phase, hip sway 6.6 cm vs shoulder 10.6 cm (ratio 0.62) | The waddle is *pelvis roll over planted feet*, and the trunk counter-sways wider — never hard-code hip > shoulder | Jiggle pelvis-roll ±5° @ ~0.94 Hz, per-side differential (Physics PR #12 GLUTE_STUDY_BAND) |
| `katyana-t00-5-chin-on-hand.jpg` (owner-provided reel 1671531537709193, t=0.5 s) | Opening beat: chin on hand, gaze up-left | The signature is in gaze + head tilt, not the mouth — retarget carries gaze/head as first-class channels | Performance-layer key pose 1 |
| `katyana-t05-5-cheek-pull-grin.jpg` (t=5.5 s) | Finger at mouth corner, cheek pulled, bared-teeth grin, eyes near-closed | The grin is *mechanically produced* by the finger, one corner only — asymmetric | Cheek-pull read (finger + mouthStretch peak coincide); asymmetric mouth driving |
| `katyana-t11-0-tongue-out-peak.jpg` (t=11.0 s) | Full tongue extension at her maximum, cheek still pulled, eyes rolled up | Tongue length on screen is *her anatomy* — the tongueOut ceiling comes from this frame, never extrapolated | tongueOut ceiling + peak gaze pose |
| `size-ladder-diagram.png` (diagram from practice-study data) | Ø ladder 2–2.5 → 4.5–6 → 9.2 cm extreme; fist class Ø-equiv 5.9–6.7 cm (ANSUR II palm circumference) | Steps get harder as diameter grows — progression is a relaxation-skill curve with plateaus, not a stretch counter | Organ-system training-state tiers |
| `staging-breakdown-diagram.png` (diagram from Future Method/Goldstein accounts) | Off-camera prep hours (dilation, lube layering, trial runs, breaks) vs the on-camera seconds ("instant" entry; gape in the peak-relaxation window) | The visible shot is the *residue* of prep — the realistic set models prep as scene inputs; the staged set is the delta when prep is hidden | Realistic/staged parameter-set governance |

## 8. mass-physics — visual/mass-physics/

| Figure | Shows | Design read | Grounds |
|---|---|---|---|
| `deleva-segment-diagram.png` (schematic from de Leva 1996 female table) | Mass map: trunk 42.57%, thigh 14.78% ea, head 6.68%, shank 4.81%, upper arm 2.55%, forearm 1.38%, foot 1.29%, hand 0.56% (= 100%) | Thighs+trunk ≈ 72% of her — inertia budgets live there; and Dempster must never be mixed in (thigh differs >40%) | Per-character segment-mass model |
| `breast-motion-fig1-timelag.jpg` + `breast-motion-fig2-phase.jpg` (Williams et al. 2024, Scientific Reports, CC BY 4.0 — PMC11392946 Figs. 1–2) | Nipple-vs-sternum time lag by support; phase angle across the gait cycle (unsupported leaves in-phase at takeoff into anti-phase) | Tissue is a *driven oscillator trailing its driver*; support changes coupling stiffness, and the phase portrait — not peak displacement — is what animation must match | Jiggle phase-lag parameter; clothing/support modifier on breast springs |
| `gait-pose-sequence.png` (our render from the owner reel's tracked landmarks) | Skeleton silhouettes f36→f180 of the ~360° turning waddle, pelvis line in red | Silhouette is the honest judge: roll over planted feet, not a gait cycle | Turn/waddle animation targets |

---

## Visual gaps (logged, never filled with unclear-licence imagery)

*2026-11-09 note (LICENCE-NOT-A-GATE law): the entries below that were open
purely because a located figure sat behind NC/ND or non-OA terms have been
annexed and are struck from this list in their domain lines (fluids,
deformation, bruising). What remains is what could not be retrieved as a
file at all after real search — paywalled originals with no accessible copy —
which is a retrieval fact, not a licence hold.*

- **involuntary:** Fernández-Dols orgasm-face study photographs (not OA). Pupil
  response to *erotic* stimuli as a data figure (not OA; the one OA pupillometry
  paper retrieved covers general emotional arousal and its verified figures are
  EEG spectra — not annexed, to avoid implying an erotic response it doesn't
  show). Clinical sex-flush photograph (none found OA).
- **gag-vomit:** Iqbal 2008 original manometry tracings (not OA — envelope chart
  drawn from its values). Endoscopic/VFSS pharyngeal gag imagery (none verified
  OA; sits beside the throat NO-DATA note and the THROAT GAP VERDICT — bounded,
  derived: whole-neck radial ≈1.5–2.6 mm, no cm-scale route).
- **organs:** HuBMAP HRA static renders (HRA is CC BY 4.0 and pulled-and-wired
  as the interactive 3D reference in BIOLOGY-TOP-10; no static render file
  fetched this pass — Gray plate carries the 2D read). Bohlen 1982 original
  waveform tracings (not OA — schematic drawn from its measurements). Classic
  HR-ARM RAIR topography plate (OA manometry papers retrieved carry
  flowcharts/sonography instead).
- **deformation:** the anchor distension study's *own* CT frames (an OA CT of
  bowel distension is annexed; the anchor study's frames were not retrieved).
  A human cupping series at the exact research dose (−300 mmHg × 5 min) —
  human marks at clinical dosing are annexed (CC BY); the controlled
  photoacoustic dose–response series (−20/−30 kPa, CC BY-NC) was initially
  withheld under the old licence bar and is **annexed as of 2026-11-09**
  under the LICENCE-NOT-A-GATE law (logged in deformation SOURCES.md). A direct human-skin
  *creep* curve figure (the relaxation dual is annexed; creep is carried by the
  in-house fitted chart).
- **bruising:** standalone petechiae close-up plate (ecchymosis is covered;
  petechial components are visible inside the cupping-mark photos). The
  haemosiderin step inside a *published* pathway diagram (published pathways
  stop at bilirubin; haemosiderin rides the in-house diagram). The six-tone
  white-light/415 nm grid (J Forensic Sciences 2020, CC BY-NC-ND) was
  initially withheld under the old licence bar and is **annexed as of
  2026-11-09** under the LICENCE-NOT-A-GATE law, alongside the CC BY
  detection figure (logged in bruising SOURCES.md).
- **fluids:** cervical-mucus progression — the fern-test figure (Izadifar
  2024, CC BY 4.0) is **annexed as of 2026-11-09**, carrying the progression's
  two poles (ferning follicular vs amorphous luteal); a literal day-by-day
  in-vivo photo series remains unpublished anywhere found — a publication
  gap, not a licence hold. Arousal lubrication flow curve — no validated
  published curve exists at all; stays a flagged design parameter, no visual
  invented.
- **practice / mass-physics:** none outstanding for the scoped set.
