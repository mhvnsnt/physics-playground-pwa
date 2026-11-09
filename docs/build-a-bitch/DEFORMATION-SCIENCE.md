# Soft-Tissue Deformation as Measurable Physiology
## Throat · Stretching · Bulging · Bruising — a numbers-first survey for a scientific body-simulation system

**Read date for all sources:** 2026-11-08 (CST). **Flag key used throughout:**
- **VERIFIED** — the number appears in a peer-reviewed / primary clinical source whose text was read in this run (search-index text, or full text where marked *full-text read*).
- **DERIVED** — arithmetic / geometry / physics applied by me to VERIFIED inputs. Reproducible, but not itself measured in a paper.
- **NO-DATA** — no usable measurement was found in the literature searched. Stated plainly rather than filled in.
- **CONTESTED** — sources disagree; the disagreement is reported, not resolved by picking one.

Unit conversions used: 1 kPa = 7.50 mmHg; 100 mbar = 75 mmHg = 10 kPa.

---

## Summary — the five headline findings

1. **The throat is the best-instrumented area in this report for *reflex thresholds* and the worst for *visible deformation*.** Dentistry gives a validated 5-grade gag scale and a calibrated air-pulse sensory test (normal laryngeal reflex at <4 mmHg); anaesthesia/ENT MRI gives tongue volume (~90 cm³), soft-palate length (~40 mm) and pharyngeal areas. **No study found measures external neck/throat surface displacement during pharyngeal distension — that parameter is NO-DATA** and any sim value for it is invention, not physiology.
2. **The single most simulation-ready viscoelastic dataset is human scalp in vivo:** at fixed stretch, closure force relaxes **44% in 300 s and 65% in 1800 s, relaxation time ≈270 s**, with creep widening the accommodated span 30–42% over the same window. Perineal tissue shows the same shape at larger strain: **−40% stress over 900 s at 75% strain**.
3. **Visible abdominal bulge is mostly wall behaviour, not volume.** On CT, functional-bloating patients protruded the anterior wall **14 mm with only +0.3 L** abdominal volume (diaphragm descended 12 mm instead), while true volume loading (+1.4 L) gave 23 mm. Gas-retention experiments converge on **~700 mL retained gas ≈ +14 mm girth; ~400–550 mL ≈ +6–8 mm**. A sim that maps volume→girth linearly without a wall/diaphragm term will be wrong in the clinically documented direction.
4. **Bruising thresholds separate cleanly by timescale.** Capillaries blanch/close at ~**32 mmHg** positive pressure (Landis, classic); suction petechiae/ecchymosis are produced in the cupping literature at **−225 to −300 mmHg for 5–20 min**; epidermis physically separates from dermis (suction blister) at a **median −210 mmHg held ~75 min**. There is **no measured suction threshold for a "hickey"** — NO-DATA; cupping is the nearest analogue and must be labelled as such.
5. **Mucosa and skin run on different clocks.** Palatal petechiae appear ~day 2, are typically documented at ~30 mm diameter, and resolve in **<7 days (case series: complete remission ≤14 days)** with essentially no surface deformation. Oral wounds re-epithelialise ~4× faster than skin (100% vs <25% at 24 h for 1 mm wounds); skin bruise colour evolution takes **14–25 days** and, per forensic consensus, **cannot be dated by colour** except that yellow implies >~18 h.

---

## Findings

### 1. THROAT, DENTIST-LEVEL

#### 1a. Gag severity indices / scales

**Gagging Severity Index (GSI), Dickinson & Fiske (2005)** — the standard dental scale, 5 grades — VERIFIED:
| Grade | Definition (abridged verbatim) |
|---|---|
| I | Very mild, occasional, controlled by the patient; occurs only in high-risk procedures (maxillary impression, work on distal/palatal/lingual molar surfaces) — "normal" reflex under difficult circumstances |
| II | Mild; control regained by patient with reassurance from dental team; occurs occasionally in routine procedures |
| III | Moderate; consistent, limits treatment options; gagging-prevention measures usually required; control hard to regain without stopping |
| IV | Severe; occurs with **all** forms of treatment including simple visual examination; treatment impossible without special measures |
| V | Very severe; affects patient behaviour and dental attendance; treatment impossible without specific treatment for gag control |

Source: https://www.jsaapd.com/abstractArticleContentBrowse/JSAAPD/22508/JPJ/fullText (index) and the same table in https://www.nature.com/articles/bdjteam201759.pdf?error=cookies_not_supported&code=2e9bf14c-bf29-4f6b-8d6b-a1c47181cc90 (index).

**Gagging Prevention Index (GPI), same authors** — outcome twin of the GSI, also I–V: I = reflex obtunded, treatment completely successful; II = partial control, treatment possible with occasional gagging; III = partial control, treatment part-completed or alternative used; IV = inadequate control, only very simple procedures; V = no control, even simple treatment impossible. VERIFIED, same sources.

*Simulation use:* GSI is an **ordinal trigger-susceptibility parameter, not a deformation magnitude**. Nothing in the dental literature attaches mm of tissue movement to a GSI grade — that mapping is NO-DATA (see §5).

#### 1b. Pharyngeal sensitivity mapping — trigger sites and instruments

**Trigger zones (somatic gag)** — six consistently listed sites, VERIFIED: (1) palatoglossal arch, (2) palatopharyngeal arch, (3) posterior third of tongue, (4) palate, (5) uvula, (6) posterior pharyngeal wall. Physical stimulation of these zones triggers the somatic reflex; afferent limb CN IX, efferent CN X. Source: https://ijdsir.com/uploads/pdf/16039778642515.pdf (index); corroborated by https://www.researchgate.net/publication/326199254_Etiology_and_Management_of_Gag_Reflex_in_the_Prosthodontic_Clinic_A_Review (index). Anatomical modifiers reported in the same reviews: longer soft palate, larger hard–soft palate angle, and an atonic palate letting the uvula contact the tongue all increase gagging propensity (qualitative, no mm threshold given).

**Quantitative site-sensitivity — the closest thing to a map.** A study of 65 healthy young adults touching five oropharyngeal regions with four stimulus types measured *swallowing*-reflex elicitation (not gag — do not conflate): uvula **29.6%**, palatine tonsils **26.7%**, superior palatoglossal arch **25%**, base of tongue **25%**, inferior palatoglossal arch **21.2%** of touches elicited the reflex; most efficient stimuli were a cold 00 laryngeal mirror (28.6%) and frozen moist gauze (27.3%). VERIFIED (index): https://www.scielo.br/j/pfono/a/NvGGsbg99PCQ34krhv4LmDz/?format=pdf&lang=en
*Interpretation:* even at the most sensitive site, a single light touch fires the reflex only ~1 time in 3–4 — sensitivity is probabilistic, which a sim should model as a per-contact probability rising posteriorly, not an on/off zone.

**Calibrated instrument — FEESST air-pulse testing.** The only truly instrumented pharyngeal/laryngeal sensitivity scale found: 50 ms air pulses delivered endoscopically to the aryepiglottic fold, pressure raised until the laryngeal adductor reflex (LAR) fires. **Normal: <4.0 mmHg; mean threshold 2.60 mmHg (2.06 mmHg age <41, 2.97 mmHg age >60); moderate impairment 4–6 mmHg; severe >6 mmHg.** Clinical shorthand bins: response at 3 mmHg = normal, 6 = mild, 9 = moderate, none at 9 = severe. VERIFIED (index): https://pmc.ncbi.nlm.nih.gov/articles/PMC4171040/
*Note the contrast:* laryngeal mucosa detects a **~3 mmHg** air puff, while gag is normally elicited by firm contact (cotton swab / tongue blade / ball burnisher are the dental test instruments — none is force-calibrated in the dental literature; dental gag testing is uninstrumented, VERIFIED as an absence across the reviews above).

**How often is the gag reflex absent in healthy people? CONTESTED, method-dependent:**
- Lancet 1995, n=140 healthy (half elderly): gag **absent in 37%**, pharyngeal sensation absent in only 1 subject (~0.7%). https://www.thelancet.com/journals/lancet/article/PIIS0140-6736(95)90584-7/abstract (index)
- CHEST study, n=127 adults, cotton-swab stroke: absent palatal reflex **31%**, absent pharyngeal reflex **33%**, unrelated to age/sex. https://journal.chestnet.org/article/S0012-3692(16)38136-3/fulltext (index)
- Hughes & Wiles, n=171 healthy: palatal motor response not elicited on first testing in only **1.1%**, pharyngeal in **4.1%**, with large within-subject variation across 5 sessions. https://www.researchgate.net/publication/14525919_Palatal_and_pharyngeal_reflexes_in_health_and_in_motor_neuron_disease (index)

