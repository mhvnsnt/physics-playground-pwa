# Gagging & Vomiting — biomechanics and physiology

**Status:** RESEARCH LANDED 2026-11-09. Every value below comes
from the deep-research report
`research_notes/gagging-vomiting-biomechanics-20261109-0510/
report.md` (cited below as **GAG-RESEARCH** with report section
numbers), landed under the owner's order of 2026-11-08 23:12 CST:
put the gag/vomit science in the repo, log it, wire it up — and
present it two ways, realistic and porn-staged, with the real
science vs the staging explained.

**Labelling convention (binding, inherited from the research):**

- **VERIFIED** — measured in a cited source.
- **DERIVED** — arithmetic from verified inputs; the inputs and the
  working are shown. A derived value is not a measurement.
- **CONVENTION** (staged) — porn/staging practice. No peer-reviewed
  source quantifying these conventions was found; they are recorded
  as production parameter choices, never as physiology.
- **NO DATA** — the literature was searched and the value does not
  exist. Gaps stay gaps (§12).

No label in this document may be upgraded downstream. A consumer
that needs a number the literature does not have uses a labelled
DERIVED estimate or a labelled CONVENTION parameter — never a
silent invention (ARCHITECTURE.md Foundation rule).

## Boundary (hard, read first)

Same boundary as BIOLOGY-SYSTEM.md: the parameters here drive
**simulation design** for fictional characters. Per-character values
live in `biology-profile/v1` (§2.4 of BIOLOGY-SYSTEM.md) and are
fictional game attributes, never facts about any real person. §9
records injury thresholds as **limits data** — the values at which
the real system fails — not as targets and not as advice.

No FLAME/SMPL-family data or code is used anywhere in this system.

---

## 1. The emetic sequence — phases, and the phase rule

Three phases (VERIFIED — GAG-RESEARCH §3; Makison Booth 2014 and
standard texts):

1. **Prodrome / nausea.** The proximal stomach relaxes and is
   pulled up toward the thorax as the oesophagus shortens. A single
   **retrograde giant contraction (RGC)** starts in the jejunum and
   propagates toward the stomach at **8–10 cm/s**, propelling
   duodenal contents into the stomach *before* retching — this is
   why later vomits can be bilious. Autonomic signature: **pallor +
   cold sweat + hypersalivation + tachycardia** (§7).
2. **Retching.** Rhythmic bursts: glottis **closed**, diaphragm +
   external intercostals + abdominal muscles contract together,
   producing large negative intrathoracic and positive
   intra-abdominal pressure spikes — with **no expulsion**.
3. **Expulsion.** External intercostals and the crural
   (periesophageal) diaphragm relax while abdominal muscles and the
   costal diaphragm contract violently → positive pressure in both
   abdomen and thorax → contents driven out; soft palate raised
   (nasopharynx sealed), glottis closed (airway protected), LES and
   UES open. Afterwards antegrade peristalsis clears residue and
   the stomach drops back into the abdomen.

**The phase rule (binding on every animation/emitter built on
this): retching expels nothing.** Expulsion is a discrete event
that follows retches. Any build in which fluid leaves the mouth
during retch frames is physiologically wrong, whatever it looks
like (GAG-RESEARCH §7.2).

## 2. Pressures — the one direct human dataset

Iqbal et al., *Surg Endosc* 2008;22:2571–5: n=10 healthy
volunteers, transnasal gastric + bladder manometry, 40 vomiting
and 46 retching episodes (VERIFIED — GAG-RESEARCH §3):

| Activity | Intragastric mean | Intragastric max | kPa (mean/max) | cmH₂O (mean/max) |
|---|---|---|---|---|
| Retching | **69 mmHg** | **281 mmHg** | 9.2 / 37.5 | 94 / 382 |
| Vomiting | **82 mmHg** | **290 mmHg** | 10.9 / 38.7 | 111 / 394 |
| Coughing (comparison) | 35 mmHg | 233 mmHg | 4.7 / 31.1 | 48 / 317 |

Intragastric ≈ intravesical throughout — these are true
intra-abdominal pressures.

**Reading discipline (binding):** the *mean* event is ~70–80 mmHg;
290 mmHg is the single highest spike in the dataset, not the
typical event. Older secondary reporting (Atkinson) gives vomiting
at 120–160 mmHg, peak 200 mmHg — same order, different protocol.
The disagreement is recorded, not averaged away (GAG-RESEARCH §3).

## 3. The gag reflex

**Arc (VERIFIED — GAG-RESEARCH §1; StatPearls, *Physiology, Gag
Reflex*).** Stimulus at posterior pharyngeal wall, tonsillar
pillars or base of tongue → afferent **CN IX** → nucleus tractus
solitarius → nucleus ambiguus → efferent **CN X** → bilateral
posterior pharyngeal contraction. Exception: soft-palate stimulus
uses **CN V** as its sensory limb.

