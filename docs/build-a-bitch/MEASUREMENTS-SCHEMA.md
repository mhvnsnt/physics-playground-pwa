# body-measurements/v1 — the measurement sheet schema

The data foundation under Build-A-Bitch (ARCHITECTURE.md, Foundation
rule). One sheet per person, stored in the repo as JSON, next to the
character's other build data. The face sidecar is `face-params/v1`;
this is its body sibling. Builds read sheets; comparison rules (MAX
rule etc.) compute from sheets.

## Shape

```json
{
  "schema": "body-measurements/v1",
  "subject": "<name>",
  "units": "cm",
  "measurements": {
    "stature":        { "value": null, "head_units": null, "method": "...", "confidence": "measured|derived|claim-based", "source": "..." },
    "...": {}
  },
  "unmeasured": [ { "name": "inseam", "reason": "..." } ]
}
```

Every measurement entry carries `value` (cm, or null), optionally
`head_units` (the unit-free ratio that is usually the measured truth),
`method`, `confidence`, and `source`. Absolute cm values derived from
an unverified stature claim must say so in `method` and carry
`confidence: "claim-based"`.

## Field list (the full sheet — every inch)

- `stature` — total height
- `head_height` — chin to crown (the head unit everything scales from)
- `leg_length` — hip joint to floor
- `thigh_length`, `shin_length`, `inseam`
- `torso_length` — hip joint to shoulder joint
- `shoulder_width` — joint to joint
- `arm_upper_length`, `arm_forearm_length`, `arm_total_length`
- `neck_length`, `neck_circumference`
- `bust_width`, `bust_circumference`
- `underbust_circumference` — snug underbust, tape level, not
  compressing soft tissue (ISO 8559-1 landmark discipline); the
  input to every bra-size derivation in "Computed sizes" below
- `waist_circumference` — **natural waist** (ISO 8559-1: indentation
  between lowest rib and iliac crest, end of normal exhalation)
- `waist_iliac_circumference` — **NHANES protocol waist** (iliac
  crest). A *different measurement* from natural waist — reads
  typically 5–15 cm larger on the same person. Population
  comparisons (NHANES anchors) use this field; clothing derivation
  uses natural waist; the two are never substituted for each other
- `hip_width_joint` — hip joint span (NOT outer breadth)
- `hip_width_outer`, `hip_circumference`
- `glute_depth` — front-to-back at the glutes
- Face dimensions live in the face-params/v1 sidecar; the sheet
  references it, it does not duplicate it.

## Rules

- A field with no evidence goes in `unmeasured` with the reason. It is
  never estimated into `measurements`.
- Pose-affected numbers (seated, bent arm, foreshortening) say so in
  `method` — a pose artefact is not anatomy.
- Silhouette/mask widths are not circumferences and are never stored
  as such.

## Computed sizes (`derived_sizes` block)

Sizes are **never hand-entered**. Every value in this block is a pure
function of the sheet's `measurements`, computed by the SIZES layer
(BIOLOGY-SYSTEM.md §1), and the block is **regenerated** — never
edited — whenever the sheet changes. A field whose required inputs
are missing is `null` with a `reason` naming the missing inputs
(the Foundation rule: unmeasured inputs produce null outputs, never
a guess).

```json
"derived_sizes": {
  "weight_kg": {
    "value": null,
    "interval_kg": null,
    "route": "measured | derived-frustum-navy",
    "derived_from": ["stature", "bust_circumference", "waist_circumference", "hip_circumference", "neck_circumference"],
    "method": "...",
    "confidence": "measured | derived"
  },
  "body_fat_pct": {
    "value_siri": null,
    "value_brozek": null,
    "method": "Hodgdon-Beckett Navy Db -> Siri (1961) / Brozek (1963)",
    "confidence": "derived"
  },
  "fat_mass_kg": null,
  "lean_mass_kg": null,
  "segment_masses_kg": { "method": "de Leva (1996) female table — one table, never mixed with Dempster" },
  "cup_size": {
    "eu": null, "us": null, "uk": null,
    "band_eu_cm": null, "band_us_uk_in": null,
    "delta_cm": null, "delta_in": null,
    "breast_volume_ml_per_side": null,
    "method": "measured-band (BIO-RESEARCH section 1.3); EN 13402-3:2017 Table A.9 cross-check",
    "derived_from": ["underbust_circumference", "bust_circumference"]
  },
  "clothing": {
    "dress_us": null, "dress_uk": null, "dress_eu_fr": null, "dress_eu_de": null,
    "alpha": null,
    "top_us": null, "bottom_us": null, "jeans_waist_in": null,
    "fit_by_zone": { "bust": null, "waist": null, "hip": null },
    "chart": "REF-CHART-WOMENS-v1",
    "brand_variance_in": "+/-1-2 (documented, modelled as label noise — never applied to body measurements)"
  }
}
```

