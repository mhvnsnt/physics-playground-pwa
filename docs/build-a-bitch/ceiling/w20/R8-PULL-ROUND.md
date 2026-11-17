# R8 PULL-ROUND — citable clinical numbers, direct fetch (L7, 2026-11-17)
Lane L7, CEILING-COMPLETION. Closes the R8 fetch gaps named in audit lane C
(C-65 / C-66 / C-67 / C-70 / C-71) and the C-75 pull-order items (6)(7)(8).

## Method
Every number below was fetched direct from a primary or publisher source on
2026-11-17 (web search + publisher/PMC pages read, not title guesses).
Status per value:
- **FETCHED** — read from the source named, with the number quoted.
- **NOT-VERIFIED** — the finding named it, this round could not confirm it
  as a cited value; the value is recorded as absent, never defaulted.
- **NOT-PINNED** — the author/year shorthand in the finding does not resolve
  to one exact paper in this round; the closest verified neighbour is given.
- **WEAK** — only a low-grade source (flashcard, secondary summary) was found.

Licence is never a gate (standing rule) — licences are logged honestly
alongside each pull; nothing below was withheld on licence grounds.

## C-65 — Sphincter numbers (Carrington / Sharma / JNM 2022)

### Carrington — correction to the finding's shorthand
The finding says "Carrington 2020". Two different Carrington papers exist:
- **Carrington et al. 2014**, "Traditional measures of normal anal sphincter
  function using high-resolution anorectal manometry (HRAM) in 115 healthy
  volunteers", *Neurogastroenterol Motil* 26:625–635, DOI 10.1111/nmo.12307,
  PMID 24628873 — **this is the normals paper**.
- **Carrington et al. 2020**, "Standardized testing protocol and the London
  classification for disorders of anorectal function", *Neurogastroenterol
  Motil* 2020 — the protocol paper (cited by the BSG ARM template).
