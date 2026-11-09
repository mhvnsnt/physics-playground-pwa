> **Source research for the wired organ modules.** The implementation
> built from these values is documented in
> [`LIVING-ORGANS.md`](LIVING-ORGANS.md) (organ-reactivity /
> tissue-response / deformation modules, landed PR #84). This file is
> the underlying research report, landed 2026-11-09 with every value,
> citation and confidence label preserved as researched.

# Living Female Pelvic Organs — Reactivity to Stimuli
## Clinical / experimental parameters for a scientific body-simulation system

Date of research: 2026-11-09 (Asia/Shanghai 2026-11-08 night). 
Flag key — read this first:
- **VERIFIED** = primary abstract / full text retrieved, or ≥2 independent concordant sources in the index. Still small-n, old, device-dependent in most of sex physiology.
- **PARTIAL** = single source, secondary review, textbook timetable, or method-dependent range. Use as a prior, not a constant.
- **UNMEASURED** = no usable human in-vivo measurement found. Simulation must expose this as an assumption, not hide it as a number.
- No value below was verified live in a clinic. `VERIFIED LIVE` in the tool sense applies only to the Bohlen 1982 PubMed abstract, opened directly. Everything else is `index` — search-index retrieval of abstracts/reviews — flagged per item.

**Headline corrections to folk numbers:**
1. The famous **0.8 s orgasm interval is Masters & Johnson (1966) direct observation, without instrumentation**. Instrumented Bohlen data show a *decelerating* oscillator: starts ~0.6 s in men, mean interval increases ~0.1 s per contraction in women and men. Do not simulate a fixed 0.8 s metronome.
2. **Uterine “insuck” / suction sperm transport is not established.** It rests essentially on Fox et al. 1970, *n = 1 couple*, radiotelemetry. Levin’s review conclusion: bulk of evidence favours little/no effective role for orgasm/oxytocin in sperm transport in natural coitus.
3. **Bruise colour cannot be used as a clock.** Only defensible forensic statement from Langlois & Gresham: a bruise with definite yellow is >18 h old. Absence of yellow proves nothing.

---

## Summary for simulation

- **Fast systems (ms–s):** bulbocavernosus reflex ~33–44 ms; orgasmic pelvic contractions ~0.6 s → lengthening by ~0.1 s/contraction, 13–51 s total depending on type; RAIR relaxation ~6–7 s, total reflex ~22–26 s.
- **Medium systems (s–min):** lubrication onset 10–30 s; tenting over excitement/plateau (minutes); oxytocin peak at orgasm, still elevated at 5 min; uterus returns to resting position 3–4 min post-orgasm; vaginal colour/platform resolution 5–15 min; full resolution 15–30 min with orgasm, hours without.
- **Slow systems (h–days–weeks):** contusion evolution — inflammation minutes–hours, pigment chemistry days, resolution typically ~14 days, deep bruises surfacing 1–2 days late or never.
- **Largest honest gaps:** vaginal accommodation/compliance time-course in humans, orgasmic uterine pressure in any sample >1, anal/vaginal orgasm amplitudes in absolute pressure units from accessible abstracts, pelvic-floor fatigue curves during arousal (as opposed to continence testing), and any dose–response for repeated-impact cumulative bruising.

---

## Findings

### 1. Vaginal canal dynamics

#### Resting tone and pressure profile along the canal
- **VERIFIED (index, concordant manometry literature) — profile is zonal, not uniform.** Guaderrama et al., *Neurourol Urodyn* 2005, 14 asymptomatic nulliparous women, pull-through vaginal manometry: three zones — proximal, mid, distal. Mid zone is the **vaginal high-pressure zone (HPZ)**, bell-shaped, peak ~2 cm-scale from reference, pressures anterior/posterior > lateral. Proximal (upper) vagina ~**7 mmHg at rest, 12 mmHg on squeeze**. Mid-zone peak reported in the indexed full text as ~**31 mmHg at rest, 50 mmHg on squeeze** — treat exact digits as PARTIAL because OCR of that paper is garbled.
  Source: https://www.academia.edu/14339495/The_vaginal_pressure_profile
- **VERIFIED (index) — HPZ is pelvic-floor generated.** High-definition manometry + ultrasound/MRI, 16 nulliparae: HPZ in distal vagina, just above hymen; anterior cluster ~10 mm cephalad to posterior cluster at rest; on squeeze posterior cluster moves cranially ~7 mm, matching anorectal-angle elevation. Proposed: HPZ = constrictor function, cranial movement = elevator function of pelvic floor.
  Source: https://pmc.ncbi.nlm.nih.gov/articles/PMC2910785/
- **PARTIAL — balloon “vaginal resting pressure” is a different number from point pressure, do not mix.** Camtech vaginal balloon (67×17 mm, 3.5 cm proximal to introitus): resting pressure typically **~27–33 cmH₂O** (≈20–24 mmHg) in trial cohorts; e.g. 27.1±6.7 / 32.9±18.4 cmH₂O in a weak-PFM pilot, 33.12±9.03 cmH₂O pre-surgery SUI cohort, 30.59±6.26 cmH₂O at 38 weeks’ gestation. Peritron perineometer in another SUI cohort gives resting tone **10.45±7.49 cmH₂O** — different device, different zero, different population. **Simulation rule: pick one instrument frame and stick to it.**
  Sources: https://www.springermedizin.de/randomised-controlled-pilot-trial-to-assess-effect-of-electrical/26920472 ; https://ppmtest.wum.edu.pl/docstore/download/WUM46fa70cb52f74b46b2e05c408eff06de/B4F82685-1D5E-4173-BB7D-CF8BCF7FC98B.pdf?entityType=article&entityId=WUM111d1d2ca005499cadc6477cbe341291
- **PARTIAL — squeeze increment.** Vaginal squeeze pressure (MVC increment) commonly **~6–33 cmH₂O** depending on strength/population: weak-PFM inclusion was MVC <10 cmH₂O; SUI cohort mean squeeze ~17.26±10.78 cmH₂O; pregnant cohort VSP 33.82±11.66 cmH₂O. Pudendal block experiment (index): mean vaginal resting 19±10 → 15±10 mmHg, squeeze 61±29 → 37±24 mmHg, showing a large pudendal/levator contribution.
  Source (block, via ResearchGate index): https://www.researchgate.net/scientific-contributions/Jianmin-Liu-38774839

#### Peristaltic / contraction activity and orgasm
- Spontaneous vaginal smooth-muscle contractions occur even unaroused and are not perceived — **PARTIAL**, Levin 1981 appraisal, old secondary citation, no frequency/amplitude in accessible text.
  Source: https://www.academia.edu/25906956/The_female_orgasm_A_current_appraisal
- **VERIFIED LIVE — Bohlen et al. 1982, the core dataset.** 11 nulliparous women, 24–33 y in reviews, self-stimulation ×3 sessions, **simultaneous anal + vaginal pressure probes**:
  - Regular contractions began near perceived orgasm start in **9/11**; **2/11 had no regular contractions despite reported orgasm (Type IV)**.
  - Anal and vaginal waveforms **synchronised, same contraction count** in each lumen.
  - **Anal resting baseline and contraction amplitude > vaginal** (no absolute mmHg in abstract — absolute amplitude = UNMEASURED from accessible sources).
  - **Mean inter-contraction interval increased linearly, increment ~0.1 s per contraction.**
  - Amplitude initially low, **rose through first half of regular series, then fell**; waveform area (force×time) increased during regular series.
  - Perceived orgasm start did **not** correspond precisely to onset of regular contractions.
  Source: https://pubmed.ncbi.nlm.nih.gov/7181645/
- **PARTIAL (review of Bohlen) — typology and durations:** Type I regular only, mean orgasm duration **13 s** (n=3 women); Type II regular + later irregular, **50.6 s** (n=6); Type IV no regular contractions, **24.4 s** (n=2). Overall Bohlen mean in Meston review: 35.6 s (SD 24.5, n=11); other lab series 19.9 s (SD 12, n=26) and 21.9 s (SE 6.4, n=9). Meston et al. explicitly: typology from n=11 is premature, no large replication, no simultaneous uterus+vagina recordings in a large sample.
  Source: https://www.researchgate.net/publication/6874940_Women's_orgasm
- **VERIFIED (index) — male comparator clarifies the generator.** Bohlen 1980, 11 men, anal probe: series starts abruptly at **~0.6 s interval, 10–15 contractions, +~0.1 s each**, complete relaxation between contractions, amplitude maximum at **7th–8th contraction**.
  Source: https://pubmed.ncbi.nlm.nih.gov/7458658/
- Masters & Johnson claim as usually quoted: contractions every 0.8 s, **8–15 contractions**, first 5–6 strongest, onset 2–4 s after woman senses orgasm. **PARTIAL / observational** — use only as historical prior, superseded in shape by Bohlen.
  Source: https://obgynkey.com/female-sexual-function-and-dysfunction/

#### Arousal-state changes
- **VERIFIED (index, concordant) — lubrication:** vaginal wall has no glands; transudate from circumvaginal venous plexus vasocongestion, **onset 10–30 s** after effective stimulation. Longer if recumbent in some textbook summaries.
  Sources: https://obgynkey.com/female-sexual-function-and-dysfunction/ ; https://english.arabpsychology.com/theories/four-stage-model-sexual-response-cycle-masters-johnson/
- **PARTIAL — tenting / elongation:** Masters & Johnson resting length **7–8 cm → 11–12 cm aroused**. Modern MRI resting anatomy (Luo et al. 2016, 80 women, cited in review): anterior wall mean **63 mm (44–84)**, posterior wall **98 mm (51–144)**, width 17 mm at hymen → 45 mm at vault, surface area ~72 cm². Aroused MRI quantification is sparse; “upper two-thirds expands, uterus rises” is qualitative in most sources. Anterior wall lengthening ~1 cm at peak arousal is quoted in a secondary explainer — low confidence. **Do not simulate “200–300% capacity” claims — they come from lay/health-guide sites, not primary imaging.**
  Sources: https://factually.co/fact-checks/health/average-adult-vaginal-depth-arousal-changes-b6abc9 ; https://easyanatomylab.com/human-anatomy/vagina
- **Orgasmic platform:** vasocongestion of outer/lower third narrows transverse diameter in plateau, then contracts rhythmically at orgasm. Rugae: prominent at rest / low oestrogen, effaced by vasocongestion and distension in arousal, reappear **10–15 min** into resolution (Masters & Johnson timing, secondary source — PARTIAL).
  Source: https://www.scribd.com/doc/236574319/Female-Sexual-Anatomy-and-Physiology

#### Sphincter-like function at introitus, reflexes
- Introitus closure is **not a true anatomical sphincter**; it is bulbospongiosus + transverse perineii + levator (puborectalis/pubococcygeus) HPZ above. That distinction matters for simulation: closure force is striated, fatigable, voluntary+reflex, not smooth-muscle tonic like IAS.
- **VERIFIED (index, concordant labs, wide lab-to-lab range) — bulbocavernosus reflex (BCR):** clitoral dorsal-nerve stimulation → bulbospongiosus/perianal recording, sacral arc S2–S4. Normal latency quoted as **~33 ms** in one protocol, **30–45 ms** generic range, and **44.34±5.21 ms** in a healthy female control group in another lab (pathological cut-off there 57.78 ms = mean+2.58 SD). Example normal trace 28.8 ms. **Use 30–45 ms as simulation band, flag lab variance.**
  Sources: https://pmc.ncbi.nlm.nih.gov/articles/PMC11352200/ ; https://www.aginganddisease.org/EN/10.14336/AD.2016.0309
- **VERIFIED (index) — pudendal nerve terminal motor latency (PNTML):** transvaginal St Mark’s, normal women **right 1.99±0.41 ms, left 1.92±0.48 ms** (n=23); >2.0–2.4 ms considered prolonged in different units. Note: PNTML ≠ BCR latency — an order of magnitude apart, do not confl
ate.
  Source: https://new.scielo.br/j/ibju/a/XR4jLKVJs4RKXVDYfcpyWCB/?lang=en&format=pdf&ilang=pt_BR

#### Response to distension over time (accommodation / compliance)
- **UNMEASURED (human in-vivo time-course).** No barostat-equivalent vaginal accommodation curve (pressure decay at fixed volume, or volume creep at fixed pressure, over minutes) was found for healthy humans. Vaginal biomechanics review stresses data are mostly ex-vivo tensile/inflation tests, incomplete in-vivo data.
  Source: https://www.nature.com/articles/s44294-024-00047-7
- **PARTIAL (single old balloon study, index summary only):** 18 healthy volunteers, rectal + vaginal balloon MTV follicular vs luteal: **vaginal compliance unchanged across phases, vaginal maximum tolerated volume lower in luteal phase** (interpreted as sensation, not mechanics), and lowest MTV in women with only occasional sexual activity — authors suggested adaptation of vaginal wall to repeated distension. No absolute compliance values in accessible summary. Treat as hypothesis, not parameter.
  Source: https://www.researchgate.net/publication/12103534_How_prevalent_are_alterations_in_bowel_habits_during_menses

### 2. Rectal / anal canal dynamics

#### High-pressure zone, resting and squeeze
- **VERIFIED (index, concordant) — anatomy of tone:** Internal anal sphincter (IAS, smooth muscle) provides **~85% of resting pressure** (some texts 50–85%; use 85% as textbook point, range in simulation); external anal sphincter (EAS, striated, pudendal S2–S4) ~15–20% of resting, 100% of voluntary squeeze. IAS length ~2.5–3 cm, thickness 2–5 mm.
  Sources: https://obgynkey.com/anal-incontinence-2/ ; https://cdn.intechopen.com/pdfs/67111.pdf
- **Pressures (women) — PARTIAL because system-dependent, ranges are the honest answer:**
  - Conventional units: resting **50–60 mmHg women, 60–70 mmHg men** (one unit’s normals); another unit: female resting **58.5±8.3 mmHg**, sustained squeeze 102.8±10.3, maximal squeeze 169.1±19.1 mmHg.
  - HR-ARM normals (London-era tables): female resting **44–110 mmHg**, squeeze **51–194 mmHg**, total squeeze 95–304 mmHg; functional anal canal length **2.3–4.5 cm**.
  - Healthy-volunteer HRAM: female median resting **70 mmHg (32–124)**, canal length median **3.5 cm (1.7–4.7)**; Bharucha cohort women <50 y: resting **88±3 mmHg**, HPZ **3.6±0.1 cm**; ≥50 y: resting 63±5 mmHg, HPZ 3.5±0.2 cm — **age lowers resting pressure (~−0.47 correlation), HPZ length stable**.
  - HPZ length sex difference: women **2.0–3.0 cm** vs men 2.5–3.5 cm in surgical text; maximal resting pressure ~1.5 cm from anal verge.
  - Squeeze raises canal pressure **150–250% of resting** in normal subjects (textbook).
  Sources: https://plasticsurgerykey.com/manometry-rectoanal-inhibition-and-compliance-assessment-in-proctologic-practice-approaches-in-the-reoperative-case/ ; https://journals.plos.org/plosone/article/file?id=10.1371/journal.pone.0333188&type=printable ; https://pmc.ncbi.nlm.nih.gov/articles/PMC3968922/table/T1/
- Resting rectal pressure itself: **~5–20 mmHg, ~6 mmHg typical** in reviews. PARTIAL.
  Source: https://www.sciencedirect.com/topics/medicine-and-dentistry/colon-motility

#### Peristalsis and rectal contractions
- **VERIFIED (index) — rectal motor complexes (RMC / periodic rectal motor activity):** Orkin et al., *Gut* 1989, 12 volunteers, 240 h ambulatory recording:
  - Powerful phasic runs **2–3/min, lasting 3–10 min, recurring every 92±1.9 min (day) and 56±1.7 min (night)**.
  - Isolated prolonged contractions **10–20 s**, mainly waking.
  - Clusters **5–6/min for 1–2 min**, mainly postprandial.
  - Short recordings also show 5–10 cycles/min and slow 3 cycles/min activity — method/definition dependent.
  Source: https://pmc.ncbi.nlm.nih.gov/articles/PMC1434290/
- Postprandial: rectal tone rises, sampling reflex frequency falls in FI study (planimetry, 12+12 women): sampling reflexes median ~1/h fasting in controls in that protocol — **do not generalise; see sampling discrepancy below.**
  Source: https://www.academia.edu/87310034/Rectal_Motility_in_Patients_With_Idiopathic_Fecal_Incontinence_A_Study_With_Impedance_Planimetry

#### Sampling reflex
- **VERIFIED (index, concordant definition):** Rectal distension → **RAIR (IAS transient relaxation) + RAER (EAS reflex contraction)** = sampling reflex. Upper anal canal opens, contents descend to sensitive anoderm (Krause, Golgi-Mazzoni, Pacinian/Meissner corpuscles), gas vs liquid vs solid discriminated, then EAS/puborectalis push contents back up if defecation deferred. Mediated by myenteric plexus, independent of central control, modulated by autonomics.
  Sources: https://www.thieme-connect.com/products/ejournals/html/10.1055/s-0043-1773800 ; https://obgynkey.com/anal-incontinence-2/
- **Frequency — CONFLICTING, flag in simulation:** textbooks quote **every 8–10 min** and also **up to ~7 times/day during distension**. These cannot both be basal rates; likely 8–10 min refers to periods of rectal filling in specific studies, 7/day to spontaneous episodes in another text. **UNMEASURED as a universal basal rate.** Use event-triggered (on distension), not a free-running clock.
- Relaxation depth scales with distension volume: small volume → short IAS relaxation; large volume → prolonged relaxation, eventually continuous IAS inhibition + EAS relaxation = urge.

#### RAIR parameters
- **PARTIAL (concordant small studies):**
  - Definition thresholds vary: ≥25% fall in resting pressure, or ≥5 mmHg fall, in different labs.
  - Threshold volume: adults controls **20±5 mL** (fissure-study controls, 40 mL for complete relaxation in that protocol); children 25.0±11.6 mL, infants 14 mL, neonates 9.67 mL — age scaling is VERIFIED in that paediatric series, adult value is PARTIAL.
  - Maximal amplitude of relaxation **~88–95%** (controls 95±5%).
  - Relaxation time **~6–7 s** (controls 7±3 s); contraction/recovery time **~16–19 s** (controls 19±7 s); **total duration ~22–26 s** (controls 26±8 s).
  - Recovery to resting: diabetic study controls **3.6 s** vs diabetic FI **8.7 s** — different endpoint definition (return to ⅔ resting etc.), so do not merge with total-duration numbers above.
  Sources: https://www.academia.edu/44450055/Different_anal_pressure_profiles_in_patients_with_anal_fissure ; https://d.docksci.com/gut-symptoms-in-diabetics-correlate-with-components-of-the-rectoanal-inhibitory-_5a5dd614d64ab2f4c73dc17a.html ; https://www.naspghan.org/files/documents/pdfs/training/curriculum-resources/motility/Kumar_Manometric-Tests-of-Anorectal-Function.pdf

#### Rectal accommodation to sustained distension (compliance time-course)
- **VERIFIED (index, concordant method papers) — shape:** balloon inflation → initial pressure rise → **slow decline to steady state** as rectum accommodates (receptive relaxation). Compliance = ΔV/ΔP at steady state, curve is **non-linear** (compliance rises with volume).
- **Numbers — PARTIAL, lab-dependent:** normal compliance quoted **6–20 mL/mmHg** (some labs), Rao data **11.5±4.6 mL/mmHg** overall, rising by volume: ~3.3 at 10 mL, 3.9 at 20 mL, 6.8 at 30 mL, 7.9 at 50 mL, 8.3 at 75 mL, 10.4 at 100 mL. Barostat capacity at 40 mmHg: **200–500 mL in health**; compliance at max slope 12–24 mL/mmHg in example traces. Isobaric barostat holds are typically **10–30 min** — that is protocol duration, not a measured accommodation τ. **Accommodation τ (time constant of pressure decay) = UNMEASURED as a standard reported parameter.**
- **Sensory thresholds (balloon, 1 mL/s or 10 mL/s protocols):** first constant sensation **20–110 mL**, defecatory urge **60–170 mL**, maximum tolerated **110–320 mL**. Wide normals — simulation should sample, not fix.
  Sources: https://www.medscape.com/viewarticle/528665 ; https://medspira.com/uploads/general/AnolrectalManometryMinimumStandards.pdf

#### Sphincter fatigue under sustained load, recovery
- **VERIFIED (index) — protocol, not a curve:** London / IAPWG protocol: 3× short squeeze **5 s, 30 s recovery between**; 1× long (endurance) squeeze **30 s, then 60 s recovery**. Endurance metric = time pressure stays **>50% of maximum incremental squeeze** during the 30 s; HR-ARM normal long squeeze **≥50% of initial squeeze**.
  Sources: https://pmc.ncbi.nlm.nih.gov/articles/PMC6923590/ ; https://journals.plos.org/plosone/article/file?id=10.1371/journal.pone.0333188&type=printable
- **PARTIAL:** squeeze increment falls progressively when averaged over 5 s → 10 s → 15 s → 20 s (healthy + DD women, *P*<.001) — i.e. fatigue is measurable within 20 s. Upper 95th percentile squeeze duration ~**19.5 s controls**. Squeeze duration <10 s (non-HR) suggests reduced endurance. Older textbook: voluntary EAS contraction **cannot be sustained >~3 min** at all — compatible as an absolute ceiling, not a fatigue curve.
  Sources: https://pmc.ncbi.nlm.nih.gov/articles/PMC9529769/ ; http://www.health.am/ab/more/normal-function-of-the-anorectum/
- **Counter-intuitive PARTIAL finding:** EAS is predominantly type I slow-twitch, fatigue-resistant; women with FI had *lower* squeeze pressure but *less* fatigability than asymptomatic women in one study. Do not assume fatigue ∝ weakness.
  Source: https://pmc.ncbi.nlm.nih.gov/articles/PMC9418387/
- **Recovery time-course beyond the protocol’s 30–60 s rests: UNMEASURED.** No standard “squeeze → % recovery at 1/5/10 min” curve found.

### 3. Uterus

#### Orgasmic contractions, oxytocin, suction claims
- **PARTIAL — Fox et al. 1970 is the only direct coital intrauterine dataset found:** *n=1 couple*, radiopill in vagina/cervix/uterus. Vaginal pressure negative during intromission and male orgasm, positive during female orgasm. Uterine pressure minimal at male orgasm, **rose to +40 cmH₂O (≈29 mmHg) at female orgasm, then fell sharply to −26 cmH₂O (≈−19 mmHg) after orgasm**. Post-orgasm uterine contractions ~4/min in a blog description of the traces — low confidence. Authors proposed “insuck” of cervical mucus/sperm.
  Sources (abstract quoted in secondary): https://www.researchgate.net/publication/261765816_Peri-implantation_Intercourse_Lowers_Fecundability ; blog trace description: https://bethanybrookshire.com/friday-weird-science-feeling-the-vaginal-pressure-the-idea-of-insuck/
- **Evidence status — VERIFIED as a review conclusion:** Levin, *J Sex Med* review of sperm-transport controversy: all sperm/model transport experiments were in **unaroused** women (invalid for coitus because tenting lifts cervico-uterine complex away from semen pool), oxytocin injection studies used **supraphysiological doses in unaroused women**, Masters & Johnson and Grafenberg **failed to find** movement of semen-like substances through cervix after orgasm (cervical-cap caveats noted by critics). Conclusion quoted: *“The bulk of the reported evidence favors the conclusion that the female orgasm, with its concomitant central release of oxytocin, has little or no effective role in the transport of spermatozoa in natural human coitus.”* **Simulation: model insuck as a contested hypothesis, amplitude unknown, not as a mechanism.**
  Source: https://www.sciencedirect.com/science/article/abs/pii/S1743609515335384
- **VERIFIED (index) — oxytocin time-course:** Carmichael et al. 1987, plasma RIA, self-stimulation: women baseline **~2.5 pg/mL → 4.4 pg/mL at orgasm → 3.8 pg/mL post-orgasm sample**; still elevated **≥5 min post-orgasm**. Multiorgasmic women rose further at 2nd orgasm (2.0 → 2.7 → 3.4 pg/mL in review table, different scaling/sample — flag assay variance). Oxytocin correlated with orgasmic contraction intensity in Carmichael 1994. Men (Murphy): return to baseline **within 30 min**, still elevated at 10 min. Plasma oxytocin half-life is minutes — sustained elevation implies continued release, not slow clearance.
  Sources: https://pmc.ncbi.nlm.nih.gov:443/articles/PMC8360917/ ; https://en.wikipedia.org/wiki/Oxytocin_
- Uterine orgasm contractions described qualitatively as fundus→cervix peristaltic, like labour in miniature (Masters & Johnson). **Frequency/amplitude at orgasm in a series: UNMEASURED** (see §6).

#### Position change with arousal (elevation)
- **PARTIAL (Masters & Johnson, concordant textbooks):** uterus engorges in excitement/plateau, **lifts upward / stands more vertical (“tenting”)** in plateau, cervix withdraws from vagina / seminal pool; at orgasm cervix may dip; in resolution uterus **returns to original position in 3–4 min**. No cm displacement measurement found — **displacement magnitude UNMEASURED**, timing PARTIAL.
  Sources: https://obgynkey.com/female-sexual-function-and-dysfunction/ ; https://www.scribd.com/doc/236574319/Female-Sexual-Anatomy-and-Physiology

#### Cervix across cycle and arousal
- **PARTIAL (fertility-awareness clinical consensus, not instrumented trials):** 
  - Infertile (early follicular, luteal): **Low, Firm (nose-tip), Closed, Dry**.
  - Periovulatory (oestrogen peak): **Soft (lips), High, Open, Wet — “SHOW”**; os dilates, mucus clear/stretchy/egg-white, volume rises **10–20×** (1–4 g/day total discharge baseline, peak at ovulation — guide-site figure, PARTIAL).
  - Menses: low, slightly open for flow.
  - Post-ovulation switch within **24–48 h** under progesterone: drops, firms, closes, mucus thick/pasty.
  - Arousal-specific cervical change independent of cycle: engorgement, colour shift to purple/violet, elevation with tenting, then descent into seminal pool in resolution (seconds–minutes, textbooks). No quantitative os-diameter-by-arousal data found.
  Sources: https://www.evashark.com/blog/cervical-position-throughout-menstrual-cycle ; http://herbodyguide.com/vagina.html ; https://www.slideshare.net/slideshow/normal-sexuality/1462401

#### Menstrual contractions, dysmenorrhoea pressure data
- **VERIFIED (index) — Ulmsten & Andersson 1979, multichannel microtransducers, 20 healthy non-pregnant + 5 severe primary dysmenorrhoea:**
  - Healthy resting pressure: fundus **18 mmHg (8–52)**, isthmus **13 mmHg (9–46)**, cervix ~18 mmHg.
  - Healthy contraction amplitude: fundus **86 mmHg (36–156)**, isthmus **71 mmHg (21–111)**, cervical complexes usually **<40 mmHg**.
  - Dysmenorrhoea pattern: **asynchronous contractions, high resting pressure, high amplitudes** (exact dysmenorrhoeic means not in accessible abstract).
  Source: https://d.docksci.com/multichannel-intrauterine-pressure-recording-by-means-of-microtransducers_5db4daaa097c478d7f8b4575.html
- **PARTIAL — review criteria / other cohorts (do not average with Ulmsten):** primary dysmenorrhoea characterised by resting tone **>10 mmHg**, active pressure **>120 mmHg**, increased frequency + incoordination (review diagnostic framing). De Ziegler contractility review: at menses in general, resting tone **~40 mmHg (highest of cycle)**, amplitude **up to 60 mmHg**, frequency **~2–3/min (0.5–6)**. A secondary review’s “peaks over 400 mmHg in dysmenorrhoea” is **an outlier, low confidence — do not use without primary verification.**
  Sources: https://pmc.ncbi.nlm.nih.gov/articles/PMC10309238/ ; https://www.gfmer.ch/Presentations_En/Utero-tubal_unit/Utero-tubal_unit.htm ; https://www.academia.edu/63241461/Contractility_of_the_Nonpregnant_Uterus

#### Uterine peristalsis, non-pregnant, by cycle phase
- **VERIFIED (index) — cine-MRI systematic review/meta-analysis (13 studies, 365 women), van Gestel table:**
  | Phase | Frequency /min | Amplitude mmHg | Direction |
  |---|---|---|---|
  | Menstruation | 0.33–3.0 | 13.6 | fundus→cervix |
  | Follicular, mild/early | 1.5–3.3 | 5.2 | fundus↔cervix |
  | Follicular, late / periovulatory | 3.0–6.0 | 2.9 | cervix→fundus |
  | Luteal, early | 2.0–4.0 | rises | — |
  | Luteal, late | 0.8–1.8 | — | opposing / none |
  Peristalsis originates in junctional zone / subendometrial myometrium, wave travels ~4–10 mm per wave in imaging descriptions, oestrogen-stimulated, progesterone-inhibited. No circadian rhythm (9-volunteer cine-MRI, fluctuation <1/min within day). Sporadic sustained whole-myometrium contractions lasting minutes suppress peristalsis (periovulatory frequency 2.43/2 min with sustained contraction vs 4.52/2 min without).
  Sources: https://pmc.ncbi.nlm.nih.gov/articles/PMC11818271/ ; https://cds.ismrm.org/ismrm-2003/0464.pdf ; https://epos.myesr.org/poster/esr/ecr2011/C-0652/background

### 4. Pelvic floor as a system

- **Composition — VERIFIED (index):** ~**70% type I slow-twitch** (postural tone, support, continence) / **30% type II fast-twitch** (rapid closure). Levator ani + striated urethral/anal sphincters show **constant tonic baseline activity** plus phasic bursts (voluntary, cough, postural, orgasm). Innervation S2–S4: levator largely direct sacral branches (S3–S4) + pudendal contribution (block data above).
  Source: https://www.ics.org/Workshops/HandoutFiles/000587.pdf
- **At rest:** vaginal resting pressure / EMG baseline as §1. Glazer sEMG protocol structure (useful as simulation test script): 1 min pre-rest, 5 flick contractions, 5× 10 s holds, 1 min endurance hold, 1 min post-rest. Pathological overactivity = failure to relax / paradoxical contraction when relaxation is needed (ICS definition), prolonged relaxation time after flicks, elevated post-rest baseline. Normative µV values are device/protocol-specific — **do not transplant numbers across systems (PARTIAL at best).**
  Source (protocol description in male CP/CPPS study — protocol is sex-generic, values are not): https://www.dovepress.com/functional-and-structural-characteristics-of-the-pelvic-floor-in-patie-peer-reviewed-fulltext-article-JPR
- **At arousal:** pelvic floor must *relax* to permit tenting/penetration; a relaxed/low-tone floor is associated with better arousal in Padoa workshop review, contrary to “stronger is always better” training claims. Voluntary contractions during arousal are common and confound recordings. **Quantitative EMG-by-arousal-stage curve: UNMEASURED.**
- **At orgasm:** the Bohlen/Carmichael picture — rhythmic striated circumvaginal + anal contractions (§1, §6), EMG amplitude correlates with oxytocin rise and subjective intensity (Carmichael 1994, PARTIAL).
- **Fatigue / relaxation dynamics:** endurance testing borrows anal protocol (§2): 10 s holds (vaginal manometry endurance = area under curve over 10 s, cmH₂O·s), flick relaxation time is the sensitive fatigue/overactivity marker in sEMG literature. **A pelvic-floor fatigue curve during sustained sexual stimulation: UNMEASURED.** Post-activity relaxation to baseline is normally seconds; failure to return to pre-rest baseline within the 1-min post-rest window is the clinical red flag used in Glazer assessment.

### 5. Bruising — deep pass

#### Pathophysiology and chemistry (what actually happens)
- **VERIFIED (textbook-concordant mechanism):** blunt impact → capillary/venule rupture under intact skin → **extravasation** of blood into subcutaneous/deeper tissue → inflammatory response (vasodilation, macrophage influx) → macrophage haemoglobin degradation → resorption via lymphatics. Blood tracks along tissue planes under gravity/movement, so **surface bruise location/size ≠ impact location/volume**, especially deep.
- **Enzymatic chain (correct order — textbooks that list colours sequentially garble this):**
  1. Oxyhaemoglobin (red) → deoxyhaemoglobin (dark red/blue-purple) — **minutes–hours**, oxygen loss, no enzyme needed.
  2. Haem → **biliverdin (green)** via haem oxygenase — days.
  3. Biliverdin → **bilirubin (yellow)** via biliverdin reductase — days, after biliverdin.
  4. Iron from haem → ferritin → **haemosiderin (golden-brown, in macrophages)** — **parallel** iron-storage branch, not a step after bilirubin. Histological haemosiderin is a late marker, but colour textbooks placing “brown at day 4 before green at day 5–6” contradict other textbooks placing green before brown — that disagreement itself proves colour order is not a reliable sequence.
- **Textbook timetable (PARTIAL — present only as the discredited prior):** fresh red; few hours–3 d blue; ~4 d brown (haemosiderin); 5–6 d green (biliverdin/haematoidin); 7–12 d yellow (bilirubin); ~2 weeks resolution. Other reputable tables give green 5–7 d, yellow 7–10 d, brown 10–14 d. Ranges overlap so heavily they cannot discriminate age.
  Sources: http://howmed.net/forensic/bruises-types-causes-factors-color-changes-and-significance/ ; https://storage.themedico.app/printed-books/6154c52a-5adf-4ac2-b3de-3dd2c604592e/324584a722f07fc57aef69cc414d03098cd2a20b3fcf5a6bd10618243b1d3eb9.pdf ; https://www.webmd.com/skin-problems-and-treatments/bruises-article

#### Forensic colour-ageing evidence — what is and is not predictable
- **VERIFIED (index) — Langlois & Gresham 1991, *Forensic Sci Int* 50:227–238:** 369 photographs, 89 subjects aged 10–100, known-age bruises. **Only finding: yellow was not seen in bruises <18 h old.** Not all bruises ever develop yellow, so absence of yellow does **not** imply <18 h. Red/blue/purple/black could appear from **1 h to resolution (up to 21 days in study)**. Bruises of identical cause and age on the same person may look different.
  Sources: https://www.forensicmed.co.uk/wounds/blunt-force-trauma/bruises/ageing-bruising/ ; https://www.ovid.com/jnls/imed/fulltext/10.4103/jimr.jimr_91_25~bruise-identification-and-age-estimation-review-on
- **VERIFIED (index) — Maguire et al. 2005, *Arch Dis Child* 90:187–189, systematic review in children:** 1,495 papers screened, 167 full-text, **only 3 met inclusion**. Clinicians aged bruises to within 24 h with **<40% accuracy**; fresh/intermediate/old classification **55–63%**; intra- and inter-observer reliability **poor** (Bariciak κ ≈ −0.03 for colour in one summary). Conflicting yellow timings across included studies: only after 24 h (Stephenson & Bialas), after 48 h (Carpenter), yellow/green/brown within 48 h (Bariciak). Conclusion quoted: *“A bruise cannot accurately be aged from clinical assessment in vivo or on a photograph… estimating the age of a bruise from its colour has no scientific basis.”*
  Source: https://pmc.ncbi.nlm.nih.gov/articles/PMC1720275/
- Langlois 2007 review: if a bruise has not become clearly yellow, its age cannot be determined with confidence from inspection. Byard & Langlois 2015: macroscopic dating is “at best, highly inaccurate”; photographs should not be relied on for ageing.

#### Depth vs colour, individual variation
- **Deep bruises:** may take **hours to 1–2 days to become visible**, or **never appear externally** (“come-out bruises”). Depth decouples colour from age further: a deep haematoma surfacing late starts its *visible* colour sequence late, while its *tissue* age is older. **No depth→colour correction formula exists — UNMEASURED.**
  Sources: http://howmed.net/forensic/bruises-types-causes-factors-color-changes-and-significance/ ; https://www.slideshare.net/slideshow/bruises-and-lacerations-pptx-forensic-medicine/278946273
- **Skin tone — VERIFIED qualitatively:** on darker skin, early red phase may be invisible; bruise presents as dark brown/purple/black, tenderness/bump may precede any visible change by days; alternate light sources improve detection in clinical/forensic settings. Colour timetables were derived on light skin and **must not be applied to dark skin**.
  Sources: https://www.healthline.com/health/skin/bruises-on-dark-skin ; https://www.webmd.com/skin-problems-and-treatments/bruises-article
- **Other modifiers (textbook-concordant, PARTIAL for magnitude):** anticoagulants/antiplatelets (warfarin, heparin, aspirin), steroids, haemophilia/clotting disorders, liver disease, alcoholism → larger, longer bruises; older age + children → easier bruising (thin skin, fragile capillaries, less fat protection in elderly; loose tissue e.g. eyelid/genital-type tissues bruise extensively with little force, dense/fatty sites e.g. buttock/thigh show less surface colour per volume of blood); site vascularity and fat thickness alter both appearance and speed; light source, observer, bruise size, background all alter perceived colour. **No quantitative modifier coefficients found — model as wide variance, not multipliers.**

#### Pain / tenderness time-course
- **PARTIAL (clinical patient-information level, no primary time-series found):** tenderness/swelling present at onset, **most painful in first few days**, typical visible resolution **~2 weeks** (many sooner); deep/bone-type contusions ache for **weeks (3–6 weeks for bruised ribs as a deep example)**. No VAS-by-day curve for soft-tissue contusion was found — **quantitative pain decay curve UNMEASURED.** Simulation prior: peak 0–72 h, declining over 1–2 weeks for superficial, longer tail for deep — label as assumption.

#### Repeated-impact cumulative effects
- **UNMEASURED.** No controlled human study of repeated impact to the same site with bruise size/colour/healing dose–response was found. Only generic, low-quality statements that re-injury “disrupts healing and may cause persistent discoloration.” **Do not invent a cumulative multiplier.** Defensible modelling choices: (a) each impact starts an independent extravasation process superimposed on residual pigment/tenderness, (b) healing clock for *new* blood restarts, old pigment continues, (c) flag total effect as assumption pending data.

### 6. How responses interlock sexually

**Sequence with time constants (PARTIAL synthesis of VERIFIED components above):**

| Stage | Vagina | Uterus / cervix | Pelvic floor / anus | Systemic |
|---|---|---|---|---|
| Excitement (0–minutes) | Transudate **10–30 s**; vasocongestion, colour deepens, rugae efface | Engorges; begins to lift | Tonic activity continues; voluntary/relaxation interplay | HR/BP/respiration rise; oxytocin begins rising |
| Plateau (30 s–3 min typical textbook) | Outer third narrows (**orgasmic platform**); inner two-thirds balloon; length **→11–12 cm** (M&J) | Fully elevated/tented, cervix withdrawn | Platform muscles congested (bulbocavernosus, pubococcygeus) | Myotonia builds |
| Orgasm (seconds) | Rhythmic contractions, interval **starting <0.8 s, +~0.1 s each** (Bohlen) | Peristaltic fundus→cervix contractions (qualitative); Fox single-case +40 → −26 cmH₂O swing | **Anal contractions synchronised 1:1 with vaginal, larger amplitude** (Bohlen); rectal sphincter rhythmic contractions in M&J tables | Oxytocin **peak** (women ~4.4 pg/mL); contractions begin 2–4 s after perceived onset (M&J) |
| Resolution | Platform disperses **5–10 min**; colour normalises **10–15 min**; length returns ~5 min (textbook table) | Returns to resting position **3–4 min**; cervix descends (into seminal pool if present) | Tone returns to tonic baseline | Oxytocin still ↑ at **5 min**, baseline by **~30 min** (male data); full resolution **15–30 min with orgasm, 2–6 h without** (secondary) |

- **VERIFIED LIVE — the “symphony” is one generator, not three independent oscillators:** Bohlen simultaneous probes prove vaginal and anal contractions are synchronised with identical counts — simulate a **single pelvic contraction train** driving vagina, EAS/anal canal and (qualitatively) uterus, with organ-specific amplitude scaling (anal > vaginal) and baseline offsets (anal baseline higher). Uterine synchrony with that train is **assumed, not measured** — Meston: simultaneous uterus+vagina recordings in a large sample are still needed.
- No refractory period in women in M&J model: return to plateau is physiologically possible immediately with continued stimulation; multiorgasmic oxytocin rises further at second orgasm (Carmichael).
- Arousal without orgasm resolves much more slowly (vasocongestion persists 20–30 min for platform in textbook tables; overall discomfort/irritability up to hours) — an important simulation branch: **orgasm is the fast detumescence trigger; without it, decay is slow.**

---

## Per-organ ‘living behaviour’ parameter tables

### A. Vaginal canal
| Parameter | Value for simulation | Flag |
|---|---|---|
| Resting point pressure, proximal | ~7 mmHg | VERIFIED (single study) |
| Resting point pressure, mid HPZ peak | ~31 mmHg; squeeze ~50 mmHg | PARTIAL |
| Resting balloon pressure (Camtech frame) | 27–33 cmH₂O; MVC increment 6–33 cmH₂O (population-dependent) | PARTIAL, device-locked |
| Resting length | Anterior 6.3 cm, posterior 9.8 cm (MRI means, wide ranges) | VERIFIED (index) |
| Aroused length | 11–12 cm (M&J) | PARTIAL |
| Lubrication onset | 10–30 s | VERIFIED |
| Spontaneous unaroused contractions | Present, unperceived; rate/amplitude unknown | UNMEASURED |
| Orgasm train | See §F; amplitude absolute mmHg unknown | UNMEASURED (amplitude) |
| Distension accommodation τ / compliance curve | No human in-vivo data | UNMEASURED |
| Resolution | Platform 5–10 min; colour/rugae 10–15 min | PARTIAL |

### B. Rectal / anal canal
| Parameter | Value | Flag |
|---|---|---|
| Rectal resting pressure | ~6 mmHg (5–20) | PARTIAL |
| Anal resting pressure, women | 50–88 mmHg typical means; HR normal range 44–110 | VERIFIED (range) |
| Anal squeeze, women | ~100–170 mmHg means; HR range 51–194 (increment/total varies) | PARTIAL |
| HPZ length, women | 2.0–3.6 cm (method-dependent; functional 2.3–4.5) | VERIFIED (range) |
| IAS share of resting tone | ~85% | VERIFIED (textbook) |
| RMC runs | 2–3/min × 3–10 min, every ~92 min day / ~56 min night | VERIFIED (single study) |
| Sampling reflex | Event-triggered on distension; basal rate disputed (8–10 min vs 7/day) | CONFLICTING |
| RAIR | Threshold ~20 mL; relaxation ~95%, 6–7 s; total 22–26 s | PARTIAL |
| Compliance | 11.5±4.6 mL/mmHg (Rao); labs 6–20; capacity 200–500 mL @40 mmHg | PARTIAL |
| Sensation thresholds | First 20–110 mL; urge 60–170; max 110–320 | VERIFIED (range) |
| Fatigue | >50% of max increment sustained criterion over 30 s test; increment decays within 5→20 s averaging windows; ceiling ~3 min voluntary | PARTIAL |
| Fatigue recovery curve | Beyond 30–60 s protocol rests: no data | UNMEASURED |

### C. Uterus / cervix
| Parameter | Value | Flag |
|---|---|---|
| Peristalsis frequency | Menses 0.33–3.0/min; late follicular 3–6/min; late luteal 0.8–1.8/min (full table §3) | VERIFIED |
| Peristalsis amplitude | 2.9–13.6 mmHg by phase (van Gestel table) | PARTIAL |
| Menstrual contraction amplitude (IUP) | Fundus mean 86 mmHg (36–156) healthy recordings; menses reviews: up to 60, resting ~40 | PARTIAL, cohort-dependent |
| Dysmenorrhoea pattern | ↑ resting, ↑ amplitude, ↑ frequency, asynchronous; criteria >10 resting / >120 active | VERIFIED (pattern) |
| Orgasm pressure swing | +40 → −26 cmH₂O, n=1 | PARTIAL, do not generalise |
| Insuck / sperm transport by orgasm | Bulk evidence: little/no role | VERIFIED (review conclusion) |
| Elevation on arousal | Timing return 3–4 min post-orgasm; displacement cm unknown | PARTIAL / UNMEASURED (cm) |
| Cervix cycle states | LFCD ↔ SHOW; switch 24–48 h post-ovulation; mucus ×10–20 at peak | PARTIAL |
| Oxytocin | Baseline ~2.5 → orgasm ~4.4 pg/mL (women, Carmichael assay); ↑ at 5 min, baseline ~30 min | VERIFIED (index) |

### D. Pelvic floor (system)
| Parameter | Value | Flag |
|---|---|---|
| Fibre mix | 70% type I / 30% type II | VERIFIED |
| Baseline | Continuous tonic activity; vaginal pressures §A | VERIFIED |
| BCR latency | 30–45 ms band (lab means 33–44 ms) | VERIFIED (range) |
| PNTML | ~1.9–2.0 ms; prolonged >2.0–2.4 ms | VERIFIED |
| Endurance test | 10 s holds (vaginal); relaxation time after flick = key metric | PARTIAL |
| Arousal EMG curve / sexual fatigue curve | No data | UNMEASURED |

### E. Contusion (any pelvic / soft-tissue site)
| Parameter | Value | Flag |
|---|---|---|
| Appearance latency, superficial | Minutes–hours | VERIFIED |
| Appearance latency, deep | 1–2 days, or never visible | VERIFIED |
| Pigment sequence | Hb red → deoxy blue/purple (h) → biliverdin green (d) + bilirubin yellow (d), haemosiderin brown in parallel | VERIFIED (chemistry) |
| Textbook colour windows | Green ~5–7 d, yellow ~7–12 d, resolution ~14 d | PARTIAL, overlapping |
| Forensic age rule | Yellow ⇒ >18 h only; all other colour dating invalid; accuracy <40% / 24 h | VERIFIED |
| Pain | Peak first few days; superficial resolves ~2 wk; deep weeks | PARTIAL |
| Quantitative pain decay, depth correction, repeat-impact dose–response | No data | UNMEASURED |

### F. Orgasm contraction train (shared pelvic generator)
| Parameter | Value | Flag |
|---|---|---|
| Initial interval | ~0.6 s (men, instrumented); women start <0.8 s, exact start not in abstract | VERIFIED / PARTIAL |
| Interval evolution | **+~0.1 s per contraction, linear** | VERIFIED LIVE |
| Count / duration | Type I ~13 s; Type II ~50.6 s incl. irregular tail; M&J 8–15 contractions | PARTIAL |
| Amplitude envelope | Rises first half, peaks ~mid-series (men: 7th–8th), then falls; complete relaxation between (men) | VERIFIED |
| Synchrony | Vaginal = anal, 1:1, same count; anal amplitude + baseline > vaginal | VERIFIED LIVE |
| No-contraction orgasms | 2/11 women (Type IV) — generator output can be absent despite subjective orgasm | VERIFIED LIVE |
| Uterine participation in train | Qualitative only | UNMEASURED |

---

## Could not verify / open questions

1. Absolute vaginal/anal orgasm contraction amplitudes (mmHg/cmH₂O) — Bohlen abstract gives relative relations only; full text not retrieved.
2. Vaginal accommodation/compliance time-course in humans — essentially absent from literature found.
3. Orgasmic uterine pressure/frequency in n>1 — only Fox n=1.
4. Sampling-reflex basal frequency — sources conflict by ~50×.
5. Anal/pelvic-floor recovery curves beyond 60 s protocol rests.
6. Bruise quantitative pain-by-day curve, depth-correction, and repeated-impact cumulative dose–response — no primary data found.
7. Cervical os diameter and uterine elevation distance (cm) by arousal stage — qualitative only.
8. Most sex-physiology numbers rest on n=9–26, 1966–1994, nulliparous, young, self-stimulation in lab — generalisation to other ages, parity, menopause, coital context is unproven. Dysmenorrhoea IUP cohorts disagree by method; the >400 mmHg claim was not used.
9. Mission left unspecified: target population (age/parity/menopause), coital vs self-stimulation context, and time resolution needed — defaults above are young nulliparous lab data where that is all that exists, flagged as such.

## Sources
All URLs copied verbatim from search/open results, read 2026-11-09 via web index except Bohlen 1982 PubMed (verified live, opened 2026-11-09 05:24 UTC):
- Bohlen female orgasm — https://pubmed.ncbi.nlm.nih.gov/7181645/
- Bohlen male orgasm — https://pubmed.ncbi.nlm.nih.gov/7458658/
- Meston Women's Orgasm review — https://www.researchgate.net/publication/6874940_Women's_orgasm
- Vaginal pressure profile (Guaderrama) — https://www.academia.edu/14339495/The_vaginal_pressure_profile
- Vaginal HPZ HDM — https://pmc.ncbi.nlm.nih.gov/articles/PMC2910785/
- Vaginal biomechanics review — https://www.nature.com/articles/s44294-024-00047-7
- Masters & Johnson summary (ObGyn Key) — https://obgynkey.com/female-sexual-function-and-dysfunction/
- Resolution timings — https://www.scribd.com/doc/236574319/Female-Sexual-Anatomy-and-Physiology
- BCR / pudendal studies — https://pmc.ncbi.nlm.nih.gov/articles/PMC11352200/ ; https://www.aginganddisease.org/EN/10.14336/AD.2016.0309 ; https://new.scielo.br/j/ibju/a/XR4jLKVJs4RKXVDYfcpyWCB/?lang=en&format=pdf&ilang=pt_BR
- Anal manometry normals — https://plasticsurgerykey.com/manometry-rectoanal-inhibition-and-compliance-assessment-in-proctologic-practice-approaches-in-the-reoperative-case/ ; https://journals.plos.org/plosone/article/file?id=10.1371/journal.pone.0333188&type=printable ; https://pmc.ncbi.nlm.nih.gov/articles/PMC3968922/table/T1/
- London protocol / IAPWG — https://pmc.ncbi.nlm.nih.gov/articles/PMC6923590/
- Squeeze optimisation / fatigue — https://pmc.ncbi.nlm.nih.gov/articles/PMC9529769/ ; https://pmc.ncbi.nlm.nih.gov/articles/PMC9418387/
- Sampling reflex review — https://www.thieme-connect.com/products/ejournals/html/10.1055/s-0043-1773800
- RAIR parameters — https://www.academia.edu/44450055/Different_anal_pressure_profiles_in_patients_with_anal_fissure
- Rectal compliance — https://www.medscape.com/viewarticle/528665 ; https://medspira.com/uploads/general/AnolrectalManometryMinimumStandards.pdf
- Rectal motor activity (Orkin) — https://pmc.ncbi.nlm.nih.gov/articles/PMC1434290/
- Uterine peristalsis cine-MRI meta — https://pmc.ncbi.nlm.nih.gov/articles/PMC11818271/
- Dysmenorrhoea / IUP — https://pmc.ncbi.nlm.nih.gov/articles/PMC10309238/ ; https://d.docksci.com/multichannel-intrauterine-pressure-recording-by-means-of-microtransducers_5db4daaa097c478d7f8b4575.html ; https://www.gfmer.ch/Presentations_En/Utero-tubal_unit/Utero-tubal_unit.htm
- Fox / insuck / Levin — https://www.sciencedirect.com/science/article/abs/pii/S1743609515335384 ; https://www.researchgate.net/publication/261765816_Peri-implantation_Intercourse_Lowers_Fecundability
- Oxytocin systematic review — https://pmc.ncbi.nlm.nih.gov:443/articles/PMC8360917/
- Cervix cycle — https://www.evashark.com/blog/cervical-position-throughout-menstrual-cycle
- Pelvic floor workshop — https://www.ics.org/Workshops/HandoutFiles/000587.pdf
- Bruise ageing forensic — https://www.forensicmed.co.uk/wounds/blunt-force-trauma/bruises/ageing-bruising/ ; https://pmc.ncbi.nlm.nih.gov/articles/PMC1720275/
- Bruise colour / skin tone — https://www.webmd.com/skin-problems-and-treatments/bruises-article ; https://www.healthline.com/health/skin/bruises-on-dark-skin