The spread (4% → 37% "absent") is a stimulus-intensity artefact: weak single strokes fail often, firmer/repeated testing almost always elicits something. For a sim: **population prior ≈ one-third show no gag to a light first stimulus; ≈5% are robustly non-responsive.** Both ends VERIFIED, the choice between them must be flagged DERIVED.

#### 1c. Oral / pharyngeal dimensions (dental & anaesthesia literature)

| Quantity | Value | Flag / source |
|---|---|---|
| Maximal mouth opening (interincisal), Nepal n=700, 18–68 y | mean **47.1 mm**, range 33.7–60.4; minimum limit of normal **34 mm** | VERIFIED — https://pubmed.ncbi.nlm.nih.gov/9043002/ |
| Mouth opening, Nigerian adults | men **56.1 ± 4.8 mm** (44–73), women **52.3 ± 4.3 mm** (41–65) | VERIFIED — https://www.santetropicale.com/club/pdf/ost70/70_05.pdf |
| Mouth opening, Bulgarian adults | men 51.8 mm, women 47.6 mm (review summary) | VERIFIED (index) — https://journals.mu-varna.bg/index.php/ssmd/article/download/1228/1235 |
| Tongue volume, MRI, non-OSA controls | **90.0 ± 11.9 cm³**; OSA patients 135.9 ± 13.7 cm³ | VERIFIED — https://onlinelibrary.wiley.com/doi/10.1016/j.wjorl.2017.05.002 |
| Tongue volume, "expected range" cited in bariatric-OSA MRI work | **70–90 mL** (their OSA cohort mean 102.6 mL) | VERIFIED — https://link.springer.com/article/10.1007/s11695-025-08352-z |
| Soft palate length, MRI | **39.8 ± 4.3 / 39.0 ± 4.9 mm** (ceph/MRI, control/OSA — no group difference); Rodenstein healthy: **41 ± 4 mm** | VERIFIED — Wiley above; https://www.academia.edu/16777792/Pharyngeal_shape_and_dimensions_in_healthy_subjects_snorers_and_patients_with_obstructive_sleep_apnoea |
| Soft palate max thickness, MRI | **9.2 ± 2.4 mm** control, 9.8 ± 2.0 mm OSA; hypertrophic OSA cohort 12.5 ± 0.2 mm | VERIFIED — Wiley / Springer above |
| Pharynx length (nasopharynx→C6) | ~**12–14 cm** | VERIFIED (secondary summary) — https://biologyinsights.com/how-big-is-your-throat-average-size-and-anatomy/ |
| Sagittal pharyngeal area, MRI, healthy | **15.4 ± 1.0 cm²** (soft-palate area 3.7 ± 0.5 cm², available airway 11.7 ± 1.1 cm²) | VERIFIED — Rodenstein, academia.edu above |
| Shortest retropalatal diameter, healthy | **0.6 ± 0.2 cm** — the narrowest airway point at rest | VERIFIED — Rodenstein above |
| Minimum pharyngeal cross-sectional area | estimates **59 mm² (fast CT) to 320–450 mm² (acoustic reflection)** — technique dominates the number | CONTESTED — https://www.academia.edu/32408572/The_upper_airway_in_sleep_physiology_of_the_pharynx |

*Simulation use:* resting pharyngeal lumen is a **slit, not a tube** — ~6 mm AP at its tightest (retropalatal) point in awake healthy adults. Any distending object larger than that is necessarily displacing tongue-base/soft-palate/lateral-wall tissue from first contact; there is no "empty space" phase. Tongue is a ~90 cm³ near-incompressible muscular hydrostat: volume pushed down/back reappears elsewhere (DERIVED from incompressibility; the displacement *pattern* is NO-DATA).

#### 1d. Palatal petechiae / erythema after oral sex / suction — the documented clinical sign

This is real, repeatedly case-reported, and mechanistically explicit. VERIFIED, *full-text read*: https://pmc.ncbi.nlm.nih.gov/articles/PMC11730440/ (Shunmugavelu & Paari, GMS Hyg Infect Control 2024):

- **Mechanism (verbatim substance):** "direct and forceful contact of the distal penis against the palate along with negative pressure, resulting in mucosal injury with **rupture of submucosal vessels and hemorrhage**"; the glans contact "may create a hematoma due to blunt trauma and **dilation of the blood vessels caused by the negative pressure created while sucking**."
- **Index case:** 57-year-old woman, incidental **round erythematous petechiae with a clear centre, ~3 cm maximum diameter**, soft palate; asymptomatic, patient unaware; last fellatio **3 days** before the dental visit.
- **Timing:** "characteristic clinical picture of palatal petechiae **arises 2 days following the trauma**… palatal lesions **usually resolve within 7 days**"; elsewhere in the same paper: "resolves spontaneously, **usually in less than a week or two**."
- **Spectrum of presentations** in the cited literature: palatal ecchymosis, erythema, hemorrhage, petechiae, purpura.

Corroboration:
- **Veraldi et al. 2025, 10 cases** (9 F, 1 M, age 29–59): almost always asymptomatic, 2/10 mild burning; no treatment; **complete remission within 2 weeks**. VERIFIED (index): https://pubmed.ncbi.nlm.nih.gov/40444902/
- **Worsaae & Wanscher 1978:** circular soft-palate lesion of erythema + petechiae + dilated vessels + vesicles; **healed in a few days**. VERIFIED (index): https://pdfs.semanticscholar.org/1ee3/f3d3a3b1bd769440e5fcf931dceb68906ec8.pdf

**How much suction can a mouth actually make?** No adult maximal-oral-vacuum study was found (NO-DATA for the maximum). Measured adult sucking tasks: straw drinking in healthy adults, mean peak negative intraoral pressure **−4.1 to −10.4 kPa (≈ −31 to −78 mmHg)** depending on straw resistance, with an earlier study reporting **90 mmHg (12 kPa)** for a 5 mm straw. VERIFIED (index): https://mdpi-res.com/d_attachment/ijom/ijom-39-00004/article_deploy/ijom-39-00004.pdf?version=1738736759
The often-quoted **−197 mmHg peak** is *infant* breastfeeding vacuum — **do not transfer to adults**. VERIFIED as infant data (index): https://iris.polito.it/retrieve/handle/11583/3008808/973083
*Derived implication (DERIVED):* routine measured adult suction (≤ ~90 mmHg) sits **below** the cupping range that reliably bruises skin (§4), yet palatal petechiae still occur — consistent with the case literature's dual mechanism (negative pressure **plus** direct forceful contact/blunt trauma) and with palatal mucosa being thin and non-keratinised over a rich submucosal plexus. A sim should trigger palatal petechiae on *contact-pressure + suction combined*, not suction alone.

#### 1e. Other oral mucosal responses to friction / pressure / suction

- **Healing speed is the measured response.** Paired human wounds: oral wounds **completely resolved by day 6** while equivalent skin wounds were still re-epithelialising. VERIFIED (index): https://pmc.ncbi.nlm.nih.gov:443/articles/PMC6598699/
- 1 mm excisional wounds (animal/comparative data summarised in PLoS One): oral mucosa **100% re-epithelialised at 24 h vs <25% for skin**; oral keratinocytes migrate **2.6× faster**. VERIFIED (index): https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0101480
- Minor mouth wounds generally heal **in ~7 days** without intervention. VERIFIED (index): https://www.emedicinehealth.com/mouth_wounds_and_treatments_in_adults_and_children/article_em.htm
- Friction-specific oral lesions (frictional keratosis, morsicatio) and a **quantified erythema-vs-friction-dose relationship for oral mucosa: NO-DATA** found. No study located measures oral mucosal reddening as a function of friction cycles/pressure — a genuine gap for §5.

---

### 2. STRETCHING BIOMECHANICS

#### 2a. Skin / mucosa stress–strain and moduli

Skin's tensile curve is **three-phase** (VERIFIED, reconstructive-surgery review): (i) very compliant toe — large deformation at low load, collagen crimped/unaligned; (ii) stiffening transition as fibres align; (iii) near-linear steep phase once collagen is aligned, collagen being ~3 orders of magnitude stiffer than elastin. Source: https://d.docksci.com/establishing-tension-free-direct-wound-closure-using-the-viscoelastic-properties_5a959afed64ab2785867ee0d.html (index).

Numbers (ex vivo human back skin, uniaxial, strain rate 0.012 s⁻¹, n=56): **ultimate tensile strength 21.6 ± 8.4 MPa; failure strain 54 ± 17%; initial (toe) slope 1.18 ± 0.88 MPa; linear-region elastic modulus 83.3 ± 34.9 MPa**; strongly anisotropic (Langer-line dependent). VERIFIED (index): https://www.sciencedirect.com/science/article/pii/S1751616111002219
Across all methods, reported skin Young's modulus spans **5 kPa – 140 MPa** — a 4-order-of-magnitude, method/strain-dependent spread; quoting a single "skin modulus" is meaningless without strain region. VERIFIED (index): https://www.researchgate.net/publication/307522356_Mechanical_Behaviour_of_Skin_A_Review

