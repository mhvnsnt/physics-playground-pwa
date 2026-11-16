# Biology roster — inventory & ROSTER-GAPS

Rollout of `biology-profile/v1` to every female model/character in the
game stack, 2026-11-09. Companion to `BIOLOGY-SYSTEM.md`. Every profile
is a DESIGN-SEED: fictional design parameters sampled from the
population distributions in BIO-RESEARCH
(`character-biology-variation-science` report, 2026-11-09), cited per
field. For real-person-based characters the values are fictional game
attributes — never facts about the real person.

Each profile carries the full HuBMAP HRA female organ set in its
`anatomy` section (uterus, ovaries, and all systems; CC BY 4.0,
attribution in `BIOLOGY-TOP-10.md`) — placement reference only; the
runtime ships parameters, not anatomy meshes (BIOLOGY-SYSTEM §5).

Confidence vocabulary: `design-seed` = sampled design draw;
`design-seed-unmeasured` (on the 9 size-coupled fields only) = the
woman has no usable measurement sheet, so even her size-anchored draws
are population-only, pending a sheet.

## Inventory — 46 women, 46 profiles

Done before this rollout (2): Adri, Megami (the original seeds).

Seeded in this rollout (44):

### Physics Playground models (31)

| Woman | Profile file | Measurement data on file |
|---|---|---|
| Tobi | tobi-biology-profile-v1.json | Mesh sheet (results + content profile): height 180.0 cm, bust 34.7 in, weight est. 169.3 kg. Waist/hip slices rejected (wrong landmark) — see gaps |
| Pond | pond-biology-profile-v1.json | Mesh sheet: height 180.0 cm, bust 34.8 in, waist 38.0 in, hip 63.1 in, weight est. 118.3 kg |
| Chatur | chatur-biology-profile-v1.json | Mesh sheet: height 180.0 cm, bust 33.5 in, waist 30.9 in, hip 50.8 in, weight est. 79.3 kg |
| Ryusan | ryusan-biology-profile-v1.json | Mesh sheet: height 180.0 cm, bust 43.9 in, waist 21.6 in, hip 58.1 in, weight est. 92.2 kg |
| Menajerii | menajerii-biology-profile-v1.json | Mesh sheet: height 173.8 cm, bust 39.2 in, waist 24.5 in, hip 47.9 in, weight est. 68.3 kg |
| Scarlett | scarlett-biology-profile-v1.json | **Measured 2026-11-10** (remeasure of shipped GLB): height 228.5 cm — stylised tall figure, inside the mass-model gate; bust 156.4 cm, waist 79.2 cm, hip 143.2 cm, weight est. 114.7 kg. Off the fallback |
| Madelyn | madelyn-biology-profile-v1.json | Mesh sheet: height 167.5 cm, bust 25.4 in, hip 24.6 in. Remeasure 2026-11-10 confirms the original finding exactly: height reproduces, but the GLB body is a thin shell whose slice volume (0.0223 m³ → 22.0 kg) contradicts her own girths — mass stays on the fallback, height measured |
| Lae'zel | lae-zel-biology-profile-v1.json | Mesh sheet (lae-zel-female): height 182.2 cm, bust 77.7 cm, waist 70.5 cm, hip 102.1 cm, weight est. 45.1 kg |
| Jessy 2.0 | jessy-2-0-biology-profile-v1.json | Mesh sheet: height 132.4 cm, bust 130.2 cm, waist 118.7 cm, hip 163.5 cm, weight est. 118.0 kg (stylised proportions, as recorded) |
| Yeah!-Chan | yeah-chan-biology-profile-v1.json | **Measured 2026-11-10**: raw export scale 4.86 units anchored to the roster Blender run's rescaled stature for this same export (162 cm); bust 67.4 cm, waist 50.1 cm, hip 141.8 cm, weight est. 102.6 kg. Off the fallback |
| Spooki | spooki-biology-profile-v1.json | **None usable** — shipped GLB is a posed anthro export (tail-dominated rig, posed spine/ankle landmarks); no unposed source in repos. Unmeasured — see gaps |
| Essi | essi-biology-profile-v1.json | **Measured 2026-11-10** from shipped GLB (body = Plane.* prims): height 170.1 cm, bust 70.0 cm, waist 52.8 cm, hip 158.5 cm (wide — jester skirt prims inside the body set, recorded as-is), weight est. 60.1 kg |
| Poppy | poppy-biology-profile-v1.json | **None** — shipped GLB fails meshopt decode on this VM (corrupt chunk header); geometry unreachable in measurable form. Unmeasured — a model exists, it is not 'no model' — see gaps |
| Qhala | qhala-biology-profile-v1.json | Mesh sheet: height 179.7 cm, bust 72.0 cm, waist 102.0 cm, weight est. 122.3 kg; hip/neck slices implausible — see gaps. (qhala-complete = same woman) |
| Lestya | lestya-biology-profile-v1.json | **Measured 2026-11-10** from shipped GLB: height 182.7 cm, bust 108.6 cm, waist 69.7 cm, hip 121.5 cm, weight est. 57.2 kg. (The “206 cm” manifest note was not a measurement and is superseded) |
| BioFemale | biofemale-biology-profile-v1.json | **Measured 2026-11-10** from shipped GLB (Genesis 8 Female Mesh): height 179.1 cm, bust 142.4 cm, waist 67.7 cm, hip 133.5 cm, weight est. 55.5 kg |
| Succubus | succubus-biology-profile-v1.json | **Measured 2026-11-10** from shipped GLB (Genesis 9 Mesh; wings/tail/garments excluded): height 169.4 cm, bust 94.0 cm, waist 64.1 cm, hip 99.0 cm, weight est. 36.0 kg |
| Kiriko | kiriko-biology-profile-v1.json | Mesh sheet (kiriko-original): height 181.3 cm, waist 38.1 in, hip 66.1 in, thigh 33.7 in, weight est. 106.1 kg; bust not measurable. (kiriko full = same woman) |
| Conduit | conduit-biology-profile-v1.json | Mesh sheet: height 188.8 cm, waist 31.4 in, hip 41.7 in, thigh 28.4 in, weight est. 104.9 kg; bust/neck not measurable. Genesis 8 Female source |
| GoldenThumbs | goldenthumbs-biology-profile-v1.json | Mesh sheet: bust 38.5 in, hip 40.8 in, thigh 29.6 in, weight est. 29.9 kg; height under-measured (headless base mesh), waist/neck not measurable |
| O'rn | o-rn-biology-profile-v1.json | **No usable sheet** — shipped GLB is a raised/extended-pose export (posed extent 2.29 m; volume pose-inflated); jiggle size factors + massScale 1.6 remain her only on-file size data. Unmeasured — see gaps |
| Daldri | daldri-biology-profile-v1.json | Measurement run + remeasure 2026-11-10 agree: the shipped GLB is a posed export (arms up/stretched) — posed extent 2.93 m, head-anchored stature 2.83 m, both outside the adult gate; no unposed source in repos. Unmeasured — see gaps |
| Astra | astra-biology-profile-v1.json | Mesh sheet: height 206.2 cm, bust 30.3 in, hip 39.1 in, thigh 23.8 in, weight est. 41.5 kg; waist not measurable |
| Rahkasa | rahkasa-biology-profile-v1.json | Shipped body exported **lying down** (SFM lineage; the old “no body tris” was the roster run's armature-modifier mesh selection). Posed supine export; no unposed source in repos. Unmeasured — see gaps |
| Melanie Hazelton | melanie-hazelton-biology-profile-v1.json | Mesh sheet: height 183.6 cm, bust 31.7 in, waist 29.1 in, hip 41.1 in, thigh 19.2 in; weight est. 171.8 kg cited as-recorded with the sheet’s ±20 % multi-layer caveat |
| Kasumi | kasumi-biology-profile-v1.json | **Measured 2026-11-10**: the pack ships ~65 mis-skinned outfit prims that exploded the old run to ±160 units (the 0.31 m figure); body-only run: height 189.4 cm, bust 124.9 cm, waist 60.4 cm, hip 102.5 cm, weight est. 43.6 kg. Off the fallback |
| Chun-li Summer | chun-li-summer-biology-profile-v1.json | Mesh sheet: height 178.6 cm, bust 30.1 in, waist 27.4 in, hip 36.7 in, thigh 21.1 in, weight est. 37.0 kg |
| Ann | ann-biology-profile-v1.json | Mesh sheet: height 149.5 cm, bust 35.8 in, waist 24.5 in, hip 36.0 in, thigh 26.5 in, weight est. 31.2 kg; neck not measurable |
| Studio Female | studio-female-biology-profile-v1.json | Mesh sheet: height 163.9 cm, bust 30.0 in, hip 31.1 in, thigh 20.4 in, weight est. 27.0 kg; waist not measurable. Female base body — profile inherited by characters built on it |
| Build-A-Bod Female | build-a-bod-female-biology-profile-v1.json | Mesh sheet: height 180.2 cm, bust 28.3 in, waist 26.2 in, hip 37.0 in, weight est. 40.9 kg. Female base body (inheritance as above) |
| Wolf Womens | wolf-womens-biology-profile-v1.json | **Measured 2026-11-10**: unskinned part-split export (the old error was the roster run's armature requirement, not missing geometry). Height 184.7 cm (includes ears), waist 66.9 cm, hip 160.5 cm, weight est. 141.2 kg — flagged in-sheet: bust slice reads the wolf-head form, volume is an upper bound including animal parts. Off the fallback with flags |

### Western Heart roster (13)

8 of 13 were MEASURED on 2026-11-10 from their WH game/roster model
files (sheets in `docs/model-measurements/results/`); 5 remain
unmeasured with concrete reasons in the gaps section below.

| Woman | Profile file | Roster source |
|---|---|---|
| Sha | sha-biology-profile-v1.json | ROSTER.md Nine Souls — Sand Soul, Xiaoyu body. **Measured 2026-11-10** (WH game file): height 175.0 cm, bust 107.9 cm, waist 57.9 cm, hip 110.6 cm, weight est. 103.0 kg (closed-volume route, cross-checked two ways) |
| Zen | zen-biology-profile-v1.json | ROSTER.md Nine Souls — Still Soul, Julia Chang body donor (see discrepancy note below). **Measured 2026-11-10** (WH game file): height 175.0 cm, bust 90.6 cm, waist 77.2 cm, hip 91.3 cm, weight est. 67.6 kg |
| Saku Ra | saku-ra-biology-profile-v1.json | ROSTER.md — Idol Soul, Xiaoyu body. **Measured 2026-11-10** from her real roster model (the WH game file named saku-ra is a copy of Sha's model — not used): height 177.3 cm (skeleton anchor), weight est. 78.0 kg; girths not recorded — her export's slice hulls mix width/depth, no trustworthy read |
| Kinpo | kinpo-biology-profile-v1.json | ROSTER-BASE.json — Asuka base. **Measured 2026-11-10** from her roster rigged export (shipped GLB container is corrupt — JSON chunk truncated; read via in-memory repair, geometry bytes untouched): height 175.0 cm, waist 64.6 cm, hip 136.9 cm, weight est. 106.0 kg; bust not recorded (arm-span pose) |
| Waterfall | waterfall-biology-profile-v1.json | ROSTER-BASE.json — Josie base. **Unmeasured** — her game file contains two near-duplicate upper-body shells; every volume route is torso-starved or double-counting, and dedup would be an unverifiable guess. See gaps |
| Awa Pop | awa-pop-biology-profile-v1.json | ROSTER-BASE.json — Nina base. **Measured 2026-11-10** (quantized rigged export, skeleton anchor): height 162.0 cm, bust 124 cm, waist 71 cm, hip 141 cm (upper read — skirt component in slice), weight est. 102.2 kg |
| Nightwolf | nightwolf-biology-profile-v1.json | ROSTER-BASE.json — Julia base. She/her (canon). **Measured 2026-11-10** (WH game file; geometry identical to Zen's file, textures differ): height 175.0 cm, weight est. 67.6 kg. Her roster-attire rigged file has a compressed skeleton — not used |
| Cyborg X | cyborg-x-biology-profile-v1.json | ROSTER-BASE.json — Alisa base. **Unmeasured** — uint16-quantized export whose POSITION accessor is not flagged `normalized`; dequantized it is a spread pose with volumetric shells (divergence volume 0.426 m³); no body-only subset identifiable. See gaps |
| Michiko | michiko-biology-profile-v1.json | ROSTER-BASE.json — Katarina base. **Unmeasured** — game file's body-skin prims are open shells in a spread pose (closed-slice BMI 10.7, impossible); the rigged attire export is internally incoherent (BMI 37.6 at a 0.633 m waist); the two exports disagree fundamentally. See gaps |
| Star | star-biology-profile-v1.json | ROSTER-BASE.json — Christie base. **Measured 2026-11-10** (quantized rigged export, skeleton anchor): height 161.1 cm, bust 134.4 cm, waist 74.5 cm, hip 117.1 cm, neck 41.8 cm, weight est. 81.9 kg |
| Torch | torch-biology-profile-v1.json | ROSTER-BASE.json — Anna base. **Measured 2026-11-10** (WH game file): height 186.3 cm, bust 91.1 cm, waist 72.8 cm, hip 101.2 cm, weight est. 46.0 kg |
| Onyx | onyx-biology-profile-v1.json | WH roster/bf-onyx. Real-person-based — strengthened fictional-parameters disclaimer in file. **Unmeasured** — the roster file is a non-manifold transfer mesh (7,832 of 30,916 edges non-manifold); both volume routes invalid on this geometry. See gaps |
| Theory | theory-biology-profile-v1.json | WH/AshLane character. Real-person-based — strengthened disclaimer in file. **Unmeasured** — models exist in WH (roster/theory attires) but all are the same single unskinned Tripo statue: a horizontal posed fragment, no skeleton, no standing body. See gaps |

Excluded from this rollout (not women): PP props/objects and male
models in `content/models.json` (MrSmith, KirillVolkov, Baigo,
Business Man, KayKit Knight, Yeah boy, and the prop entries), and WH
male-base fighters in ROSTER-BASE.json.

## ROSTER-GAPS — who needs a measurement sheet

A measurement sheet = the mesh-measurement run
(`docs/model-measurements/`) or a `body-measurements/v1` sheet.
Nothing below was invented to fill the gap; the profiles stand on
population sampling, flagged per file.

### No usable sheet — stays on the fallback (10 + Madelyn's mass)

Spooki · Poppy · O'rn (PP) — Waterfall · Cyborg X · Michiko · Onyx ·
Theory (WH) — Daldri · Rahkasa (broken runs below). Madelyn's mass
field also stays on the fallback (height measured). Concrete reason
per character in the sections below; the 2026-11-10 repair measured
every other fallback character whose shipped model yields a coherent
body measurement.

### Broken runs — diagnosed 2026-11-10 (2 of 4 repaired)

- **Kasumi — REPAIRED.** The pack's ~65 outfit prims are mis-skinned
  and explode to ±160 units; the old run measured the explosion
  (0.31 m). Body-only re-run is clean (see inventory row).
- **Wolf Womens — REPAIRED.** “No body tris” was the roster run's
  armature-modifier mesh selection meeting an unskinned part-split
  export; the geometry was always there (see inventory row).
- **Daldri — stays.** Two independent runs agree: the shipped GLB is
  a posed export. Posed extent 2.93 m; head-anchored stature 2.83 m.
  Stature is unrecoverable without re-posing the source (no Blender
  on this VM) and no unposed source exists in the repos.
- **Rahkasa — stays.** The shipped body was exported lying down
  (SFM lineage). A posed supine export cannot yield standing
  stature/girths; no unposed source exists in the repos.

### Partial or unreliable sheets — status after the 2026-11-10 repair

- **Scarlett — RESOLVED.** Remeasure: her stature is genuinely
  228.5 cm (stylised tall figure, inside the mass-model gate); the
  old 240.2 cm flag came from the broken run. Full sheet landed.
- **Yeah!-Chan — RESOLVED.** Scale anchored to the roster Blender
  run's rescaled stature for this same export; full sheet landed.
- **Madelyn — CONFIRMED, mass stays fallback.** Remeasure reproduces
  height 167.5 cm exactly and the same impossible slice weight
  (22.0 kg vs the original 22.7 kg): the shipped GLB body is a thin
  shell that under-represents her volume. Waist/neck/thigh not
  measurable from this file.
- **Spooki / O'rn — posed exports.** Spooki's anthro rig is posed
  (tail-dominated; spine vertices span most of the export extent,
  ankle landmark below the body). O'rn's export is a raised/extended
  pose (extent 2.29 m, volume pose-inflated). Neither yields a
  standing measurement; no unposed sources in the repos.
- **Poppy — model unreachable.** The shipped GLB's meshopt stream is
  corrupt (chunk header claims 169 MB in a 35 MB file); no
  trustworthy geometry extract exists on this VM.
- **Theory — no standing body exists.** All four WH attire sources
  are the same unskinned Tripo statue (horizontal posed fragment,
  0.17 × 0.98 × 0.84 m, no skeleton).
- **Onyx — non-manifold transfer mesh.** 7,832 of 30,916 edges are
  non-manifold; divergence (172 kg) and slice-hull (215 kg) volumes
  disagree and both are invalid on open geometry.
- **Waterfall — duplicate shells.** Two near-duplicate upper-body
  shells (signed volumes +0.112 / +0.097 m³, same centroid) make
  every route either torso-starved (24.7 kg) or double-counting;
  picking a canonical shell would be an unverifiable guess.
- **Cyborg X — unmeasurable quantization.** POSITION accessor is
  uint16 WITHOUT the `normalized` flag; dequantized geometry is a
  spread pose with volumetric shells (0.80–0.90 height band alone
  carries 0.175 m³ of head/hair/gear). Single prim, no part names —
  no body-only subset can be identified.
- **Michiko — exports disagree.** Game-file body-skin prims are open
  shells (no slice reads below 0.58 of height; closed-slice BMI
  10.7). Rigged attire export reads BMI 37.6 at a 0.633 m waist.
  Neither export yields a coherent body measurement.
- **Qhala** — hip (376.1 cm) and neck (92.4 cm) slice perimeters
  geometrically implausible, flagged unreliable in-file.
- **Tobi** — waist/hip raw slices rejected as wrong-landmark.
- **GoldenThumbs** — height under-measured (base mesh has no head);
  waist/neck not measurable.
- **Kiriko / Conduit** — bust (and neck for Conduit) not measurable
  from the mesh; rest of sheet clean.
- **Ann / Studio Female / Astra** — single missing slices (neck /
  waist / waist respectively); rest of sheet clean.

### Roster-source discrepancy (recorded, not silently resolved)

- **Zen** — ROSTER.md names Julia Chang as body donor (female body,
  followed for this rollout); ROSTER-BASE.json lists a Heihachi base.
  One of the two docs is stale; owner-side canon check owed.
