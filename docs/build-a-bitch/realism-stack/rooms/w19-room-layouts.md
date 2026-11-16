# W19 — Room Layouts (CEILING Phase 3, 2026-11-16)

Assembly data for the dressed rooms. All positions in metres, y-up, room
origin = floor centre. Every placed item is a real pulled GLB already in
`content/props/` — nothing here is hand-built geometry. Room shells for
bedroom/living room do not exist yet (no film shell, no whole-room pull);
the proof renders use a plain floor-plane scaffold, labelled as such, NOT a
shipped asset. Bathroom shell is the film's `room-bathroom.glb` (queue chat
lands it); its v2 fixtures are Sketchfab-gated (see W19-SKETCHFAB-STAGED.md).

## Bedroom — 6.0 x 3.0 x 5.0 m (new room, no film shell)

| item | file | pos [x,y,z] | rotY | notes |
|---|---|---|---|---|
| GothicBed_01 | content/props/GothicBed_01.glb (in-repo, 1.49x1.53x2.04 m) | [-1.2, 0, -1.3] | 0 | headboard to -z wall |
| painted_wooden_nightstand | content/props/painted_wooden_nightstand.glb (W19, 0.50x0.62x0.51 m) | [0.05, 0, -2.2] | 0 | bedside, right of bed |
| lampRoundTable | content/props/lampRoundTable.glb (in-repo, 0.15x0.31x0.18 m) | [0.05, 0.62, -2.2] | 0 | on nightstand (top y=0.62) |
| throw_pillows_01 | content/props/throw_pillows_01.glb (in-repo, 0.58x0.42x0.45 m) | [-1.2, 0.45, -1.9] | 0 | on bed, head end (y approx — verify in render) |
| ornate_mirror_01 | content/props/ornate_mirror_01.glb (W19, 0.49x0.74x0.03 m) | [2.97, 1.6, -0.5] | -90 | wall-mounted, +x wall |
| wooden_bookshelf_worn | content/props/wooden_bookshelf_worn.glb (W19, 1.37x2.06x0.58 m) | [2.65, 0, 1.2] | -90 | against +x wall |
| potted_plant_01 | content/props/potted_plant_01.glb (W19, 0.59x1.35x0.63 m) | [2.5, 0, 2.0] | 0 | corner dressing |

## Living room — 7.0 x 3.0 x 6.0 m (new room, no film shell)

| item | file | pos [x,y,z] | rotY | notes |
|---|---|---|---|---|
| Sofa_01 | content/props/Sofa_01.glb (in-repo, 1.57x0.80x0.66 m) | [0, 0, -2.5] | 0 | against -z wall, faces +z |
| modern_coffee_table_01 | content/props/modern_coffee_table_01.glb (W19, 0.60x0.39x1.20 m) | [0, 0, -1.3] | 0 | in front of sofa |
| ArmChair_01 | content/props/ArmChair_01.glb (in-repo, 0.85x1.07x0.77 m) | [2.3, 0, -1.6] | -35 | angled to coffee table |
| Rockingchair_01 | content/props/Rockingchair_01.glb (in-repo, 0.71x0.99x0.83 m) | [-2.3, 0, -1.0] | 30 | angled to coffee table |
| side_table_01 | content/props/side_table_01.glb (W19, 0.55x0.55x0.45 m) | [-1.6, 0, -2.5] | 0 | beside sofa |
| ceramic_vase_01 | content/props/ceramic_vase_01.glb (in-repo, 0.20x0.40x0.20 m) | [-1.6, 0.55, -2.5] | 0 | on side table (top y=0.55) |
| throw_pillows_01 | content/props/throw_pillows_01.glb (in-repo) | [-0.4, 0.45, -2.55] | 0 | on sofa (y approx — verify in render) |
| bookcaseOpen | content/props/bookcaseOpen.glb (in-repo, 0.40x0.88x0.25 m) | [3.3, 0, 0.8] | -90 | against +x wall |

Gap noted: living room has no floor lamp in this pull (only one lampRoundTable
exists and it is in the bedroom). Catalogue candidate for a follow-up pull:
Poly Haven `industrial_pipe_lamp` / `modern_ceiling_lamp_01` (CC0).

## Dining, dressed — film room + real tableware

Standalone proof uses the in-repo `dining_table` (2.26x0.88x1.39 m) at origin;
the film `room-dining.glb` (9.0x3.4x9.0 m) is rendered as-is for context.
Tabletop y = 0.877.

