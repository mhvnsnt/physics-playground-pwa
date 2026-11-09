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
| Scarlett | scarlett-biology-profile-v1.json | Partial sheet: waist 36.9 in, hip 47.2 in, thigh 26.6 in clean; height/bust/weight unusable — see gaps |
| Madelyn | madelyn-biology-profile-v1.json | Mesh sheet: height 167.5 cm, bust 25.4 in, hip 24.6 in; weight est. implausible, not used — see gaps |
| Lae'zel | lae-zel-biology-profile-v1.json | Mesh sheet (lae-zel-female): height 182.2 cm, bust 77.7 cm, waist 70.5 cm, hip 102.1 cm, weight est. 45.1 kg |
| Jessy 2.0 | jessy-2-0-biology-profile-v1.json | Mesh sheet: height 132.4 cm, bust 130.2 cm, waist 118.7 cm, hip 163.5 cm, weight est. 118.0 kg (stylised proportions, as recorded) |
| Yeah!-Chan | yeah-chan-biology-profile-v1.json | Sheet exists (yeahgal) but scale unnormalised — see gaps |
| Spooki | spooki-biology-profile-v1.json | **None** — GLB only. Unmeasured |
| Essi | essi-biology-profile-v1.json | **None** — content profile is jiggle-format only. Unmeasured |
| Poppy | poppy-biology-profile-v1.json | **None** — content profile is jiggle-format only. Unmeasured |
| Qhala | qhala-biology-profile-v1.json | Mesh sheet: height 179.7 cm, bust 72.0 cm, waist 102.0 cm, weight est. 122.3 kg; hip/neck slices implausible — see gaps. (qhala-complete = same woman) |
| Lestya | lestya-biology-profile-v1.json | **None** — jiggle-format only; “206 cm” is a manifest note, not a measurement. Unmeasured |
| BioFemale | biofemale-biology-profile-v1.json | **None** — jiggle-format only. Unmeasured. Genesis 8 Female base body |
| Succubus | succubus-biology-profile-v1.json | **None** — jiggle-format only. Unmeasured |
| Kiriko | kiriko-biology-profile-v1.json | Mesh sheet (kiriko-original): height 181.3 cm, waist 38.1 in, hip 66.1 in, thigh 33.7 in, weight est. 106.1 kg; bust not measurable. (kiriko full = same woman) |
| Conduit | conduit-biology-profile-v1.json | Mesh sheet: height 188.8 cm, waist 31.4 in, hip 41.7 in, thigh 28.4 in, weight est. 104.9 kg; bust/neck not measurable. Genesis 8 Female source |
| GoldenThumbs | goldenthumbs-biology-profile-v1.json | Mesh sheet: bust 38.5 in, hip 40.8 in, thigh 29.6 in, weight est. 29.9 kg; height under-measured (headless base mesh), waist/neck not measurable |
| O'rn | o-rn-biology-profile-v1.json | **No sheet** — jiggle size factors + massScale 1.6 (largest/heaviest of the intake ten) are her only on-file size data. Unmeasured |
| Daldri | daldri-biology-profile-v1.json | Measurement run on file but **no usable figures** — see gaps. Unmeasured |
| Astra | astra-biology-profile-v1.json | Mesh sheet: height 206.2 cm, bust 30.3 in, hip 39.1 in, thigh 23.8 in, weight est. 41.5 kg; waist not measurable |
| Rahkasa | rahkasa-biology-profile-v1.json | Measurement run errored (“no body tris”) — **no figures**. Unmeasured |
| Melanie Hazelton | melanie-hazelton-biology-profile-v1.json | Mesh sheet: height 183.6 cm, bust 31.7 in, waist 29.1 in, hip 41.1 in, thigh 19.2 in; weight est. 171.8 kg cited as-recorded with the sheet’s ±20 % multi-layer caveat |
| Kasumi | kasumi-biology-profile-v1.json | Measurement run on file but **no usable figures** (raw height 0.31 m). Unmeasured |
| Chun-li Summer | chun-li-summer-biology-profile-v1.json | Mesh sheet: height 178.6 cm, bust 30.1 in, waist 27.4 in, hip 36.7 in, thigh 21.1 in, weight est. 37.0 kg |
| Ann | ann-biology-profile-v1.json | Mesh sheet: height 149.5 cm, bust 35.8 in, waist 24.5 in, hip 36.0 in, thigh 26.5 in, weight est. 31.2 kg; neck not measurable |
| Studio Female | studio-female-biology-profile-v1.json | Mesh sheet: height 163.9 cm, bust 30.0 in, hip 31.1 in, thigh 20.4 in, weight est. 27.0 kg; waist not measurable. Female base body — profile inherited by characters built on it |
| Build-A-Bod Female | build-a-bod-female-biology-profile-v1.json | Mesh sheet: height 180.2 cm, bust 28.3 in, waist 26.2 in, hip 37.0 in, weight est. 40.9 kg. Female base body (inheritance as above) |
| Wolf Womens | wolf-womens-biology-profile-v1.json | Measurement run errored (“no body tris”) — **no figures**; clean body mesh / fresh Rigify fit owed. Unmeasured |