**Vaginal wall (for comparison, §2c detail):** biaxial toe-region modulus 0.0004–8.65 MPa, linear-region 0.15–22.83 MPa; wall thickness ~2.0–2.9 mm. VERIFIED, *full-text read*: https://pmc.ncbi.nlm.nih.gov/articles/PMC12297525/

**In-vivo small-strain anchor — Cutometer suction:** 450–500 mbar (338–375 mmHg) suction for 2–3 s through a 2–4 mm aperture draws skin up **R0 = 0.47–0.52 mm (forearm), 0.20–0.33 mm (face)**, with gross elasticity **R2 = 0.87–0.90** (i.e. ~10–13% of a 3-second deformation has not recovered at measurement end). VERIFIED (index): https://www.nature.com/articles/s41598-026-50459-5_reference.pdf ; https://pmc.ncbi.nlm.nih.gov/articles/PMC7983914/
*Use:* this is the best "poke/prod" calibration — sub-millimetre surface compliance under a firm localised load, recovering ~90% immediately.

Skin layer thicknesses for the sim's layer stack (high-frequency ultrasound, VERIFIED index, https://pmc.ncbi.nlm.nih.gov/articles/PMC9838783/): epidermis ~**0.12–0.13 mm** at cheek/abdomen; dermis **cheek 1.80 mm, abdomen 1.56 mm, back 2.84 mm**. Anterior-abdomen skin (epidermis+dermis) 2.35 mm in a second US series (https://www.iomcworld.com/open-access/evaluation-of-skin-and-subcutaneous-adipose-tissue-thickness-for-optimal-insulin-injection-26531.html).

#### 2b. Accommodation over minutes — creep & stress relaxation, measured

| System | Protocol | Result | Flag / source |
|---|---|---|---|
| Human scalp, in vivo (Mohs wounds 9–41 mm) | Hold at fixed closure displacement | Closure force **−44% at 300 s, −65% at 1800 s**; wound width (creep gain) **−30% at 300 s, −42% at 1800 s**; **relaxation time ≈270 s**; creep threshold force ≈5 N; all wounds <15 N by 600 s | VERIFIED (index) — https://www.researchgate.net/publication/341389393_Preservation_of_hair_density_and_orientation_in_a_large_scalp_defect_of_a_female_patient_using_a_novel_intraoperative_skin_relaxation_device |
| Piglet skin, Sure-Closure device | Cyclic stretch 4 min on / 1 min off ×6 = 30 min | Closing tension **−26.5%** (not undermined), **−34.1%** (undermined) | VERIFIED (index) — https://pure.uva.nl/ws/files/3470906/32248_UBA002000953_10.pdf |
| Human intraoperative expansion (Siegert 1993) | 5-min cycles at 100 mmHg tissue pressure | Volume +~10%/h; **length gain caps at +15–20%** — beyond that the expander displaces sideways rather than stretching skin further | VERIFIED (index) — https://www.unboundmedicine.com/medline/citation/8337274/Clinical_and_experimental_evaluation_of_intermittent_intraoperative_short_term_expansion_ |
| Human perineal body, ex vivo (Moura 2025, via secondary thesis summary) | Hold at 75% strain | Stress **−40% over 900 s** | VERIFIED-as-secondary (index) — https://ruor.uottawa.ca/bitstreams/1b77380c-ca16-46dd-a3df-10fc81388a89/download |