| item | file | pos [x,y,z] | rotY | notes |
|---|---|---|---|---|
| dining_table | content/props/dining_table.glb (in-repo) | [0, 0, 0] | 0 | — |
| dining_chair_02 | content/props/dining_chair_02.glb (in-repo) | [0.5, 0, 1.05] | 180 | faces table |
| dining_chair_02 | content/props/dining_chair_02.glb (in-repo) | [-0.5, 0, -1.05] | 0 | faces table |
| dishware_plastic_smallPlate_a01 | content/props/dishware_plastic_smallPlate_a01.glb (W19 GSO, 0.10 m) | [0.5, 0.877, 0.3] | 0 | plate, place setting 1 |
| dishware_bowl_a01 | content/props/dishware_bowl_a01.glb (W19 GSO, 0.16 m) | [0.5, 0.923, 0.3] | 0 | stacked on plate (plate top 0.923) |
| dishware_mug_a01 | content/props/dishware_mug_a01.glb (W19 GSO, 0.11 m) | [-0.5, 0.912, 0.3] | 0 | y offset: mug origin is mid-height (bbox y -0.035..0.045) |
| dishware_cup_tea_a01 | content/props/dishware_cup_tea_a01.glb (W19 GSO, 0.12 m) | [0.5, 0.877, -0.35] | 0 | place setting 2 |
| dishware_glass_8oz_a01 | content/props/dishware_glass_8oz_a01.glb (W19 GSO, 0.07 m) | [-0.5, 0.877, -0.35] | 0 | place setting 2 |
| food_beverage_beerBottle_a01 | content/props/food_beverage_beerBottle_a01.glb (W19 GSO, 0.22 m) | [0, 0.877, 0] | 0 | table centre |

## Bathroom v2 — PLAN (fixtures gated, shell stays)

Current `room-bathroom.glb` (8.0x3.2x8.0 m, 12 meshes) has NO toilet, tub,
shower, or toilet paper. v2 REPLACES the primitive fixture set with real
fixtures (coordinator decision, W19 step 5); the room shell stays. Fixture
placements below are provisional — exact positions confirmed against each
fixture's measured bbox at pull time (Sketchfab models arrive at arbitrary
scale; measure, then place). Staged fixtures: see W19-SKETCHFAB-STAGED.md.

| fixture | staged model | provisional pos | notes |
|---|---|---|---|
| toilet | Toilet (hippostance, CC BY, 10,492 tris) — primary; Dirty Toilet (shedmon, CC BY, 3,038 tris) — alternate | [-2.5, 0, -3.0] | against -z wall |
| bathtub | Bathtub (roughdominator, CC BY, 8,639 tris) | [3.0, 0, 0] rotY -90 | along +x wall |
| shower | Shower Cabin (Heliona, CC BY, 30,434 tris) | [3.0, 0, -3.0] | corner |
| toilet-paper roll | CC0 - Toilet Paper Roll (plaggy, CC BY per API licence field, 456 tris) | [-3.2, 1.0, -2.6] | wall beside toilet |
| sink (keep/replace) | existing primitive vanity+sink stays until a real sink pull lands | — | Bath with sink (patrakeevasveta, CC BY, 4,464 tris) is the staged replacement candidate |

## Measurement table (world-space bbox, three.js Box3 at conversion/load)

Poly Haven GLBs converted headless with three r147 GLTFExporter {binary:true},
1K textures, md5-verified at download. GSO GLBs are the HF mirror files
as-downloaded (Draco + WebP). Full sha256/tris in `measurements.json` (lane workdir).

| prop | tris | size [x,y,z] m | bytes |
|---|---|---|---|
| painted_wooden_nightstand | 470 | 0.50 x 0.62 x 0.51 | 794,704 |
| modern_coffee_table_01 | 4,504 | 0.60 x 0.39 x 1.20 | 604,028 |
| side_table_01 | 2,756 | 0.55 x 0.55 x 0.45 | 552,728 |
| ornate_mirror_01 | 14,246 | 0.49 x 0.74 x 0.03 | 710,140 |
| potted_plant_01 | 176,226 | 0.59 x 1.35 x 0.63 | 6,465,972 |
| wooden_bookshelf_worn | 10,106 | 1.37 x 2.06 x 0.58 | 1,334,964 |
| dishware_mug_a01 | 11,876 | 0.11 x 0.08 x 0.09 | 161,552 |
| dishware_bowl_a01 | 11,008 | 0.16 x 0.05 x 0.16 | 208,848 |
| dishware_cup_tea_a01 | 6,760 | 0.12 x 0.10 x 0.08 | 115,872 |
| dishware_glass_8oz_a01 | 11,520 | 0.07 x 0.10 x 0.07 | 34,556 |
| dishware_plastic_smallPlate_a01 | 18,160 | 0.10 x 0.05 x 0.10 | 66,584 |
| food_beverage_beerBottle_a01 | 8,856 | 0.06 x 0.22 x 0.06 | 122,192 |