### Western Heart roster (13)

All 13 are UNMEASURED (no PP measurement sheet exists for any WH
fighter) — population-sampled seeds; sheet owed for each.

| Woman | Profile file | Roster source |
|---|---|---|
| Sha | sha-biology-profile-v1.json | ROSTER.md Nine Souls — Sand Soul, Xiaoyu body |
| Zen | zen-biology-profile-v1.json | ROSTER.md Nine Souls — Still Soul, Julia Chang body donor (see discrepancy note below) |
| Saku Ra | saku-ra-biology-profile-v1.json | ROSTER.md — Idol Soul, Xiaoyu body |
| Kinpo | kinpo-biology-profile-v1.json | ROSTER-BASE.json — Asuka base |
| Waterfall | waterfall-biology-profile-v1.json | ROSTER-BASE.json — Josie base |
| Awa Pop | awa-pop-biology-profile-v1.json | ROSTER-BASE.json — Nina base |
| Nightwolf | nightwolf-biology-profile-v1.json | ROSTER-BASE.json — Julia base. She/her (canon) |
| Cyborg X | cyborg-x-biology-profile-v1.json | ROSTER-BASE.json — Alisa base |
| Michiko | michiko-biology-profile-v1.json | ROSTER-BASE.json — Katarina base |
| Star | star-biology-profile-v1.json | ROSTER-BASE.json — Christie base |
| Torch | torch-biology-profile-v1.json | ROSTER-BASE.json — Anna base |
| Onyx | onyx-biology-profile-v1.json | WH roster/bf-onyx. Real-person-based — strengthened fictional-parameters disclaimer in file |
| Theory | theory-biology-profile-v1.json | WH/AshLane character. Real-person-based — strengthened disclaimer in file |

Excluded from this rollout (not women): PP props/objects and male
models in `content/models.json` (MrSmith, KirillVolkov, Baigo,
Business Man, KayKit Knight, Yeah boy, and the prop entries), and WH
male-base fighters in ROSTER-BASE.json.

## ROSTER-GAPS — who needs a measurement sheet

A measurement sheet = the mesh-measurement run
(`docs/model-measurements/`) or a `body-measurements/v1` sheet.
Nothing below was invented to fill the gap; the profiles stand on
population sampling, flagged per file.

### No sheet at all (20)

Spooki · Essi · Poppy · Lestya · BioFemale · Succubus · O'rn (PP) —
Sha · Zen · Saku Ra · Kinpo · Waterfall · Awa Pop · Nightwolf ·
Cyborg X · Michiko · Star · Torch · Onyx · Theory (WH — all 13).

### Sheet run exists but returned no usable figures — re-measurement owed (4)

- **Daldri** — raw height 2.93 m (outside adult range), circumference
  slices not clean, weight null.
- **Rahkasa** — run error: “no body tris” for rahkasa_phone.glb.
- **Kasumi** — raw height 0.31 m (file scale broken), slices not
  clean, weight null.
- **Wolf Womens** — run error: “no body tris”; needs a clean body
  mesh / fresh Rigify fit before measuring.

### Partial or unreliable sheets — targeted re-measure owed

- **Scarlett** — height raw 240.2 cm flagged not_measurable, bust
  slice not clean, weight null. Waist/hip/thigh are clean.
- **Madelyn** — weight estimate 22.7 kg implausible at 167.5 cm
  (recorded, not used); waist/neck/thigh not measurable.
- **Yeah!-Chan** — sheet scale unnormalised (raw height 4.86 units);
  rescaled re-measure owed before any absolute figure is used.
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
