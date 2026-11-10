# MASS-MODEL — per-character mass, segments, and gravity parameters

Real-physics program, first lane (owner order 2026-11-08 ~22:53 CST: every
character in all games gets real weight/mass/gravity derived from her
measurement sheet). This is the **derivation layer**: data + spec + tests.
Consumers are NOT rewritten by this lane — see the consumer note at the end.

Data: `mass-models.json` in this folder (schema `mass-model-collection/v1`,
one `mass-model/v1` record per character, all 46 biology profiles from
PR #87). Generator: `derive_mass_models.py` in this folder (inputs: the
profiles, `docs/model-measurements/results/` sheets, and the ROSTER-GAPS
classification — re-run it to regenerate; never hand-edit the JSON).
Tests: `tests/mass-model.test.mjs` (395 checks: segment sums, BMI
consistency, fallback exactness, per-field honesty).

## Honesty classes (every number carries one)

| Class | Meaning |
|---|---|
| `MEASURED` | Read off her mesh/geometry (sheet height; Adri's breast volumes). |
| `DERIVED` | A stated formula over measured inputs (sheet slice-volume mass, BMI, de Leva segments, Gallagher fat, sag factor). The formula is in the record. |
| `DESIGN-SEED` | The biology profiles themselves are design seeds (PR #87); a mass that rests only on a profile draw inherits this. Recorded per character in `profile_seed_status`. |
| `UNMEASURED` | No usable measurement exists. The number shown is the labelled NHANES-anchored population fallback — never presented as her measurement. |

## Derivation

**Total mass.** Where a measurement sheet exists and its slice-weight was
not recorded unusable in ROSTER-GAPS: `weight_kg_slice` from the mesh run
(slice volume × the run's density convention) — class DERIVED over measured
geometry. Otherwise the population fallback: **73.63 kg** = BMI median 28.3 ×
height 1.613 m² (NHANES 2015–18 women 20+ mean height; sampling recipe §7.2
of the character-biology-variation research, 2026-11-09) — class UNMEASURED.

**Height.** Sheet `height_m` where usable (MEASURED); else the same NHANES
161.3 cm fallback (UNMEASURED).

**Segments.** de Leva 1996 female mass fractions × total mass: head 6.68%,
trunk 42.57%, upper arm 2.55%, forearm 1.38%, hand 0.56%, thigh 14.78%,
shank 4.81%, foot 1.29% (paired segments per side; fractions sum to 0.9999 —
de Leva's published rounding). Reference subject 61.9 kg / 173.5 cm.
Dimension scaling enters through the total mass, which is geometry-derived
where a sheet exists; the fractions themselves are population values and
are labelled as such. Do NOT mix de Leva with Dempster fractions.

**BMI / body fat.** BMI = mass / height². Body-fat fraction via the
Gallagher BMI→fat bridge for women 20–39 (BMI 18.5→21%, 25→33%, 30→39%,
linear between anchors, gentle extrapolation outside) — per-character age
is not on file, so the 20–39 band is an assumption and is labelled in every
record. For high-BMI stylised bodies the bridge extrapolates (Jessy 2.0,
BMI 67 → fat 0.83): flagged here as an extrapolation, consumed as a
relative softness signal, not a clinical figure.

**Tissue carriers.** Only where geometry exists. Adri is the one fully
measured case: breast volume from her mesh (L 2.75 L / R 2.49 L) × density
**945 kg/m³** → **L 2.60 / R 2.35 kg**, with Cai 2018 spring constants
(k 73.5 N/m above / 658 N/m below; c 1.83 / 2.07 N·s/m — the only published
breast spring constants) attached to her record. Every other character's
breast carrier is `null` with the reason recorded: a bust perimeter alone
cannot honestly yield a volume. Glute/abdominal carriers are NOT asserted
here — no published gluteal or abdominal mass/spring data exists
(extrapolation envelope only, per the mass/soft-tissue research); the
Physics repo's derived area masses stay the consumer-side values until a
geometry measurement exists.

**Gravity / sag.** g = 9.81 m/s². `sag_factor` = 1 + 0.45 × body-fat
fraction — the Physics PR #12 law (CURVE.GRAVITY_FAT_GAIN 0.45) with the
muscle term (0.15 × muscle) omitted: no per-character muscle measure is on
file, and the omission is stated in every record rather than a muscle
value being invented.

## Coverage — the gaps stay visible

- **35 characters** derive mass from a measured sheet. The 2026-11-10
  coverage repair moved 16 characters off the fallback entirely
  (Kasumi, Wolf Womens, Scarlett, Yeah!-Chan, Essi, Lestya, BioFemale,
  Succubus + Sha, Zen, Saku Ra, Kinpo, Awa Pop, Nightwolf, Star, Torch
  from Western Heart) by re-measuring their shipped models — see
  ROSTER-GAPS for per-character method and flags.
- **11 characters** still carry the UNMEASURED population fallback for
  mass: 8 whose shipped geometry is not measurable as a body (Spooki,
  O'rn — posed exports; Poppy — meshopt decode failure, geometry
  unreachable; Waterfall — two near-duplicate upper-body shells in one
  file, no canonical dedup; Cyborg X — unflagged uint16-quantized
  spread-pose export; Michiko — two exports disagree fundamentally;
  Onyx — non-manifold transfer mesh; Theory — only a posed Tripo
  statue fragment exists), the 2 posed broken runs (Daldri — posed
  extent 2.93 m, head-anchored 2.83 m; Rahkasa — exported lying down),
  and Madelyn's mass field only (her height 1.675 m IS measured; the
  GLB body is a thin shell whose slice volume contradicts her own
  girths — remeasure 2026-11-10 confirmed the original finding).
  GoldenThumbs' height is likewise the fallback (her sheet mesh has no
  head). Each record's `notes` name the exact reason.

Known divergences from ROSTER-GAPS' rounded inventory figures: the
generator reads the raw sheet JSON, so e.g. Tobi's mass is 169.32 kg
(roster table: 169.3) and Melanie Hazelton's is 171.78 kg as recorded,
carrying the sheet's ±20% multi-layer caveat in spirit — treat
stylised-proportion models' masses as as-measured, not population-checked.

## Consumer note (documentation only — no consumer changed by this lane)

**Body-gait tissue fitter (PP, waddle line).** The v5 derived approach
reads, per character: `tissue_carriers.breast_L/R.mass_kg` as the spring
mass m (Adri today; other characters join as breast geometry is
measured), `gravity.sag_factor` for the gravity term, and
`total_mass_kg` for drive normalisation. Where a carrier is null, the
fitter must say so and fall back to its labelled extrapolation — not
borrow Adri's masses.

**Physics repo (`mhvnsnt/Physics-sandbox-playground-`, PR #12 system).**
`src/physics/jiggle/JiggleAreas.ts` currently derives `baseMassKg` per
area at a 62 kg de Leva reference with soft-tissue fractions (thighs
0.30 → 5.5 kg both sides, upper arms 0.35, calves 0.25) and scales by
`massKg = baseMassKg × (0.6 + 0.8·fat + 0.5·muscle)`. The mass model
supplies the per-character anchor that derivation lacks:
`baseMassKg(character, area) = soft_fraction(area) × segments_kg[segment]`
using this file's segment masses (e.g. thighs = 0.30 × (thigh_L +
thigh_R)), and `fat` from `body_fat_fraction` instead of a hand-set
slider default. The CURVE laws (sag 1 + 0.45·fat + 0.15·muscle, couplings,
GLUTE_STUDY_BAND) are unchanged — this model feeds them measured inputs.
The STAR glute calibration point (gravity 1.48 at her authored fat) must
be re-checked against Star's record: her sheet landed in the 2026-11-10
coverage repair (mass 81.90 kg, height 1.611 m, both measured from her
WH attire-1 rigged export), so the calibration now runs on measured
inputs.