### Derivation rules (binding)

- **Weight — Route A (measured):** a scale weight recorded as a
  normal measurement. Used as-is, `route: "measured"`.
- **Weight — Route B (derived):** only when stature AND bust, waist
  and hip circumferences are all present. Segment volumes from a
  frustum model over segment lengths/circumferences
  (`V = (h/3)(A1 + A2 + √(A1·A2))`, `A = C²/4π`); body density from
  the US Navy circumference method (Hodgdon & Beckett 1984, women's
  form, cm): `Db = 1.29579 − 0.35004·log10(waist + hip − neck) +
  0.22100·log10(height)`; body fat from Siri (1961)
  `%BF = (4.95/Db − 4.50) × 100` with Brozek (1963)
  `%BF = (4.57/Db − 4.142) × 100` as cross-check — **both stored**;
  `weight_kg = volume × Db`, carrying the wider interval of the two
  estimates. Published accuracy of the Navy method is ±3–4 body-fat
  points — the band is stored, not hidden. Tissue densities: fat
  0.900, fat-free 1.100 g/cm³.
- **Segment masses:** de Leva (1996) female table only (trunk
  42.57%, thigh 14.78%/side, head 6.68%, upper arm 2.55%, forearm
  1.38%, hand 0.56%, shank 4.81%, foot 1.29%). Never mixed with
  Dempster (thigh differs by >40%). Feeds the real-physics program.
- **Cup size:** measured-band method — band = underbust rounded to
  nearest even inch (US/UK) / nearest 5 cm (EU); cup = bust −
  underbust, one letter per inch (1″=A … 5″=DD) / ~2.5 cm steps
  (EU), with the EN 13402-3:2017 Table A.9 2-cm-step ladder as the
  metric cross-check. The legacy **+4/+5 method is forbidden**
  (overestimates band, underestimates cup — White & Scurr 2012).
  US and UK ladders diverge after D and are stored separately.
- **Breast volume:** computed from **band-specific anchors**, never
  from the cup letter alone. Population anchor: mean 642 mL per
  breast, range 125–1,900 mL (McGhee & Steele, water displacement,
  n=104); rough anchors at a ~34 band only: A ~150–200, B ~250–350,
  C ~350–500, D ~500–700, DD ~700–900 mL per breast (brand variation
  SD ~31 mL at A rising to ~123 mL at DD). **No national measured
  cup census exists** — no field in this block may be presented as a
  population cup claim.
- **Clothing:** derived against `REF-CHART-WOMENS-v1`
  (BIOLOGY-SYSTEM.md §1.3) from **natural** waist
  (`waist_circumference`) — never from `waist_iliac_circumference`.
  Conversions: UK = US + 4; EU-FR = US + 32; EU-DE = US + 30 (the
  FR/DE one-size ambiguity is stored as brand noise). Dress size =
  smallest chart size satisfying bust, waist AND hip; otherwise set
  by the largest zone with per-zone fit classes reported (ease:
  compressive < −4 · tight −4…0 · fitted 0…+4 · regular +4…+9 ·
  relaxed > +9 cm; knits shift thresholds −6 cm).
- **Population anchors (for validation, never for filling a sheet):**
  NHANES 2015–18 (n=18,061), US women 20+: height mean 161.3 cm
  (5th 149.6 / 95th 172.5), weight mean 77.4 kg, iliac waist mean
  98.4 cm, hip ~107 cm; NHANES DXA body fat, women 20–39: median
  37.8% (5th 25.8 / 95th 49.8). The DXA population distribution and
  the Gallagher/ACE "healthy-range" charts are **different
  literatures and are kept labelled as such** — they differ by ~10
  points and are never conflated. A selected character pool (e.g.
  young, lean) is labelled as a selected pool, not passed off as
  the population.
- **Sampling (new characters):** follow the joint recipe —
  height → BMI (log-normal) → weight → circumferences and breast
  volume from shared adiposity + shape factors. Independent
  sampling of bust/waist/hip is forbidden (it creates impossible
  bodies); cup-letter → volume without band is forbidden.