FETCHED (via BSG ARM template report, which cites "Normal values according
to Carrington et al, NGM 2014"):
- Mean anal canal resting pressure **45 mmHg** (range **33–101**)
- Anal canal length **3.6 cm** (range **2.3–4.9**)
- Incremental anal squeeze pressure **118 mmHg** (range **45–315**)
- Cough: anal pressure **54 mmHg**, rectal **38 mmHg** (anal > rectal)
- Push: max rectal pressure **41 mmHg** (>18), anal pressure decrease
  **22 mmHg** (>0)

### Sharma 2021 — FETCHED
Sharma M et al., "A Multicenter Study of Anorectal Pressures and Rectal
Sensation Measured with Portable Manometry in Healthy Women and Men",
*Neurogastroenterol Motil* 2021;33(6):e14067, DOI 10.1111/nmo.14067
(PMC8169521). 108 subjects (74 women) with normal balloon expulsion.
- During squeeze, anal resting pressure rose ~**2× in women, ~3× in men**.
- Anal squeeze pressure and rectal pressure during evacuation greater in
  men than women (P ≤ 0.02).
- Women ≥50 y: lower anal resting pressure; greater rectal pressure and
  rectoanal gradient during evacuation (P ≤ 0.01).
- Normal rectal balloon expulsion **<60 s**.
- NOTE (finding C-74): "Sharma female <50 y 58–90" is a DIFFERENT
  manometry generation (portable Mcompass) from Carrington HRAM — the two
  ranges must never be mixed without the system tag. The 58–90 range is
  carried in the runtime as a FROM-FINDING preset, not a re-fetched number.

### JNM 2022 (Deshmukh et al.) — FETCHED
Deshmukh R et al., "Normal Values of High-resolution Anorectal Manometry of
Healthy Indians", *J Neurogastroenterol Motil* 2022;28:401–408,
DOI 10.5056/jnm21107. 93 healthy volunteers, 20-channel water-perfused HRAM.
Medians (male / female):
- Anal resting pressure **88 (33–132) / 94 (48–117)** mmHg
- Maximum anal squeeze **165 (90–377) / 147 (83–259)** mmHg
- Anal squeeze increment **90 (32–150) / 66 (10–160)** mmHg (P=0.006)
- Endurance squeeze **136 (45–199) / 127 (86–237)** mmHg
- Rectal pressure during push **70 / 54** mmHg; anal pressure during push
  **82 / 63** mmHg
- First sensation **40 / 30** mL; desire to defecate **105 / 90** mL;
  maximum tolerable **160 / 140** mL

### C-65 open sub-gaps — still open (recorded, not filled)
- No diameter-vs-pressure aperture curve ("butthole opens" visual has no
  citable curve). Runtime aperture is a labelled DESIGN-PARAMETER map.
- No sex-stratified RAIR latency. Left null in the runtime.
- Flatus volume/velocity not found. Not guessed.

## C-66 — Vaginal baseline + orgasm timing (Barnhart / Bohlen / Janssen / Schultz / Levin)

### Barnhart 2006 — FETCHED
Barnhart KT et al., "Baseline dimensions of the human vagina",
*Hum Reprod* 2006;21(6):1618–1622, DOI 10.1093/humrep/del022,
PMID 16478763. 77 MRI scans on 28 women, reproductive age.
- Mean vaginal length (cervix to introitus) **62.7 mm** (range 40.8–95.0 mm)
- Mean width: proximal vagina **32.5 mm**, pelvic diaphragm **27.8 mm**,
  introitus **26.2 mm**

### Bohlen 1982 — FETCHED
Bohlen JG et al., "The female orgasm: Pelvic contractions",
*Arch Sex Behav* 1982;11(5):367–386, DOI 10.1007/BF01541570.
11 nulliparous women (24–33 y), self-stimulation to orgasm, 3 occasions each.
- Near perceived orgasm onset a series of REGULAR contractions began (9/11).
- Anal and vaginal contraction waveforms SYNCHRONIZED; SAME number of
  contractions in each lumen. Anal baseline higher, amplitudes larger.
- Amplitudes initially low, INCREASED through the first half of the regular
  series, then DECREASED.
- Three subjects' orgasms were Type I (regular contractions only).

### Levin 2016 — FETCHED
Levin RJ & Wylie K, "Vaginal Vasomotion — Its Appearance, Measurement, and
Usefulness in Assessing the Mechanisms of Vasodilatation",
*J Sex Med* 2016. 14 healthy premenopausal women, intravaginal infrared
photoplethysmography (VPA).
- Basal traces show two VPA populations: high-amplitude (h-VPA) and
  low-amplitude (l-VPA, ~half the amplitude).
- On sexual arousal l-VPAs CONVERT to h-VPAs; l-VPAs decrease/disappear.
- Even a SHORT (1-minute) arousal shifts the l-VPA count — a more sensitive
  index of genital arousal than max VPA amplitude alone.
- With cessation of stimulus, slow recovery of l-VPAs; orgasm did not
  appear to facilitate recovery.

### Geer & Quartararo 1976 — FETCHED (orgasm duration anchor)
Geer JH & Quartararo JD, "Vaginal blood volume responses during
masturbation", *Arch Sex Behav* 1976;5(5):403–413.
- Mean orgasm duration **16.7 s** (range **7.5–25 s**, n=7).
- Rapid DECREASE in pooled vaginal blood volume at orgasm onset, upturn after.

### Janssen 2008 — NOT-PINNED
The finding's "Janssen 2008" does not resolve to one exact paper in this
round. Closest VERIFIED neighbours:
- Prause N & Janssen E, "Blood flow: vaginal photoplethysmography",
  chapter in Goldstein et al., *Women's Sexual Function and Dysfunction*
  (2005): the VPG method reference (VPA = AC signal, VBV = DC signal;
  VPA responds to sexual stimuli specifically).
- Gerritsen J et al. 2009, *J Sex Med* 6:1678–1687 (Janssen co-author):
  clitoral photoplethysmograph; VPA and CBV both rise to erotic film;
  skin-conductance change predicted CBV (b=-0.61) but not VPA.
- Janssen E, Prause N & Geer JH (2007) is cited in the VPG literature for
  processing approaches. No 2008 Janssen paper was confirmed — do not cite
  "Janssen 2008" as a specific paper until pinned.

### Schultz 1999 — NOT-PINNED
No exact "Schultz 1999" paper was located in this round. Closest VERIFIED
neighbour: Schultz et al. on the law of initial value in female sexual
arousal (vaginal photoplethysmography across menstrual phases) — the
catalogue record found is dated **1993**, not 1999. Do not cite
"Schultz 1999" as a specific paper until pinned.

### C-66 open sub-gaps — still open
- No quantitative vaginal compliance curves in open literature (any stretch
  sim uses a DESIGN-PARAMETER curve, labelled as such).
- No vaginal wall thickness / rugae mesh dataset.
- Clitoral MRI dimensions not verified (O'Connell 2005 known citation,
  do not rank).

## C-67 — Swallow timing + LES pressures (StatPearls + Steele ASPEKT)

### StatPearls LES — FETCHED
Rosen RD & Winters R, "Physiology, Lower Esophageal Sphincter",
StatPearls (updated 2023-03-17), CC BY. https://www.statpearls.com/articlelibrary/viewarticle/24441/
- LES tonically contracted, average pressure **15–30 mmHg** (about 30 mmHg).
- Swallow-induced LES relaxation **~5 s** (mechanism section: begins within
  2 s of swallow onset, lasts **6–10 s**); relaxes to ~**3 mmHg**
  (intragastric pressure).
- Opening of **13 mm** required for a bolus to pass freely.
- After-contraction up to 10 s in the upper LES after relaxation ends.

### Swallow phase timing — FETCHED
- Pharyngeal phase **1–2 s**; esophageal phase **8–10 s**
  (Guyton & Hall, *Textbook of Medical Physiology* 11th ed., via WikiLectures).
- Oral transit phase **<1–1.5 s** (Logemann 1997, via CSD teaching slides).
- Esophageal transit mean **8.8 s** (scintigraphy transit table, J Nucl Med).
- Pharyngeal transit time mean **0.99 s** in children (Auckland VFSS thesis,
  n=133) — paediatric, noted, not used as the adult value.

### Steele ASPEKT — NOT FETCHED
No ASPEKT dataset numbers were verified in this round (search returned
general swallow timing, not the ASPEKT reference set). ASPEKT remains an
open fetch: Steele et al.'s Analysis of Swallowing Physiology: Events,
Kinematics and Timing — fetch direct before citing ASPEKT numbers.

### C-67 open sub-gaps — still open
- TLESR duration "10–45 s" (finding C-67) **NOT VERIFIED** in this round.
  Left null in the runtime; never defaulted.
- UES pressure + throat-bulge diameter unverified. Left null.
- Swallow frequency/day not from a primary source.

## C-70 — Involuntary face numbers (blink, pupil, blush, HR, RR, BP)

### Pupil — FETCHED (with a correction to the finding)
The finding says "Master et al. 2020". **No "Master et al. 2020" pupil paper
was found.** Closest VERIFIED source:
- Attard-Johnson J et al. 2021, "Measurement of Sexual Interests with
  Pupillary Responses: A Meta-Analysis", *Arch Sex Behav* 50:3385–3411,
  DOI 10.1007/s10508-021-02137-y. Studies 1965–2020: 15 studies heterosexual
  men (N=550), 5 gay men (N=65), 4 bisexual men (N=124), 13 heterosexual
  women (N=403), 3 lesbian women (N=132).
  - Only heterosexual and gay men showed dilation clearly in line with
    orientation. Heterosexual women: larger pupils to male vs female
    stimuli, magnitude SMALL and NON-SIGNIFICANT. Lesbian women: greater
    dilation to MALE stimuli.
  - Moderators: stimulus explicitness, measurement technique, self-report.
- Rieger G et al. (Cornell/Essex): genital arousal and pupil dilation
  corresponded more strongly in men than women; pupils dilate to preferred
  sex in men.
- The runtime reports pupil diameter change % as a PHYSICAL parameter only
  (concordance rule); the meta-analysis reports effect sizes, not a citable
  % diameter change — the runtime's 8% design magnitude is labelled
  DESIGN-PARAMETER.

### Blush — FETCHED
- Drummond PD 1997, "The effect of adrenergic blockade on blushing and
  facial flushing", *Psychophysiology* 34:163–168. Beta-blockade prevented
  blood-flow increase in infrequent blushers during mental arithmetic and
  PARTIALLY inhibited vasodilation during singing; alpha blockade did NOT
  affect blushing. Blushing propensity is not explained by adrenoceptor
  density.
- Steurer J et al. 1997, "Skin hyperemia in a habitual blusher",
  *Vasa* 26(2):135–136, PMID 9174392 (case report, n=1): forehead skin
  blood flux rose suddenly **20 → 45 arbitrary units**, returned to
  baseline after **~3 minutes**. First documented emotionally-provoked
  head-skin hyperemia. Single-case ratio (45/20 = 2.25×) — not a
  population value.
- Drummond et al. 2003: no individual differences in blood flow at task
  onset, but blush PERSISTED LONGER in high blushing-anxiety individuals.
- Drummond & Mirco 2004: staring at one side of the face increased cheek
  temperature/blood flow on THAT side only.

### C-70 open sub-gaps — still open
- No blush colorimetry/flow numbers (beyond the single Steurer case above).
- Tear volume 6.5–8 µL is WEAK (flashcard source only) — NOT used.
- Blink / HR / RR / BP citable numbers were not direct-fetched as cited
  values in this round — open fetch, not guessed.

## C-71 — WHO 2021 semen numbers

### WHO 2021 — FETCHED
WHO, *Laboratory Manual for the Examination and Processing of Human Semen*,
6th edition, 2021 (freely downloadable from WHO). 5th-centile lower
reference limits / distributions from ~3,500 fertile men (partner conceived
naturally within ≤12 months):
- Semen volume **1.4 mL** (95% CI 1.3–1.5)
- Sperm concentration **16 ×10⁶/mL** (15–18)
- Total sperm number **39 ×10⁶/ejaculate** (35–40)
- Total motility **42%** (40–43); progressive motility **30%** (29–31)
- Normal forms (strict morphology) **4%** (3.9–4.0)
- Vitality **54%** (50–56); pH **≥7.2**
- (5th edition for comparison: 1.5 mL / 15 / 39 / 40% / 32% / 4% / 58%.)
- NOTE: the 6th edition frames these as distributions/decision limits, not
  "normal values" — the manual itself says semen examination cannot strictly
  differentiate fertile from infertile samples.
- SCHEMA CONSEQUENCE (standing, C-74 BLOCKED): all 46 biology profiles are
  female and no male-profile schema extension exists. These numbers are
  recorded HERE ONLY. No profile was edited in this lane, and no male field
  was bolted onto a female profile. Female ejaculation volume has no
  population data — mark DESIGN-PARAMETER if ever added, never a measured claim.

## Concordance anchor (applies to every section above)
Chivers ML et al. 2010: r ~ 0.26 between women's self-reported desire and
genital (VPG) response. Physical signs are never coded as desire/consent —
in the runtime, in this doc, and in any profile that ever consumes these
numbers. Reaction profiles carry physical parameter ranges only.

## What this round did NOT do
- No biology profile edited (C-74 BLOCKED on coordinator + schema-owner
  sign-off — untouched by this lane).
- No number above was invented to fill a gap: every NOT-VERIFIED /
  NOT-PINNED / WEAK item is listed as such in its section.
- "Master et al. 2020", "Janssen 2008", "Schultz 1999", "Carrington 2020"
  (as a normals citation), TLESR 10–45 s, and Steele ASPEKT numbers are NOT
  citable from this round — use the corrected/nearest sources named above.