**Trigger parameters (VERIFIED, with a major NO DATA).**

- Recognised trigger zones: palatoglossal arch, palatopharyngeal
  arch, posterior third of tongue, palate, uvula, posterior
  pharyngeal wall. Site dominates: posterior-pharynx stimulation
  elicits gagging more reliably than posterior-tongue stimulation
  (104 medical students, cited in StatPearls).
- The only quantitative threshold method found measures **depth,
  not pressure**: Park et al. 2020 (n=30) expressed threshold as
  insertion depth / palatal length; it correlated with hard-palate
  tactile sensitivity and psychological profile scores.
- **NO DATA:** no study parametrises gag triggering by contact
  pressure, contact area, or object diameter. Any pressure-mapped
  trigger in a simulation is an artistic mapping onto the
  depth/site rule — labelled as such wherever used.

**Baseline variability (VERIFIED).** Gag **absent in 37%** of 140
healthy subjects (Davies et al., *Lancet* 1995;345:487–8) while
pharyngeal *sensation* was absent in only 1%. This is the measured
anchor under `gag_reflex_class` in BIOLOGY-SYSTEM.md §2.4.

**Escalation.** A single gag is a brief pharyngeal contraction
plus soft-palate elevation. Sustained/repeated posterior
stimulation recruits the §1 programme. Retching is not "a bigger
gag" — it is a different, brainstem-patterned motor programme that
pharyngeal stimulation can trigger. Gagging can occur with no
retching; vomiting can occur with no gag (chemical/vestibular
emesis) (GAG-RESEARCH §1).

**Habituation / suppression (VERIFIED qualitatively; no
trial-grade dose).**

- Sword swallowing is the best-documented extreme (Witcombe &
  Meyer, *BMJ* 2006;333:1285–7, n=46): mastery "for most required
  daily practice over months or years"; the reflex "is
  desensitised" progressively. The performer must align with the
  UES in **neck hyperextension**, voluntarily relax pharynx/
  oesophagus including cricopharyngeus fibres "not usually under
  voluntary control" — one swallower could voluntarily **reduce
  UES resting pressure by 10–20 mmHg** — and control retching
  while the blade passes to the cardia, **~40 cm from the teeth**.
- Dental desensitisation: Cochrane (Eachempati et al. 2019) found
  only 4 trials / 328 participants, all P6 acupoint interventions,
  all very-low-certainty; **no RCT of behavioural desensitisation
  met inclusion**. There is no trial-derived dose (sessions ×
  minutes → % suppression) to copy. `gag_adaptation_rate`
  (BIOLOGY-SYSTEM.md §2.4) therefore stays a class-bounded design
  parameter fitted to qualitative literature.

## 4. Volumes

- **0.4–1.35 L per induced episode** (VERIFIED — Saetta & Quinton
  1991, ipecac-induced emesis, n=13; the range adopted by the
  Vomiting Larry team, who standardised on 1 L — GAG-RESEARCH §3).
- **Ceiling logic (VERIFIED inputs):** the range fits gastric
  capacity — empty stomach ~50 mL, comfortable post-meal volume
  ~1–1.5 L. There is no reservoir for repeated litre-scale events.