**Simulation-ready viscoelastic law (DERIVED from the scalp + perineal data):** a single-exponential (Standard Linear Solid) with **τ ≈ 270–450 s** captures both: expect roughly **40–45% of initial tension gone by 5 min, 60–65% by 30 min**, at fixed length; equivalently, under fixed load expect **~30% extra length by 5 min, ~42% by 30 min**, asymptoting — short-term mechanical creep does **not** continue indefinitely (Siegert's 15–20% cap). Recovery on unloading is correspondingly incomplete/slow (Cutometer R2 ≈0.87–0.90 after seconds; full recovery timescale after minutes-long stretch: NO-DATA in vivo for skin — flag it).

#### 2c. Vaginal / anal extensibility

**Resting geometry (MRI, undistended):** vaginal length cervix→introitus **62.7 mm (range 40.8–95)**; widths: fornix **41.9 mm**, proximal/cervical-os **32.5 mm**, pelvic flexure **27.8 mm**, introitus **26.2 mm**. VERIFIED (index): https://www.researchgate.net/publication/7297772_Baseline_dimensions_of_the_human_vagina
Second MRI series (n=80): widths 17 ± 5 → 45 ± 12 mm caudal→cranial at five levels; anterior wall length 63 ± 9 mm, posterior wall **98 ± 18 mm**; surface area 72 ± 21 cm². VERIFIED (index): https://pmc.ncbi.nlm.nih.gov/articles/PMC4916004/
*Key shape fact:* the resting canal is a **collapsed, flattened H-section**, not an open cylinder of those widths — the "widths" are wall-to-wall spans of apposed walls. Distension first *unfolds* the canal (near-zero wall strain), then stretches it. A sim needs both phases.

**Failure / large-strain data:**
- Human vaginal strips: **strain at rupture 223 ± 24%**, ultimate tensile stress **244 ± 40 kPa** (figure-caption data from a decellularisation study; modulus figure printed with inconsistent units — use strain/UTS, treat modulus cautiously). VERIFIED-with-caveat (index): https://www.researchgate.net/figure/Mechanical-properties-of-human-native-and-decellularized-DC-vaginal-tissue-A-Force_fig4_374255946
- Perineal body ex vivo: **failure stretch ratio 1.97 (≈ +97%) at ultimate Cauchy stress 224.7 kPa**. VERIFIED-as-secondary — uOttawa thesis summary above.
- **Obstetric levator stretch (the extreme physiological case):** finite-element model from MRI — mean levator stretch ratio **3.55**, peak **4.64** at the pubovisceral enthesis, peak stress ~9 MPa, in a simulated 10-min second stage. VERIFIED (index): https://pmc.ncbi.nlm.nih.gov/articles/PMC3558919/
- Levator hiatus distension *required* for average vaginal delivery: stretch ratio **1.47 from rest (range 0.62–2.76)**, or 1.07 from maximal-Valsalva dimensions — i.e. some women must distend +25%, others +245% from Valsalva. VERIFIED (index): https://www.researchgate.net/publication/26794382_How_much_does_the_levator_hiatus_have_to_stretch_during_childbirth
- These obstetric numbers are **pregnancy-hormone-conditioned tissue at the edge of injury** (levator avulsion/tearing is common at these stretches). Using them as routine canal extensibility would be a category error — flagged here so the sim doesn't.

**Anal canal / rectum (manometry & barostat, VERIFIED index):**
- Functional anal canal length: women **2.3–4.5 cm**, men **2.9–4.8 cm** (HR-ARM norms; one Indian HRAM series gives shorter medians, 1.5 F / 2.5 M cm — definition-dependent, CONTESTED). Resting anal pressure ~**44–111 mmHg** across norm tables (typical medians 88–94); squeeze 51–328 mmHg. https://journals.plos.org/plosone/article/file?id=10.1371/journal.pone.0333188&type=printable ; https://pmc.ncbi.nlm.nih.gov/articles/PMC9274462/
- Rectal balloon-distension sensation (barostat/balloon, ranges vary by unit & method — report as envelope): **first sensation ~10–60 mL, urge ~35–120 mL, maximum tolerated volume ~100–300 mL**; one unit's reference ranges: FS 20–60, urge 35–120, MTV 100–260 mL; rectal compliance reference **11–15 mL/mmHg**. https://d.docksci.com/autonomic-rectal-dysfunction-in-patients-with-multiple-sclerosis-and-bowel-sympt_5af877c4d64ab2afebb5cd2a.html ; https://discovery.ucl.ac.uk/id/eprint/1527109/1/Emmanuel_IUGA-ICS%20Terminology%20female%20Anorectal%20Dysfunction%20(V25).pdf
*Geometry translation (DERIVED):* a 10-cm-long rectal balloon at MTV 200 mL has mean diameter ≈ 50 mm (V=πr²L) — i.e. the rectal ampulla comfortably reaches ~5 cm diameter at pressures of only ~30–37 mmHg, while the anal canal (the actual bottleneck) is a 2.5–4.5 cm long high-pressure sleeve whose resting tone (60–90 mmHg) must be overcome/relaxed (rectoanal inhibitory reflex) rather than simply stretched. **Direct anal-canal diameter-vs-pressure distensibility curves in healthy humans: NO-DATA found** (Fecobionics/balloon data exist for urge volumes ~60–105 mL but not wall strain).

#### 2d. Tissue expanders — the slow-stretch gold standard

- Standard practice: weekly inflations, **~10% of nominal expander volume per week** to complete in ~3 months; expander volumes 50–2000 cm³; expansion typically starts 1–2.5 weeks post-placement. VERIFIED (index): https://d.docksci.com/large-congenital-nevus-scalp-managed-by-tissue-expansion-a-case-report_5a5fabccd64ab28ef714efcc.html (case: 550 mL expander, ~80 mL/week × 1.5 months → 520 mL total)
- Craniofacial series (n=18 reconstructions): mean expansion time **32.1 ± 6.3 days**, total **335.6 ± 156.5 mL**, **5.29 ± 1.5 cycles**, weekly inflation. VERIFIED (index): https://pmc.ncbi.nlm.nih.gov/articles/PMC4555946/
- **Histology of slow stretch (the "biological creep" ledger):** epidermis **thickens slightly** (raised mitotic rate); **dermis thins 30–50%** (worse with faster expansion); **subcutaneous fat thins up to ~50%** and tolerates expansion worst; a vascular fibrous **capsule** of fibroblasts/myofibroblasts forms on the expander surface; muscle thins/atrophies. Epidermal changes normalise within 1–2 years. VERIFIED (index): https://plasticsurgerykey.com/50-tissue-expansion-in-facial-reconstruction/
*Simulation use:* slow-stretch (days–weeks) gains are **growth + thinning**, not elasticity: surface area can roughly double over a month at ~10%/week volume increments while the wall gets *thinner* — the opposite sign from acute stretch, where wall thinning is purely geometric (§3d).

---

### 3. BULGING PHYSICS

#### 3a. Abdominal distension — volume vs girth, measured

| Load | Measured girth / protrusion change | Flag / source |
|---|---|---|
| Colonic gas infusion 24 mL/min × 60 min (=1440 mL infused), healthy | girth **+6 ± 1 mm** | VERIFIED — https://www.researchgate.net/publication/7162667_Impaired_Viscerosomatic_Reflexes_and_Abdominal-Wall_Dystony_Associated_With_Bloating |
| Same load, bloating patients | girth **+11 ± 1 mm**, with *failed* abdominal-wall contraction + paradoxical internal-oblique relaxation | VERIFIED — same |
| Gas retention ~720 mL (blocked outflow) | girth **+14–15 mm** (jejunal and rectal loads similar) | VERIFIED — https://pmc.ncbi.nlm.nih.gov/articles/PMC1773885/ |
| Gas retention 407–558 mL | girth **+6–8 mm** (vs +1 mm control) | VERIFIED — https://www.researchgate.net/publication/11932186_Mechanisms_of_intestinal_gas_retention_in_humans_Impaired_propulsion_versus_obstructed_evacuation |
| Severe bloating episode on CT, functional disorder | volume only **+0.3 ± 0.1 L**, yet anterior-wall protrusion **14 ± 2 mm**, diaphragm descent **12 ± 3 mm** | VERIFIED — https://www.sciencedirect.com/author/35481774600/juan-ramon-b-malagelada (Accarino 2009 abstract) |
| Severe bloating episode on CT, dysmotility | volume **+1.4 ± 0.3 L**, protrusion **23 ± 4 mm** | VERIFIED — same |
| Distension episode, CT+EMG (Barba 2015) | girth **+32 ± 3 mm**, diaphragm descent **12 ± 2 mm**, lung volume +501 ± 93 mL; biofeedback reversed girth by **−25 ± 3 mm** | VERIFIED — https://visualize.jove.com/25500424-abdominothoracic-mechanisms-of-functional-abdominal-distension-and-correction-by-biofeedback |
| Bladder filling to max tolerance (~670–790 mL urine) | girth (plethysmography) **+3.5 ± 1.1 cm controls, +6.4 ± 2.1 cm IBS**; falls 1.9 / 5.3 cm on voiding | VERIFIED — https://research.manchester.ac.uk/en/publications/abdominal-distension-in-health-and-irritable-bowel-syndrome-the-e/ |

**Reading the table (the physics a sim must reproduce):**
1. **Uniform-expansion geometry (DERIVED):** for a cylinder, Δradius = Δgirth / 2π, so +10 mm girth = only **+1.6 mm** mean radius. Measured *anterior protrusion* (14–32 mm) is an order of magnitude larger than uniform expansion predicts — because distension is **focal**: the anterior wall moves out while the diaphragm descends and flanks/back barely move. Model bulge as a localised anterior displacement field, not a scaled-up abdomen.
2. **Wall state dominates:** the same gas load gives +6 mm (healthy, wall contracts) vs +11 mm (patients, wall relaxes paradoxically); a full episode gives +32 mm girth with almost no extra gas in functional patients. **Girth ≈ f(volume × wall-relaxation), with wall relaxation the larger lever** in the clinical range.
3. The bladder-filling row is reflex-amplified (esp. IBS) and plethysmography-measured — treat +3.5 cm at ~700 mL as an **upper envelope**, not a pure-mechanics value (DERIVED caution).

**Ascites (pure fluid loading, the slow end-member):** normal peritoneal fluid 25–50 mL; ultrasound detects ~**100 mL**; grade II (physically detectable, bulging flanks/shifting dullness) ≈ **≥1000 mL**; grade III = tense, grossly distended, **litres**. VERIFIED (index): https://bpgweb.azurewebsites.net/1948-5182/full/v5/i5/251.htm — flank-bulge onset is stated as >500 mL in one clinical source and >1500 mL in another (CONTESTED; use ~1 L as the visible-onset order of magnitude).

#### 3b. Bladder bulge & muscle bulge

**Bladder:** functional capacity **300–400 mL** (Radiopaedia norm), commonly cited up to **400–600 mL**; first urge ~**150 mL**; wall thickness **≤3 mm distended, ≤5 mm near-empty** (ultrasound). VERIFIED (index): https://www.statpearls.com/point-of-care/43410?medium=organic
Geometry (DERIVED, sphere): 100 mL → r = 2.88 cm; 400 mL → r = 4.57 cm; 600 mL → r = 5.23 cm. So filling 100→400 mL moves the dome wall outward **~17 mm** in radius (**+34 mm diameter**) — a suprapubic bulge of centimetre scale, but it sits **behind the pubic bone and under the fat layer (§3e)** until high volumes, which is why only a markedly distended bladder is palpable/visible above the symphysis (it can reach the umbilicus at extreme retention, qualitative anatomy texts). Wall thinning under incompressibility (DERIVED): wall volume constant → thickness ∝ 1/r²; going r 2.88→4.57 cm thins the wall to **~40%** of its low-volume value — consistent in direction with the 5 mm → 3 mm ultrasound cut-offs.

**Muscle bulge under contraction:** ultrasound architectural study (Hodges 2003, 6 muscles, 0–100% MVC): pennation angle, fascicle length and thickness **change markedly up to ~30% MVC and little thereafter**; biceps thickness change reliably detects as little as **4% MVC**. VERIFIED (index): https://pubmed.ncbi.nlm.nih.gov/12766979/
*Simulation law (DERIVED from incompressibility + the 30% saturation):* muscle volume is constant, so CSA ∝ 1/length — a belly shortening 20% must thicken **+25% in area (≈ +12% in diameter)**; most of that visible thickening is already present by ~30% effort, i.e. bulge-vs-effort is a **saturating curve, not linear**. Absolute rest→MVC thickness percentages vary by muscle and were not consistently reported in the sources read — treat the +25%-area-at-20%-shortening figure as DERIVED geometry, not a measurement.

#### 3c. Displacement over a distending canal

Direct imaging of "wall over a canal bulging outward" is best documented by the rectal/vaginal data in §2c plus:
- Vaginal wall thickness **~2.0–2.9 mm** (biaxial-test biopsies, laser-gauge) — the layer that must displace/thin over anything distending the canal. VERIFIED, *full-text read*: https://pmc.ncbi.nlm.nih.gov/articles/PMC12297525/
- Rectal ampulla reaches ~50 mm mean diameter at MTV ~200 mL / ~30 mmHg (DERIVED geometry from VERIFIED barostat volumes, §2c).
- **Tissue displacement *outside* a distending vaginal/anal canal (perineal or abdominal surface movement in mm): NO-DATA.** Perineal ultrasound measures perineal *descent* in prolapse/Valsalva, but no source found maps canal distension → external surface displacement. Flagged as a gap, §5 gives the only defensible route (volume conservation through the measured wall/fat layers).

#### 3d. Laplace's law — wall tension basics

For a thin-walled sphere: **wall tension T = ΔP · R / (2h)** (stress form; T here is wall stress resultant per the bladder-modelling review), valid when h ≪ R. For a cylinder: T = ΔP · R / h (hoop, no factor 2). VERIFIED, *full-text read*: https://pmc.ncbi.nlm.nih.gov/articles/PMC9891477/ (bladder modelled as spherical shell; tension rises with filling while pressure stays near-flat because R rises with T — the classic cystometric plateau).
Worked sim examples (DERIVED):
- Bladder at 400 mL (R 4.57 cm), ΔP 10 cmH₂O (~7.4 mmHg, ~1 kPa), h 3 mm: T = 1000 × 0.0457 / (2 × 0.003) ≈ **7.6 kPa** wall stress — tiny vs tissue UTS (skin ~21 MPa, vagina ~0.24 MPa), which is why physiological pressures never approach rupture; pain/urge limits intervene orders of magnitude earlier.
- Same ΔP in a canal of R 25 mm, h 2.5 mm (cylinder): T = 1000 × 0.025 / 0.0025 = **10 kPa**.
- **Scaling rule for the sim:** at fixed pressure, wall tension grows ∝ R (and ∝ R/h as the wall thins) — big, thin, distended structures are the high-tension ones even at "low" pressures. Conversely the *visible* bulge at fixed volume is governed by the **outer** wall's compliance (§3a), not by Laplace tension in the organ.

#### 3e. Visibility through the wall — fat as the damping layer

Ultrasound fat-thickness norms (VERIFIED index):
- Anterior abdomen subcutaneous fat: mean **15.7 mm, range 1.0–39.3 mm** (n=449, mixed diabetic/control); skin there 2.35 mm. https://www.iomcworld.com/open-access/evaluation-of-skin-and-subcutaneous-adipose-tissue-thickness-for-optimal-insulin-injection-26531.html
- Women ≥50 y: abdominal subcutaneous fat **22.2 ± 7.2 mm** (osteoporosis-risk cut-off 23.5 mm). https://eduvest.greenvest.co.id/index.php/edv/article/download/52208/4691
- Pregnancy cohort: mean **21.2 mm, range 6.9–73.9 mm**. https://www.academia.edu/112104850/Maternal_abdominal_subcutaneous_fat_thickness_as_a_predictor_for_adverse_pregnancy_outcome_a_longitudinal_cohort_study
- Obese hypertensive cohort: SAT 37.1 ± 14.4 mm (women) — the high end. https://www.itmedicalteam.pl/articles/sonographic-quantification-of-abdominal-adipose-tissues-thickness-in-hypertensive-obese-yoruba-tribe-in-lagos-state-nige-106112.html

**Damping model (DERIVED, clearly labelled):** no paper found measures "bulge visibility vs fat thickness" directly (NO-DATA for a measured transfer function). The defensible sim approximation from the numbers above: surface displacement ≈ deep displacement spread over a cone whose width grows with layer thickness (~10–40 mm of skin+fat over the abdomen) — i.e. a **low-pass spatial filter**: a 30-mm-wide deep bulge under 20 mm of fat appears at the surface broader and shallower (order: peak surface amplitude ~½–⅓ of deep amplitude for features narrower than the layer thickness; features much wider than the layer pass through nearly 1:1). This is standard continuum intuition, **not a measured value** — flagged DERIVED/NO-DATA so it is never quoted as physiology.

---

### 4. BRUISING, CLINICAL-GRADE

#### 4a. Petechiae / bruising thresholds — suction & pressure

| Phenomenon | Threshold / dose | Timescale | Flag / source |
|---|---|---|---|
| Capillary closure (positive pressure, blanching/ischemia) | ~**32 mmHg** (Landis) — sustained ≥~1–2 h risks ischemic injury | minutes–hours | VERIFIED-as-textbook (secondary sources only in this run) — https://www.preprints.org/manuscript/202608.0603 |
| Cupping pressures actually used in trials (systematic review, 27 studies) | constant **60–600 mmHg** (domestic studies), **75–750 mmHg** (foreign); durations **6–20 min** | minutes | VERIFIED (index) — https://www.researchgate.net/publication/339594499_Pressure_Levels_in_Cupping_Therapy_A_Systemic_Review |
| Cupping "recommended" range cited in trials | **225–300 mmHg (30–40 kPa)**; one RCT-grade study dropped to 20 kPa (150 mmHg) because 30–40 kPa was painful | 8 min protocol | VERIFIED (index) — https://www.mdpi.com/2227-9032/9/11/1483 |
| Cupping at **−300 mmHg × 5 min** | used experimentally on biceps; suction "causes capillary rupture, leading to extravasation of red blood cells… manifested as petechiae and ecchymosis" | marks persist days | VERIFIED (index) — https://www.researchgate.net/figure/The-change-in-skin-color-after-cupping-Participant-1_fig4_265853070 |
| Strong cupping ~**−800 hPa (≈ −600 mmHg) ≥10 min** | "leaves scars [marks] that disappear after a few weeks" (citing Kim & Lee 2014) | weeks | VERIFIED-as-secondary (index) — same ResearchGate source |
| **Suction blister** (epidermis detaches from dermis — the hard upper end of suction injury) | meta-analysis of 146 experiments, 3418 people: median **−210 mmHg (IQR −200…−300)**, 6 mm aperture → median blistering time **75 min (IQR 48–120)**; other series: 200–400 mmHg, 2–3 h | ~1–3 h | VERIFIED (index) — https://refubium.fu-berlin.de/handle/fub188/12888 ; https://www.medicaljournals.se/acta/content/html/10.2340/00015555-2709 |
| Palatal (mucosal) petechiae from oral suction + contact | occurs at ordinary oral suction (≤ ~90 mmHg measured, §1d) **combined with** forceful contact — no controlled threshold exists | appears ~48 h | VERIFIED mechanism / NO-DATA threshold — §1d sources |
| "Hickey" (neck suction by mouth) dose–response | **NO-DATA.** No measured pressure, duration, or incidence study found. Cupping is the nearest analogue and differs (rigid cup, higher vacuum, no teeth/lip contact mechanics). Any hickey threshold in a sim is DERIVED-from-cupping at best and must be labelled so. | — | NO-DATA |

**Rejected source warning:** several alibaba.com "facial cupping" pages surfaced with precise-sounding capillary thresholds (15–25, 120, 185 mmHg…) that **contradict each other by an order of magnitude** and cite apparently non-existent studies. They were **excluded entirely**; if a threshold cannot be traced to the cupping/blister literature above, do not use it.

*Dose logic for the sim (DERIVED from the table):* petechiae/ecchymosis risk scales with **pressure × time**: ~−250 mmHg needs minutes (cupping marks), ~−210 mmHg needs ~an hour to progress all the way to blistering, and mucosal (palate) injury happens at far lower suction because contact pressure adds to it and the tissue is thinner. A pressure–time product is the honest parameterisation; a single "bruise pressure" is not supported.

#### 4b. Mucosal vs skin bruise evolution

| | Skin ecchymosis | Oral mucosal hemorrhage (palate data) |
|---|---|---|
| Appearance lag | colour evolves over days; may deepen over first 24–48 h as blood diffuses superficially | petechiae picture **arises ~day 2** post-trauma |
| Colour sequence | red → blue/purple → green → yellow → brown → fade (see table below) | erythema/petechiae/purpura, **no green/yellow phase reported** — thin mucosa, fast clearance |
| Total duration | **~14–25 days** (author-dependent) | **<7 days typical; ≤14 days complete remission in 10-case series** |
| Symptoms | tender early | usually **asymptomatic**, often unnoticed by the person |
| Surface deformation | essentially flat (ecchymosis) ± early swelling | flat; "clear centre" disc ~30 mm in index case |

Skin colour timetables — **CONTESTED, shown to convey the spread** (VERIFIED index, forensic review table): Camps (1971): green day 4–5, yellow 7–10, resolution 14–15. Glaister (1973): green 5–7, yellow 8–10, resolution 13–18. Wilson (1977) summary: green 7–12, yellow 13–20, disappearance ~25 days. Modern forensic consensus (same review literature + systematic reviews): **colour cannot date a bruise**; the only robust rule is **yellow ⇒ bruise is >~18 h old**; red/blue/purple can appear at almost any age. Sources: http://www.google.com/url?esrc=s&q=&rct=j&sa=U&url=http://forenspath.blogspot.com/2012/07/patterned-bruises-detected-on-victim.html&ved=2ahUKEwjz-IrU7u2SAxWyxzgGHQCZIcU4ChAWegQICRAC&usg=AOvVaw0SjUpNwAXND0WzNvr_jTmK (index) and https://healtheh.com/blog/age-of-bruise-based-on-color/ (index, secondary).
*Sim instruction:* implement skin-bruise colour as a **stochastic sequence with wide phase windows** (green onset day 4–12, yellow day 7–20, fade day 14–25), never as a deterministic clock; mucosal marks skip the green/yellow phases and run ~2–3× faster overall.

#### 4c. Dental-trauma soft-tissue timelines

- Minor oral soft-tissue wounds/lacerations: heal **~7 days**, excellent outcome even when sutured. VERIFIED (index): https://www.emedicinehealth.com/mouth_wounds_and_treatments_in_adults_and_children/article_em.htm
- Deeper oral soft-tissue injuries: **1–2 weeks** in dental patient-education summaries (lower-grade source, consistent with the above). Index: https://www.dentaltown.com/channel/post/22875/healing-time-for-oral-injuries-heres-what-you-need-to-know
- Swelling course for oral soft-tissue injury: worst in the first **24–48 h** (clinical guidance summary). Index: https://emiliosevp323.northstarcolumn.com/posts/emergency-dentist-santa-clarita-ca-for-bite-injuries-and-soft-tissue-damage-2
- Underlying biology (§1e): oral re-epithelialisation complete by **day 6** for human experimental wounds vs skin still open; hence mucosal *signs* (petechiae, erythema, small hematomas) should be modelled with a **~5–7 day envelope**, skin signs with a **~14–25 day envelope**.

---

### 5. SEXIEST-PRESENTATION PARAMETERS — measured deformation → what a viewer actually sees

Read this section as: *for each effect, the visible surface change, its size in mm/cm, its time course, and its recovery — with the flag that tells you how much to trust it.* "Sexiest" here = maximally visible / most legible presentation that stays inside the measured envelope.

**THROAT / GAG**
- Visible components: soft-palate elevation + pharyngeal constriction + tongue thrust/jaw opening (the reflex's motor pattern, VERIFIED qualitatively in dental reviews, §1b). **Amplitude in mm for any component: NO-DATA** — no motion-capture or imaging quantification of gag displacement was found.
- Presentation parameters that *are* defensible: trigger probability per contact rising by site (uvula/posterior wall > arches > tongue base; single-touch elicitation ~20–30% even at hot sites, §1b); population split ~⅓ non-responders to light stimulation vs ~5% robust non-responders (CONTESTED range, §1b); GSI grade as the *persistence* dial (I = self-controlled in seconds … V = fires with no contact at all). Recovery: reflex itself is seconds; there is no tissue deformation to recover. **Do not invent a "throat bulge" — see palate, below, for the throat-area effect that is actually documented.**

**PALATE (the visible throat-area signature)**
- What shows: a **round, flat, red-purple petechial disc, ~30 mm diameter, often with a clear centre**, on the soft palate; zero surface displacement (submucosal blood, not swelling). VERIFIED (§1d).
- Time course: invisible immediately → **characteristic at ~48 h** → documented at day 3 → **gone <7 days** (outer bound 14). Peak-visibility window for presentation: **days 2–5** (DERIVED from appearance/resolution bounds).
- Dose gate: ordinary suction alone (≤ ~90 mmHg) is below skin-bruising doses; the documented mechanism needs **suction + forceful contact**. Gate the effect on both, or it will fire implausibly often.

**CANALS (vaginal / anal)**
- What shows: first **unfolding** (collapsed H-section opens — large apparent capacity at near-zero wall strain), then true stretch. Resting spans 26 mm (introitus) → 42 mm (fornix); wall 2–3 mm thick. VERIFIED (§2c).
- Stretch envelope for presentation: routine large-strain reference = vaginal strip rupture at **+223% strain** is a *failure* number, not a working range; obstetric levator 3.55× is injury-edge pregnancy tissue. A defensible "extreme but non-injurious" presentation ceiling is **DERIVED**: keep canal wall strain ≤ ~+50–100% (perineal-body failure begins ~+97%), with viscoelastic easing — at fixed distension, wall tension **falls ~40% over 15 min** (perineal relaxation, §2b), so the *same* distension looks progressively less strained: initial wall blanching/tightness fading over minutes is the measured behaviour.
- Rectal side: sensation/volume ladder FS ~20–60 mL → urge 35–120 → MTV 100–300 mL at only ~30 mmHg — the ampulla reaches ~50 mm diameter before "maximum tolerated". VERIFIED/DERIVED (§2c).
- External surface consequence of canal distension: **NO-DATA** (no mm measurement exists) — route it through the §3e layer model and label DERIVED.

**ABDOMEN**
- What shows: **anterior protrusion, not uniform swelling.** Presentation values (all VERIFIED, §3a): mild gas load → **+6–11 mm girth** (protrusion component a few mm); retained ~700 mL gas → **+14–15 mm girth**; full clinical episode → **+14–23 mm anterior protrusion, +32 mm girth**, diaphragm visibly descended 12 mm (upper-abdomen/ribcage geometry changes too: thoracic AP +6 mm).
- Time course: gas-infusion episodes build over **~60 min** and reverse on evacuation; biofeedback (wall re-engagement) reversed girth **−25 mm within a treatment session** — wall tone is a fast (minutes) variable, volume is the slow one.
- Bladder-driven lower-abdominal fullness: dome rises ~17 mm in radius from 100→400 mL (DERIVED) but stays hidden behind pubis/fat until high volume; visible suprapubic bulge = **high-volume/retention regime only**.
- Fat gate: with **10–40 mm** of skin+fat over the abdomen, narrow deep bulges are surface-attenuated (DERIVED low-pass model, §3e); wide, slow distension (ascites ≥ ~1 L, grade II+) reads clearly.

**SKIN (stretch, suction, bruise)**
- Stretch: immediate compliance is sub-mm under localised load (Cutometer 0.2–0.5 mm at ~350 mmHg suction probe) but **centimetre-scale over minutes** under sustained load via creep (+30% accommodated span at 5 min, +42% at 30 min, scalp data) with **force relaxing 44%/65%** on the same clock (τ ≈ 270 s). Presentation: stretch marks of *tension* (blanching, tight shine) should **fade over ~5–30 min at fixed stretch** — that fade is the single most "alive" cue the data supports. VERIFIED (§2b).
- Suction marks: at cupping doses (−225…−300 mmHg, 5–20 min) expect a **disc of petechiae/ecchymosis exactly matching the contact outline**, flat, red-purple, evolving on the skin-bruise clock (fade 14–25 days); at ~−600 mmHg ≥10 min, marks persist **weeks**; blistering (raised, fluid-filled) needs ~−210 mmHg sustained **~75 min** — i.e. raised blister on a minutes timescale is **not** physiological. VERIFIED (§4a).
- Bruise colour: stochastic sequence, green window day 4–12, yellow day 7–20, gone day 14–25; yellow ⇒ >18 h is the only hard rule. CONTESTED/VERIFIED (§4b).
- Positive-pressure blanching: capillary closure ~32 mmHg — any contact pressure above ~4 kPa held on skin blanches it, with reactive redness on release (mechanism VERIFIED-as-textbook; *duration/intensity of post-release flush in oral/skin tissue: NO-DATA quantified*).

---

## Per-Area Deformation Parameter Table (simulation-ready)

| Area | Parameter | Value to use | Time course | Flag | Source (§) |
|---|---|---|---|---|---|
| **Throat** | Gag susceptibility scale | GSI I–V (ordinal; V fires without contact) | reflex: seconds | VERIFIED | §1a |
| Throat | Trigger-site elicitation probability (single light touch) | ~0.20–0.30 at uvula/tonsils/arches/tongue-base (swallowing-reflex proxy) | per contact | VERIFIED (proxy) | §1b |
| Throat | Laryngeal sensory threshold (air pulse) | normal <4 mmHg; mean 2.6 mmHg | — | VERIFIED | §1b |
| Throat | Population non-response to light gag stimulus | 33–37% (light) / ~4–5% (firm, repeated) | — | CONTESTED | §1b |
| Throat | Soft palate length / thickness | 40 mm / 9–10 mm (up to 12.5 hypertrophic) | — | VERIFIED | §1c |
| Throat | Tongue volume | ~90 cm³ (70–90 expected; to 136 in OSA) | — | VERIFIED | §1c |
| Throat | Resting retropalatal gap (AP) | ~6 ± 2 mm | varies with lung volume/posture | VERIFIED | §1c |
| Throat | Mouth opening (interincisal) | mean 47–56 mm by population/sex; normal floor 34 mm | — | VERIFIED | §1c |
| Throat | **External throat/neck surface displacement on distension** | **—** | — | **NO-DATA** | §1c/§5 |
| Throat | Gag motor displacement amplitude (palate elevation etc.) | — | — | **NO-DATA** | §5 |
| **Palate** | Petechial disc diameter | ~30 mm, clear centre, flat (0 mm displacement) | appears ~48 h; resolves <7 d (≤14 d) | VERIFIED | §1d |
| Palate | Oral suction during sucking tasks | −31…−90 mmHg (−4…−12 kPa) | per effort | VERIFIED | §1d |
| Palate | Petechiae dose gate | suction **plus** forceful contact (no threshold number exists) | — | VERIFIED mech. / NO-DATA threshold | §1d/§4a |
| Palate | Mucosal wound resolution | ~6–7 days (small wounds); re-epithelialisation 100% @24 h (1 mm) | days | VERIFIED | §1e |
| **Canals** | Vaginal resting length / widths | 63 mm long; 26 mm introitus → 42 mm fornix; wall 2.0–2.9 mm | — | VERIFIED | §2c |
| Canals | Vaginal biaxial modulus | toe 0.0004–8.65 MPa; linear 0.15–22.83 MPa | — | VERIFIED | §2a |
| Canals | Vaginal rupture strain / UTS (failure only) | +223 ± 24% / 244 ± 40 kPa | — | VERIFIED (caveat) | §2c |
| Canals | Perineal-body failure stretch | ratio 1.97 (+97%) @ 225 kPa | — | VERIFIED (secondary) | §2c |
| Canals | Stress relaxation at fixed distension (perineal) | −40% tension | over 900 s @75% strain | VERIFIED (secondary) | §2b |
| Canals | Levator stretch, delivery (injury-edge, pregnancy) | mean ratio 3.55, peak 4.64 | ~10 min stage | VERIFIED | §2c |
| Canals | Anal canal length / resting pressure | 2.3–4.8 cm / ~60–90 mmHg typical | — | VERIFIED / CONTESTED length | §2c |
| Canals | Rectal volumes FS / urge / MTV | ~20–60 / 35–120 / 100–300 mL | — | VERIFIED (envelope) | §2c |
| Canals | Rectal compliance | 11–15 mL/mmHg | — | VERIFIED | §2c |
| Canals | **External (perineal/abdominal) surface displacement from canal distension** | **— (route via §3e layer model)** | — | **NO-DATA / DERIVED route** | §3c |
| **Abdomen** | Girth vs retained gas | ~+6–8 mm @ ~0.5 L; +14–15 mm @ ~0.72 L; +11 mm @1.44 L infused (patient wall) | builds ~60 min | VERIFIED | §3a |
| Abdomen | Anterior protrusion, clinical episode | 14 ± 2 mm (functional, ΔV +0.3 L) – 23 ± 4 mm (ΔV +1.4 L); girth +32 ± 3 mm | episode: minutes–hours; reversal −25 mm in-session | VERIFIED | §3a |
| Abdomen | Diaphragm descent during episode | 12 ± 2–3 mm | with episode | VERIFIED | §3a |
| Abdomen | Ascites visibility onset | US 100 mL; visible/physical ~1 L; tense = litres | days–weeks | VERIFIED / CONTESTED flank threshold | §3a |
| Abdomen | Bladder capacity / wall | 300–600 mL; wall ≤3 mm full, ≤5 mm empty; dome radius 2.9→4.6 cm (100→400 mL) | filling: hours | VERIFIED / DERIVED radius | §3b |
| Abdomen | Skin+subcut-fat damping layer | skin ~2.3 mm + fat 16 mm mean (range ~1–39; up to ~37 obese, ~74 max pregnancy) | — | VERIFIED | §3e |
| Abdomen | Surface attenuation of narrow deep bulge | peak ~½–⅓ for features < layer thickness; ~1:1 for wide features | — | **DERIVED (no measured transfer function)** | §3e |
| **Skin** | Tensile curve | toe slope ~1.2 MPa → linear modulus ~83 MPa; UTS 21.6 MPa; failure strain 54 ± 17% (back, ex vivo) | — | VERIFIED | §2a |
| Skin | Local suction compliance (Cutometer) | 0.47–0.52 mm lift (forearm), 0.20–0.33 mm (face) @ ~350 mmHg, 2–3 s; recovery R2 0.87–0.90 | seconds | VERIFIED | §2a |
| Skin | Creep / stress relaxation (scalp, in vivo) | force −44% @300 s, −65% @1800 s; τ ≈ 270 s; accommodated span +30% @5 min, +42% @30 min | minutes | VERIFIED | §2b |
| Skin | Intraop stretch ceiling (mechanical creep) | length +15–20% max, then no further gain | ~1 h | VERIFIED | §2b |
| Skin | Slow expansion (biological creep) | +10% expander volume/week; ~1 month to ~double area; dermis −30–50% thickness, fat −50% | weeks | VERIFIED | §2d |
| Skin | Capillary closure (blanching) | ~32 mmHg positive pressure | ischemia risk ≥1–2 h sustained | VERIFIED (textbook) | §4a |
| Skin | Suction ecchymosis dose (cupping analogue) | −225…−300 mmHg × 5–20 min → petechiae/ecchymosis disc | marks: days–weeks | VERIFIED | §4a |
| Skin | Suction blister dose | median −210 mmHg × ~75 min (IQR 48–120) | 1–3 h | VERIFIED | §4a |
| Skin | Bruise colour clock | green d4–12, yellow d7–20, fade d14–25; yellow ⇒ >18 h | days | CONTESTED windows / VERIFIED rule | §4b |
| Skin | **"Hickey" pressure/duration threshold** | **— (use cupping row as labelled analogue only)** | — | **NO-DATA** | §4a |
| All hollow organs | Laplace wall stress | sphere T = ΔP·R/(2h); cylinder T = ΔP·R/h | — | VERIFIED law / DERIVED examples | §3d |

---

## Could not verify / Honest Gaps

1. **External throat bulge — NO-DATA.** No imaging, motion-capture, or surface-measurement study of neck/throat surface displacement during pharyngeal distension (sexual, endoscopic, or bolus) was found anywhere in the dental, ENT, anaesthesia, or dysphagia literature searched. The pharynx is deep to mandible, tongue mass (~90 cm³, incompressible) and cervical fascia; any visible external effect in a sim is an artistic DERIVED guess and must not be cited as physiology.
2. **Gag amplitude — NO-DATA.** Gag is scored ordinally (GSI/GPI) or by reflex presence; soft-palate elevation / constrictor displacement during gag has no published mm values.
3. **Adult maximal oral vacuum — NO-DATA.** Only task-level suction (straws, −31…−90 mmHg) is measured in adults. The −197 mmHg figure is infant data and was explicitly not transferred.
4. **Palatal petechiae threshold — NO-DATA.** Mechanism (suction + forceful contact → submucosal vessel rupture) is documented across 50 years of case reports, but no controlled pressure/duration threshold exists; incidence is also unknown ("probably frequent… rarely reported", Veraldi 2025).
5. **Hickey dose–response — NO-DATA.** Zero measured studies found. Cupping data is an analogue with different mechanics.
6. **Oral mucosal friction→erythema dose — NO-DATA.** No friction-cycle/pressure erythema curve for oral mucosa was found.
7. **Fat-layer bulge transfer function — NO-DATA (measured).** Fat/skin thicknesses are well normed; how much a deep bulge is attenuated at the surface is not directly measured — §3e's low-pass rule is DERIVED engineering intuition.
8. **Canal→external-surface displacement — NO-DATA.** No study maps vaginal/anal distension to perineal/abdominal surface movement in mm.
9. **Skin recovery after minutes-long stretch — partial.** Cutometer recovery is seconds-scale (R2 0.87–0.90); full recovery time after a 30-min stretch in vivo was not found.
10. **Conflicts left standing (not resolved):** gag-absence prevalence 4% vs 37% (stimulus intensity); ascites flank-bulge onset 500 vs 1500 mL; anal canal length norms (definition-dependent); bruise colour timetables (forensic consensus: colour cannot date a bruise); minimum pharyngeal CSA 59 vs 450 mm² (imaging technique); vaginal modulus spread over 4 orders of magnitude across studies/methods.
11. **Source-quality exclusions:** alibaba.com cupping/dermaroller SEO pages were rejected (mutually contradictory, apparently fabricated citations). One vaginal-modulus figure (ResearchGate figure caption) has internally inconsistent units — strain/UTS retained, modulus dropped. The perineal relaxation/failure numbers reach this report via a thesis's literature summary of Moura et al. 2025, not the primary paper — flagged VERIFIED-as-secondary wherever used.
12. **Scope note:** everything on canal extensibility at the top of the range comes from obstetric (pregnancy-conditioned, injury-edge) or ex-vivo failure testing. There is **no** published in-vivo distension-vs-diameter curve for the vaginal or anal canal in a sexual/arousal context; arousal-state dimensions ("tenting" etc.) are described qualitatively in textbooks without the mm-level data this mission asked for — NO-DATA at simulation grade.

---

## Sources
All read 2026-11-08 (CST). "Full-text read" = opened and read in this run; others are search-index text of the same papers (abstracts/tables), which is how they are flagged in-line.

**Throat / dental / palate**
- Dickinson & Fiske GSI/GPI tables — https://www.jsaapd.com/abstractArticleContentBrowse/JSAAPD/22508/JPJ/fullText ; https://www.nature.com/articles/bdjteam201759.pdf?error=cookies_not_supported&code=2e9bf14c-bf29-4f6b-8d6b-a1c47181cc90
- Trigger zones / gag review — https://ijdsir.com/uploads/pdf/16039778642515.pdf ; https://www.researchgate.net/publication/326199254_Etiology_and_Management_of_Gag_Reflex_in_the_Prosthodontic_Clinic_A_Review
- Swallowing-reflex site sensitivity (n=65) — https://www.scielo.br/j/pfono/a/NvGGsbg99PCQ34krhv4LmDz/?format=pdf&lang=en
- Gag absence: Lancet 1995 — https://www.thelancet.com/journals/lancet/article/PIIS0140-6736(95)90584-7/abstract ; CHEST — https://journal.chestnet.org/article/S0012-3692(16)38136-3/fulltext ; Hughes & Wiles — https://www.researchgate.net/publication/14525919_Palatal_and_pharyngeal_reflexes_in_health_and_in_motor_neuron_disease
- FEESST / LAR thresholds — https://pmc.ncbi.nlm.nih.gov/articles/PMC4171040/
- Mouth opening norms — https://pubmed.ncbi.nlm.nih.gov/9043002/ ; https://www.santetropicale.com/club/pdf/ost70/70_05.pdf ; https://journals.mu-varna.bg/index.php/ssmd/article/download/1228/1235
- Tongue / soft palate / pharynx MRI — https://onlinelibrary.wiley.com/doi/10.1016/j.wjorl.2017.05.002 ; https://link.springer.com/article/10.1007/s11695-025-08352-z ; https://www.academia.edu/16777792/Pharyngeal_shape_and_dimensions_in_healthy_subjects_snorers_and_patients_with_obstructive_sleep_apnoea ; https://www.academia.edu/32408572/The_upper_airway_in_sleep_physiology_of_the_pharynx ; https://biologyinsights.com/how-big-is-your-throat-average-size-and-anatomy/
- Palatal petechiae — **full-text read:** https://pmc.ncbi.nlm.nih.gov/articles/PMC11730440/ ; https://pubmed.ncbi.nlm.nih.gov/40444902/ ; https://pdfs.semanticscholar.org/1ee3/f3d3a3b1bd769440e5fcf931dceb68906ec8.pdf
- Intraoral suction pressures — https://mdpi-res.com/d_attachment/ijom/ijom-39-00004/article_deploy/ijom-39-00004.pdf?version=1738736759 ; infant vacuum (not transferred) — https://iris.polito.it/retrieve/handle/11583/3008808/973083
- Oral healing — https://pmc.ncbi.nlm.nih.gov:443/articles/PMC6598699/ ; https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0101480 ; https://www.emedicinehealth.com/mouth_wounds_and_treatments_in_adults_and_children/article_em.htm

**Stretching**
- Skin curve / creep review — https://d.docksci.com/establishing-tension-free-direct-wound-closure-using-the-viscoelastic-properties_5a959afed64ab2785867ee0d.html
- Skin tensile data — https://www.sciencedirect.com/science/article/pii/S1751616111002219 ; modulus review — https://www.researchgate.net/publication/307522356_Mechanical_Behaviour_of_Skin_A_Review
- Scalp stress relaxation in vivo — https://www.researchgate.net/publication/341389393_Preservation_of_hair_density_and_orientation_in_a_large_scalp_defect_of_a_female_patient_using_a_novel_intraoperative_skin_relaxation_device
- Intraoperative expansion / skin stretching — https://www.unboundmedicine.com/medline/citation/8337274/Clinical_and_experimental_evaluation_of_intermittent_intraoperative_short_term_expansion_ ; https://pure.uva.nl/ws/files/3470906/32248_UBA002000953_10.pdf
- Vaginal biomechanics — **full-text read:** https://pmc.ncbi.nlm.nih.gov/articles/PMC12297525/ ; https://www.researchgate.net/figure/Mechanical-properties-of-human-native-and-decellularized-DC-vaginal-tissue-A-Force_fig4_374255946
- Vaginal dimensions MRI — https://www.researchgate.net/publication/7297772_Baseline_dimensions_of_the_human_vagina ; https://pmc.ncbi.nlm.nih.gov/articles/PMC4916004/
- Obstetric stretch — https://pmc.ncbi.nlm.nih.gov/articles/PMC3558919/ ; https://www.researchgate.net/publication/26794382_How_much_does_the_levator_hiatus_have_to_stretch_during_childbirth ; perineal data via https://ruor.uottawa.ca/bitstreams/1b77380c-ca16-46dd-a3df-10fc81388a89/download
- Anorectal norms — https://pmc.ncbi.nlm.nih.gov/articles/PMC9274462/ ; https://journals.plos.org/plosone/article/file?id=10.1371/journal.pone.0333188&type=printable ; https://d.docksci.com/autonomic-rectal-dysfunction-in-patients-with-multiple-sclerosis-and-bowel-sympt_5af877c4d64ab2afebb5cd2a.html ; https://discovery.ucl.ac.uk/id/eprint/1527109/1/Emmanuel_IUGA-ICS%20Terminology%20female%20Anorectal%20Dysfunction%20(V25).pdf
- Tissue expansion — https://d.docksci.com/large-congenital-nevus-scalp-managed-by-tissue-expansion-a-case-report_5a5fabccd64ab28ef714efcc.html ; https://pmc.ncbi.nlm.nih.gov/articles/PMC4555946/ ; https://plasticsurgerykey.com/50-tissue-expansion-in-facial-reconstruction/
- Cutometer — https://www.nature.com/articles/s41598-026-50459-5_reference.pdf ; https://pmc.ncbi.nlm.nih.gov/articles/PMC7983914/

**Bulging**
- Gas / girth — https://www.researchgate.net/publication/7162667_Impaired_Viscerosomatic_Reflexes_and_Abdominal-Wall_Dystony_Associated_With_Bloating ; https://pmc.ncbi.nlm.nih.gov/articles/PMC1773885/ ; https://www.researchgate.net/publication/11932186_Mechanisms_of_intestinal_gas_retention_in_humans_Impaired_propulsion_versus_obstructed_evacuation
- CT distension episodes — https://www.sciencedirect.com/author/35481774600/juan-ramon-b-malagelada ; https://visualize.jove.com/25500424-abdominothoracic-mechanisms-of-functional-abdominal-distension-and-correction-by-biofeedback ; review table — https://pmc.ncbi.nlm.nih.gov:443/articles/PMC12239933/
- Bladder filling & girth — https://research.manchester.ac.uk/en/publications/abdominal-distension-in-health-and-irritable-bowel-syndrome-the-e/
- Ascites grades — https://bpgweb.azurewebsites.net/1948-5182/full/v5/i5/251.htm
- Bladder norms / Laplace — https://www.statpearls.com/point-of-care/43410?medium=organic ; **full-text read:** https://pmc.ncbi.nlm.nih.gov/articles/PMC9891477/
- Muscle architecture vs MVC — https://pubmed.ncbi.nlm.nih.gov/12766979/
- Fat / skin thickness — https://www.iomcworld.com/open-access/evaluation-of-skin-and-subcutaneous-adipose-tissue-thickness-for-optimal-insulin-injection-26531.html ; https://eduvest.greenvest.co.id/index.php/edv/article/download/52208/4691 ; https://www.academia.edu/112104850/Maternal_abdominal_subcutaneous_fat_thickness_as_a_predictor_for_adverse_pregnancy_outcome_a_longitudinal_cohort_study ; https://pmc.ncbi.nlm.nih.gov/articles/PMC9838783/

**Bruising**
- Cupping pressures review — https://www.researchgate.net/publication/339594499_Pressure_Levels_in_Cupping_Therapy_A_Systemic_Review ; https://www.mdpi.com/2227-9032/9/11/1483 ; https://www.researchgate.net/figure/The-change-in-skin-color-after-cupping-Participant-1_fig4_265853070
- Suction blister meta-analysis — https://refubium.fu-berlin.de/handle/fub188/12888 ; https://www.medicaljournals.se/acta/content/html/10.2340/00015555-2709
- Capillary closing pressure (textbook value, secondary) — https://www.preprints.org/manuscript/202608.0603
- Bruise colour — http://www.google.com/url?esrc=s&q=&rct=j&sa=U&url=http://forenspath.blogspot.com/2012/07/patterned-bruises-detected-on-victim.html&ved=2ahUKEwjz-IrU7u2SAxWyxzgGHQCZIcU4ChAWegQICRAC&usg=AOvVaw0SjUpNwAXND0WzNvr_jTmK ; https://healtheh.com/blog/age-of-bruise-based-on-color/
- Dental soft-tissue healing — https://www.dentaltown.com/channel/post/22875/healing-time-for-oral-injuries-heres-what-you-need-to-know

*No page encountered in this research attempted to redirect the mission; the only content-quality incident was the rejected SEO source set noted in §4a and gap 11. Working notes with per-source extracts: `notes/consolidated-sources.md`.*