- **Declining-series rule (binding):** volume **must fall steeply
  across repeated events**. Later events are gastric juice
  (secretion ~1.5 L/**day**, lumen pH **1–3**), saliva, mucus and
  RGC-delivered duodenal/bile content — unless fluid is ingested
  between events. Equal large volumes on event 5+ is CONVENTION
  (§11).

## 5. Stream velocity and range — never measured

- **Exit velocity / flow rate: NO DATA.** Makison Booth (2014),
  building a projectile-vomiting simulator for norovirus infection
  control, states verbatim that after searching, "evidence relating
  to the velocity or flow rate of emitted fluid during vomiting
  was not found."
- **Range:** the only human bulk-travel datum found is a **single
  clinical case: bulk travelled 1.2 m** (Brimacombe & Keller 2006,
  during laryngeal-mask testing). The Vomiting Larry simulator's
  droplets reaching >3 m forward / 2.6 m lateral are a *machine's
  splash/droplet spread* — never quote them as human stream range.
  Popular-web figures (e.g. "42 mph") have no source in the
  literature and are treated as fabricated (GAG-RESEARCH §3).
- **"Projectile" is a clinical sign, not a velocity class**
  (VERIFIED): forceful vomiting, classically *without* preceding
  nausea in raised intracranial pressure, and in pyloric/gastric-
  outlet obstruction. The mechanism is a full, pressurised stomach
  emptying through a finally-yielding outlet — high volume under
  pressure, not a different muscle.
- **DERIVED production estimate (labelled, working shown):** a
  roughly horizontal stream whose bulk lands 1.2 m from a standing
  mouth: fall time from head height 1.4–1.6 m is √(2h/g) ≈
  0.53–0.57 s → **v ≈ 2.1–2.3 m/s**; from 1.0 m head height,
  ≈ 2.7 m/s. **Use 2–3 m/s initial velocity.** Continuity check:
  through a ~2 cm stream (§6 oesophageal diameter, area ≈
  3.1 cm²) at 2.2 m/s, flow ≈ **0.69 L/s**, emptying the verified
  0.4–1.35 L in **~0.6–2.0 s per event** — a short, decaying
  pulse, not a sustained jet (GAG-RESEARCH §7.3).

## 6. Throat distension and the "throat bulge" — evidence status

**Measured dimensions (VERIFIED — GAG-RESEARCH §2):**

| Structure | Value |
|---|---|
| Pharynx length | 12–14 cm |
| Pharynx width, widest (nasopharynx) | ~3.5 cm |
| Pharynx width at pharyngo-oesophageal junction | **1.5 cm — narrowest point** |
| Teeth → pharyngo-oesophageal junction | ~15 cm; walls **in contact** except during swallowing |
| UES high-pressure zone | 3–4 cm long; cricopharyngeus ~1 cm wide |
| UES resting pressure | 30–200 mmHg (side-hole) / 30–110 mmHg (sleeve); lateral ≈ 33% of AP |
| **UES opening, max AP diameter in a swallow** | **0.9–1.5 cm**, increasing with bolus volume (Kahrilas et al. 1988, videofluoroscopy + manometry, n=8) |
| UES movement on opening | Lifted **2.0–2.5 cm** orad; suprahyoid stretch moves it **~2.5 cm up / 0.75 cm forward** |
| Oesophageal body, distended diameter (FLIP) | Median ~20.2 mm distal, ~21.1 mm proximal |
| EGJ diameter, normal (FLIP) | ≥16 mm (Dallas consensus); >18 mm in healthy volunteers |

**Anatomy bound.** At rest the pharynx/UES segment is collapsed
(walls apposed), backed posteriorly by the cervical spine, with
the rigid larynx/trachea anteriorly. Distension is therefore
(a) *limited* — the sphincter segment normally opens to ~1–1.5 cm
AP, the tube below to ~2 cm; anything wider is forced stretch
against cricoid cartilage and spine, which is precisely where
sword-swallowers' and endoscopists' perforations occur (§9); and
(b) *deep* — the distensible hypopharynx sits behind the larynx,
so internal diameter change is damped by larynx, strap muscles,
fascia and skin before it reaches the surface.

**Evidence status of the porn bulge (binding summary):**

- **NO imaging study of the porn bulge exists.** No endoscopy,
  fluoroscopy, ultrasound or external-measurement study of deep
  oral penetration, and no measurement of external neck
  deformation during any pharyngeal distension, was found
  (GAG-RESEARCH §2). Videofluoroscopy of swallowing measures
  centimetre-scale, transient openings. Barium radiographs of
  sword swallowers show the blade *straightening* the oesophagus
  and a pharynx "filled with air" in one performer; **no
  radiograph in that literature is described as showing an
  external neck silhouette bulge**, and the technique requires
  hyperextension that *flattens* the front of the neck.
- **Real component (VERIFIED motions + DERIVED surface bound):**
  transient anterior displacement of the larynx/hyoid complex —
  the UES complex itself moves **≤2.5 cm up / 0.75 cm forward**
  when it opens (VERIFIED) — plus skin stretch over a filled
  hypopharynx. Surface movement must be *less* than the internal
  diameter change (Δ ≈ 0.5–1 cm at the lumen, damped through
  larynx/fascia/skin), so the external effect is a
  **sub-centimetre, diffuse fullness** plus larynx displacement
  (DERIVED ceiling — GAG-RESEARCH §7.1).
- **Not anatomically available:** a discrete, object-shaped,
  object-diameter protrusion travelling down the front of the
  neck. The lumen actually occupied is ~1.5–2 cm, posterior to
  the larynx, capped by cartilage and vertebrae.
- **Staging component (CONVENTION, unquantified):** thin necks /
  low body fat (performer selection), neck hyperextension, camera
  angle from below/side maximising the larynx silhouette, close
  focal lengths, an object held at the *entrance* (oropharynx,
  where tissue is superficial) rather than past the UES, and
  editing. **No percentage split between "real" and "staged" is
  supportable** — any document or build note stating one has
  invented it.

## 7. Mess physiology — production caps

All rates VERIFIED; session totals DERIVED by time multiplication
(GAG-RESEARCH §4). The headline: most fluids are volumetrically
*small* — visibility comes from **pooling and non-swallowing**, not
production.

| Fluid / sign | Verified rate / fact | Session implication (DERIVED) |
|---|---|---|
| Saliva, resting | 0.3–0.4 mL/min whole saliva | — |
| Saliva, stimulated | **1.5–2.0 mL/min** (reviews range 1–3); 0.5–1.5 L/day total | At maximum stimulation, **~20 mL per 10 min** (~45–60 mL per 30 min) — mouthful-scale, not litres |
| Why saliva *looks* copious | Nausea hypersalivation is protective (dilutes/buffers acid); during gagging the subject **does not swallow**, and normally-invisible swallowed saliva (~500–1500 mL/day) instead pools, strings (mucin) and spills. Swallowing saliva can itself provoke retching, reinforcing non-swallowing | Model *pooling + drool strings*, not an increased tap beyond ~2 mL/min |
| Tears | Basal **~1.2 µL/min**; reflex tearing **up to ~100× basal**; ocular surface holds only **~8 µL** | Even at ~120 µL/min, 10 min ≈ **~1 mL total** — but because capacity is 8 µL, **overflow (streaming down the cheek) starts within seconds**. Tiny volume, high visibility. Gagging/vomiting are listed reflex-tearing triggers |
| Nasal mucus | Baseline **1–2 L/day** (≈0.7–1.4 mL/min), almost all normally swallowed unseen; plus tear drainage via the nasolacrimal duct | **NO DATA** for a gagging-specific rhinorrhoea rate — do not assign one beyond background rate + tear drainage, made visible by non-swallowing / head position |
| Skin colour | Classic prodrome = **pallor + cold sweating** (peripheral vasoconstriction), with salivation and tachycardia. Cyclic-vomiting cohorts: pallor 91%, lethargy 93%, excessive salivation 27% | **Flushing is NOT the verified default.** Redness during a retch is transient Valsalva-type venous congestion *locked to the strain itself*, resolving between retches, with pallor in the nausea intervals. Sustained beet-red throughout = CONVENTION |
| Eye redness | Diffuse redness from venous pressure + tearing is transient; the documented extreme is **subconjunctival haemorrhage** — a sharply demarcated red patch from a ruptured conjunctival vessel after violent vomiting/Valsalva, painless, resolving in **1–2 weeks** | A *patch* that persists after the scene = haemorrhage, with story-time persistence of 1–2 weeks; uniform permanent redness = CONVENTION |
| Sweat | Cold sweating is part of the prodrome; **no volume rate found (NO DATA)** | Forehead / upper-lip sheen, not dripping exertion sweat, unless the session is also physically strenuous |
| Stomach acid exposure | Vomitus pH follows gastric contents, pH **1–3**; repeated exposure is the bulimia-model injury (dental erosion, oesophagitis, sore throat). Sword swallowers: **19/46 reported sore throats**, mainly while learning or performing too frequently | Burning, hoarseness and escalating soreness *across* a session are realistic; a subject getting *more* comfortable with repeated full vomiting in one session is not the documented direction |

## 8. The gagging face — FACS

System: Ekman & Friesen Facial Action Coding System; each AU is
one muscle action, intensity-scored (VERIFIED — GAG-RESEARCH §6;
Rozin, Lowery & Ebert 1994; Cambridge review, *Evolutionary Human
Sciences* 2022).

| AU | Name / muscle | Role |
|---|---|---|
| AU4 | Brow lowerer | Prototypical disgust set (AU4+AU9+AU10+AU19+AU26); also pain/effort |
| **AU9** | **Nose wrinkler** (levator labii superioris alaeque nasi) | Specifically tied to irritating/offensive smells and bad tastes |
| **AU10** | **Upper lip raiser** (levator labii superioris) | **The strongest single encoder of disgust** (Kunz et al. 2013) |
| AU15 | Lip corner depressor | Darwin's disgust set |
| AU17 | Chin raiser | Ekman & Friesen's core disgust trio = **AU9 + AU10 + AU17** |
| **AU19** | **Tongue protrusion** (AU19/AD19 by manual version) | With gape, the core/food disgust + oral-irritation response — the expulsion configuration |
| AU25 | Lips part | Precursor/opening component |
| **AU26** | **Jaw drop / gape** | With AU19 defines the *open* disgust face vs the *closed* (AU9 + closed mouth) face |
| AU27 | Mouth stretch | Maximal opening — beyond AU26; appropriate **only at expulsion peak**, not as a resting gag expression |
| AU6+AU7 | Cheek raiser / lid tightener | Eye squeeze; part of the pain face (Prkachin–Solomon PSPI = AU4, AU6/7, AU9, AU10 — a hard retch legitimately reads partly as *pain/effort*, not pure disgust) |
| AU43 | Eyes closed | Brief, at retch peak |

**Face-sequence rule (binding):** a *pre-expulsion gag* is
predominantly the **closed** configuration — AU9+AU10 (+AU17,
AU4), mouth shut or AU25 just starting, tongue not yet protruded.
The **open** configuration (AU25+AU26+AU19, tongue out) belongs to
oral expulsion / imminent expulsion. AU27 appears only at the
expulsion peak. Sustained maximal AU27 + tongue fully out +
AU9/10 held at ceiling for minutes, with eyes forced wide (which
fights AU6/7/43), is CONVENTION, not an expression any face holds.

## 9. Risk limits — as data

Limits data: the values at which the real system fails
(GAG-RESEARCH §5). Recorded because a simulation that ignores
them is not realistic; not targets, not advice.

- **Aspiration.** The gag reflex is *not* the airway's main
  protection, and its absence does not predict aspiration.
  Protection during vomiting is **glottic closure + soft-palate
  elevation + apnoea**, brainstem-programmed. Risk rises when
  those programmes are overridden — airway occupied/blocked during
  expulsion, depressed consciousness, contents pooling over an
  open glottis between retches. Mechanistic bound: the reflex
  programme assumes a *clear, closable* airway.
- **Mallory–Weiss tears.** Longitudinal mucosal lacerations at the
  gastro-oesophageal junction from abrupt intragastric pressure
  rises; ~**15% of upper-GI haemorrhages**. Cadaver data: ~**150
  mmHg** produced a tear at the GE junction; a secondary source
  reports Atkinson's mucosal-tear threshold at **100–150 mmHg**.
  Compare §2: ordinary vomiting *averages* 82 mmHg but spikes to
  290 mmHg — **normal vomiting spikes overlap the cadaver tear
  range**, which is why tears are a recognised, if minority,
  outcome of forceful vomiting rather than a freak event.
- **Boerhaave (full-thickness rupture).** Mechanism = abrupt
  intraluminal pressure **plus failure of the cricopharyngeus to
  relax** — pressure with nowhere to go. Tear usually left
  posterolateral distal oesophagus (~90%); mortality ~10% with
  early diagnosis, up to ~50% if late. Production translation:
  *expulsion against a non-yielding throat* is the dangerous
  configuration in the data, not expulsion per se.
- **Perforation by objects.** Sword swallowers (trained, aligned,
  lubricated, rigid smooth blades): **6/46 perforations** of
  pharynx/oesophagus in the BMJ series (plus 3 probable),
  typically when distracted, using multiple/unusual objects, or
  re-injuring. The bound is technique and attention — and it was
  reached by experts.
- **Other documented sequelae:** subconjunctival haemorrhage
  (§7); hernia strain (the Iqbal study was motivated by hernia
  risk: vomiting/retching pressures exceed coughing and heavy
  lifting).

## 10. Reproducing it in 3D — industry-standard

**Ownership rule used by studios, applied here (GAG-RESEARCH
§7):** *performance is keyframed, volumes are morphs, only what
leaves the body is simulated, and everything that merely wets a
surface is a shader/decal.* Simulating what can be keyframed
wastes budget and loses art direction; keyframing what should be
chaotic (splash) looks fake.

Reference pipelines: offline/cinematic — Houdini **FLIP** fluids,
**Vellum** muscle/tissue passes, keyframed/mocap performance
underneath. Real-time/game — Unreal **Niagara** GPU particles
(Niagara Fluids grid sims sparingly), **Chaos Flesh** FEM baked via
Chaos Cache → Geometry Cache → **ML Deformer**, **MetaHuman Rig
Logic** + ARKit-52 blendshapes, dynamic wetness/decal layers.

| Element | Keyframed performance | Physics / fluid sim | Morph / deformation | Shader / decal |
|---|---|---|---|---|
| Throat bulge | Neck hyperextension pose | FEM (Chaos Flesh / Vellum) — cinematic only, baked | **Primary:** segment morphs + larynx joint | Wrinkle normal blend |
| Retch motion | **Primary:** skeleton + abdomen morph, pressure-curve driven | Secondary jiggle only (spring bones / Chaos Flesh / Vellum) | Abdominal compression shape | Pallor/congestion (§7) |
| Stream | Emitter placement on head rig | **Primary:** FLIP offline; Niagara / baked cache in game | In-mouth segment mesh | Turbid fluid material |
| Mess | Pool-spill thresholds, tear timing | Strands for drool/mucus; splash cache | — | **Primary:** wetness mask, decals/shells, colour ramps |
| Gag face | **Primary** (keyframes or mocap) | Never | **Primary:** FACS blendshape stack | Wrinkle maps via Rig Logic |

Per-element build notes:

- **Throat bulge — morph/deformation, not physics, in games.**
  One "fill" morph target per neck segment (hyoid, thyroid,
  cricoid levels), weighted by a travelling 0–1 curve whose peak
  weights stay low on the realistic set, plus a dedicated larynx
  joint driven up/forward by the VERIFIED 2.5 cm / 0.75 cm maxima,
  scaled down for partial opening. Add a wrinkle normal-map blend
  for skin stretch. **Do not scale a neck bone** — bone scaling
  stretches the whole circumference uniformly and is the tell of
  the staged look. Cinematic upgrade: Vellum tissue pass or Chaos
  Flesh FEM over a tetrahedral neck volume with a kinematic
  internal collider capsule of the *verified* diameters, baked to
  Geometry Cache / ML Deformer. The staged version is the same rig
  with morph weights and collider diameter pushed to the §11
  staged column, plus a curve-driven weight *travelling* down
  segments — purely a parameter change, no solver change.
- **Retch motion — keyframed performance first.** Spine flexion
  pulses, head/neck thrust, an "abdomen compress" blendshape —
  all slaved to the §2 pressure curve (normalise 82 mmHg ≈ weight
  0.3, 290 mmHg ≈ 1.0, so peaks are *rare*, not the baseline).
  Jiggle (spring bones / Chaos Flesh / Vellum) is secondary only,
  driven *by* the keyframed acceleration. During retch/expulsion
  frames the throat system (§6) must be at its *closed/protected*
  state if the airway programme is running — the two systems
  fight, which is the §9 bound. **Timing honesty flag: no retch
  frequency (bursts/minute) or burst duration exists in the
  literature** — any Hz value in a rig is an animator's choice and
  must not be documented as physiological.
- **Stream — physics/particles past the lips, a mesh before
  them.** Offline: Houdini FLIP, emitter parented to the mouth,
  velocity and activation driven by the §2 pressure curve —
  **activation = 0 during retch frames** (the §1 phase rule; this
  single gate is the biggest realism win available) — viscosity
  enabled, separate grain/POP pass for solid chunks, whitewater/
  splash on floor collision, turbid non-clear material. Game:
  Niagara GPU particles (sprites + ribbon for the coherent first
  segment + mesh particles for chunks), collision-spawned splash
  emitters; or a baked FLIP flipbook / vertex-animation texture /
  Alembic cache for hero shots. The in-mouth segment
  (tongue-to-lips) is a **deforming mesh/morph**, not particles —
  at affordable particle separations the first 5 cm would look
  granular exactly where the camera is closest. Character: the
  stream **breaks up within ~0.5 m** into droplets — surface
  tension cannot hold a 2 cm stream together at 2 m/s for metres.
- **Mess — shader/decal primary.** Drool/saliva as *strands*
  (Vellum strand/rope or Niagara ribbons from lip/chin anchors),
  not volume fluid — saliva's mucin stringiness is a strand
  behaviour; thin FLIP reads as water. Tears as decal/rivet
  trails on a geometry shell over the face, opacity/length
  keyframed to the §7 caps. Nasal mucus: one strand/decal per
  nostril, minor and late. Wet skin: a dynamic wetness mask
  (collisions/particle hits paint a render-target mask; material
  darkens albedo, lowers roughness, adds droplet normal detail on
  a shell layer) — the standard game wet-skin approach. Skin
  colour is a **keyframed shader parameter**: desaturate / pale
  subsurface during prodrome; brief congestion flush *only on
  retch/expulsion frames*, decaying between (§7). Residue: a
  pooled-vomitus decal + low splash cache on the floor, sized
  from the volume actually emitted that event — first event up to
  ~1.35 L, bulk centred ≤~1.2 m away; fine droplets beyond the
  bulk are legitimate (droplet spread > bulk range).
- **Gag face — morph targets only, never physics.** MetaHuman Rig
  Logic (semantic controls → facial joints + per-vertex
  displacement + wrinkle-map weights), interoperable with the
  ARKit-52 set, driven by keyframes or performance capture — the
  same expression space as ARCHITECTURE.md §6. AU → rig mapping
  and sequencing are wired in BIOLOGY-SYSTEM.md §7.4: the stack is
  driven from the same pressure curve as the retch — *closed*
  stack during gag/retch → AU25/AU26 transition as expulsion
  begins → AU19+AU27 for a few frames at peak → collapse to
  AU9/AU10 residual + AU6/7 squeeze in the pause. **A face that
  changes state reads as physiology; a face frozen in the open
  stack reads as a pose — which is, literally, what the staged
  version is.**

## 11. REALISTIC vs STAGED — parameter table

The dual-presentation rule: every build on this science ships
with both parameter sets, labelled. Values VERIFIED / DERIVED /
CONVENTION as marked; sources in §§1–8.

| Element | REALISTIC set | STAGED set (CONVENTION) |
|---|---|---|
| **Throat bulge** | Internal diameter: UES opening 0.9–1.5 cm, oesophagus ~2.0–2.1 cm distended (VERIFIED). External displacement: **sub-centimetre, diffuse** fullness (DERIVED ceiling) + larynx rising ≤2.5 cm / forward 0.75 cm (VERIFIED). Appears/disappears with passage; neck hyperextended (which flattens the anterior neck) | Object diameter (typically 4–6 cm) taken as the lumen diameter; **2–5 cm discrete protrusion** with a moulded silhouette; slow peristaltic wave travelling down the front of the neck over seconds |
| **Retch** | Pressure envelope from Iqbal: retch pulses mean **69 mmHg**, rare spikes to 281; expulsion mean **82**, spike 290 (VERIFIED) — normalised 82 ≈ 0.3 weight, 290 ≈ 1.0, peaks rare. Sequence: prodrome pallor/stillness → retch bursts (glottis closed, **no fluid**) → one expulsion → clearance swallow + pause. RGC sets the delay between nausea onset and first retch | Constant weight-1.0 heaving; retching and expulsion simultaneous and continuous; airway treated as a passive open tube throughout |
| **Stream** | Initial velocity **2–3 m/s** (DERIVED, §5). Volume **0.4–1.35 L** first event (VERIFIED), steeply declining series after. Source-pressure envelope mean **10.9 kPa**, peaks **38.7 kPa** (VERIFIED conversions), pulsed. Duration **~0.6–2.0 s** per event (DERIVED). Viscous, chunky; stream breaks up within ~0.5 m | Initial velocity 6–10 m/s (3–5 m+ bulk range); **1–4 L every event**, no decline; constant high pressure, no pulsing; continuous multi-second hose; coherent laminar "rod" of fluid over metres |
| **Mess** | Saliva: new production ≤ **1.5–2.0 mL/min** (VERIFIED); the *pool* is authored — unswallowed saliva spills at head-tilt thresholds; ~≤20 mL new fluid per 10 min. Tears: overflow in seconds (eye holds 8 µL; reflex rate up to ~120 µL/min — VERIFIED), total ~1 mL/10 min — streaks and wet lashes. Mucus: background rate + tear drainage, minor/late. Skin: **pallor baseline**, flush transient and strain-locked only. Cold-sweat *sheen* (forehead, upper lip) with the prodrome | Continuous rope-like saliva flow implying hundreds of mL; streaming sheets of tears; early, copious twin mucus streams; **sustained maximum redness throughout**; full-body dripping sweat |
| **Face** | *Closed* stack first: AU9 strong + AU10 strong + AU17 moderate + AU4 moderate, jaw shut (VERIFIED FACS). AU25 only as expulsion approaches; AU26+AU19 in the open phase only; AU27 for single-digit frames at expulsion peak; AU6+AU7 squeeze at retch peaks, AU43 closure at the peak frame | AU9/AU10 held at 1.0 indefinitely; AU25 from the first frame; AU27 sustained; tongue fully out for the entire scene; eyes forced wide (`eyeWide`) throughout — fighting the verified AU set |

## 12. Open gaps — could not verify

Explicit, per the research's own could-not-verify list
(GAG-RESEARCH, "Could not verify"). These are **open gaps**, not
values awaiting a nicer label:

1. **Vomit exit velocity / flow rate** — searched by Makison
   Booth (2014) and not found; still no measurement located.
   §5's 2–3 m/s is a labelled derivation from the single 1.2 m
   range case, not a measurement.
2. **External throat-bulge magnitude** during any pharyngeal
   distension — **GAP BOUNDED (derived), 2026-11-09** (full hunt:
   `THROAT-GAP-HUNT.md`). Still no study measures the external
   surface directly; the quantity is now bounded by derivation
   from measured inputs, not left unbounded. Empirical anchor:
   an i-gel device filling the hypopharynx shifts
   skin-to-cricoid depth by only **1.5 mm** (Br J Anaesth 2019)
   (VERIFIED). Derived bounds: whole-neck mean radial
   displacement ≈**1.5–2.6 mm** for a 30–40 mm distending
   object; cricoid level ≈**0–2 mm** (rigid complete ring);
   thyrohyoid window (the only cartilage-free anterior level)
   likely **1–5 mm**, absolute derived ceiling ≈**10 mm** only
   under stacked worst-case assumptions the anchor contradicts.
   **No route supports cm-scale external displacement.** The
   visible prominence in content is hyolaryngeal TRANSLATION,
   not radial expansion: hyoid anterior excursion **7.6–18 mm**
   plus laryngeal elevation ~**20–27 mm** during swallowing
   (VERIFIED ranges) move the whole complex and change the
   silhouette without the surface swelling. §6's decomposition
   and §11's REALISTIC set stand as written; the staged 2–5 cm
   protrusion remains CONVENTION, now measured against a
   bounded realistic set.
3. **Gag pressure/force threshold** — only depth-based thresholds
   exist (Park 2020). No mmHg/gram-force trigger value exists to
   simulate against.
4. **Retch frequency / burst duration** — no values exist in the
   literature. Any Hz in a rig is an animator's choice.
5. **Gagging-specific rhinorrhoea volume; sweat volume during
   emesis** — no values found.
6. **Porn staging conventions** — no peer-reviewed or industry
   source quantifying performer selection, lens or angle practice
   for "throat bulge" content was found. All CONVENTION entries
   are descriptive of the genre's visible output, and **no
   percentage split between "real" and "staged" is supportable**.
7. **Source caveats carried, not resolved:** Atkinson's
   tear-threshold figures (100–150 mmHg) reach the research
   through a secondary source (the ~150 mmHg cadaver figure is in
   the primary-cited review); Iqbal-vs-Atkinson pressure
   disagreement (§2) is reported, not resolved; the NCBI
   Bookshelf UES values come from the search-index extract of a
   CAPTCHA-blocked page, cross-consistent with the GISMAD
   guideline extract.

## Sources

Principal sources (full annotated list: the research report's
`notes/sources-consolidated.md`; 3D sources in its
`notes/section-3d-sources.md`):

- StatPearls, *Physiology, Gag Reflex* (Sivakumar & Prabhu) —
  gag arc, trigger zones, habituation note.
- Davies et al., *Lancet* 1995;345:487–8 — gag absent in 37%
  (n=140). https://pubmed.ncbi.nlm.nih.gov/7861875/
- Park et al., *J Oral Rehabil* 2020 — depth-based gag threshold
  (n=30). https://pubmed.ncbi.nlm.nih.gov/32003041/
- Witcombe & Meyer, *BMJ* 2006;333:1285–7 — sword swallowing:
  desensitisation, UES control, perforations, sore throats.
  https://pmc.ncbi.nlm.nih.gov/articles/PMC1761150/
- NCBI Bookshelf, *Motor Function of the Pharynx, Esophagus, and
  its Sphincters* — UES zone/pressures/movement.
  https://www.ncbi.nlm.nih.gov/books/NBK54282/
- Kahrilas et al., *Gastroenterology* 1988 — UES opening 0.9–1.5
  cm AP (videofluoroscopy + manometry, n=8).
- Iqbal et al., *Surg Endosc* 2008;22:2571–5 — intragastric
  pressures, retching/vomiting (n=10).
  https://pubmed.ncbi.nlm.nih.gov/18810545/
- Miller, *Can J Physiol Pharmacol* 1990 — respiratory-muscle
  patterning in vomiting.
  https://pubmed.ncbi.nlm.nih.gov/2178748/
- Makison Booth, *J Infect Prev* 2014 (Vomiting Larry) — volumes
  0.4–1.35 L (Saetta & Quinton 1991), 1.2 m bulk case (Brimacombe
  & Keller 2006), velocity evidence absent.
  https://pmc.ncbi.nlm.nih.gov/articles/PMC4230971/
- Rozin, Lowery & Ebert 1994, *J Pers Soc Psychol* 66:870–881;
  Cambridge review, *Evolutionary Human Sciences* 2022 — FACS
  disgust/gag coding; Kunz et al. 2013 (AU10 strongest encoder).
- Mallory–Weiss → Boerhaave review (Medicine, via Ovid) and
  Boerhaave review (PMC5192176) — tear thresholds and mechanism.
- AAO EyeNet — tear production rates and ocular-surface capacity.
- Carlson et al. 2019 (via PMC review) — FLIP distended diameters.
- SideFX Houdini docs (Vellum Muscles & Tissue; FLIP) —
  https://www.sidefx.com/docs/houdini/muscles/overviewvellum.html
- Unreal Niagara / Chaos Flesh / ML Deformer workflow notes;
  MetaHuman Rig Logic / ARKit-52 —
  https://www.realtime-avatars.com/learn/metahuman
