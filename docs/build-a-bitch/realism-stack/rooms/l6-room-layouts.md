# L6c — Room Layouts (CEILING, 2026-11-17)

Assembly data for the six NEW room shells (C-64). All positions in metres, y-up, room
origin = floor centre. Every placed item is a real pulled GLB in `content/props/` —
nothing here is hand-built geometry. Shells are scripted Blender architecture with
ambientCG PBR textures embedded on export (`tools/build_shells.py`). Sizes below are
measured from each GLB's JSON chunk (`measurements.json`), never guessed.

## Bedroom — 5.0 x 3.0 x 4.0 m

| item | file | pos [x,y,z] | rotY | notes |
|---|---|---|---|---|
| GothicBed_01 | content/props/GothicBed_01.glb (on-main (see manifest)) | [-1.2, 0, -0.9] | 0 | headboard to -z wall (already on main) |
| side_table_01 | content/props/side_table_01.glb (0.55x0.5507x0.45 m) | [0.05, 0, -1.7] | 0 | bedside, right of bed (already on main) |
| lampRoundTable | content/props/lampRoundTable.glb (on-main (see manifest)) | [0.05, 0.55, -1.7] | 0 | on nightstand, top y=0.55 (already on main) |
| throw_pillows_01 | content/props/throw_pillows_01.glb (on-main (see manifest)) | [-1.2, 0.45, -1.5] | 0 | on bed, head end — y approx, verify in render (already on main) |
| drawer_cabinet | content/props/drawer_cabinet.glb (1.1411x1.8813x0.4881 m) | [2.2, 0, 0.5] | -90 | dresser against +x wall (L6c, 1.14x1.88x0.49 m) |
| ornate_mirror_01 | content/props/ornate_mirror_01.glb (0.4865x0.7442x0.026 m) | [2.42, 1.6, -0.5] | -90 | wall-mounted +x wall (already on main) |
| modern_ceiling_lamp_01 | content/props/modern_ceiling_lamp_01.glb (0.4316x0.9516x0.4317 m) | [0, 1.83, 0] | 0 | ceiling lamp, origin at ceiling minus 1.17 m lamp height (L6c) |
| potted_plant_04 | content/props/potted_plant_04.glb (0.1679x0.2675x0.1848 m) | [2.2, 0, 1.6] | 0 | corner dressing (L6c, 0.17x0.27x0.18 m) |

## Living — 6.0 x 3.0 x 5.0 m

| item | file | pos [x,y,z] | rotY | notes |
|---|---|---|---|---|
| Sofa_01 | content/props/Sofa_01.glb (on-main (see manifest)) | [0, 0, -2.1] | 0 | against -z wall, faces +z (already on main) |
| sofa_02 | content/props/sofa_02.glb (1.8072x0.7095x0.8178 m) | [-2.1, 0, -1.9] | 30 | second sofa, angled (L6c, 1.81x0.71x0.82 m) |
| modern_coffee_table_01 | content/props/modern_coffee_table_01.glb (0.6x0.39x1.2018 m) | [0, 0, -1.1] | 0 | in front of sofa (already on main) |
| coffee_table_round_01 | content/props/coffee_table_round_01.glb (1.3013x0.491x1.3013 m) | [1.9, 0, 0.6] | 0 | round coffee table (L6c, 1.30 dia) |
| ArmChair_01 | content/props/ArmChair_01.glb (on-main (see manifest)) | [2.4, 0, -1.6] | -35 | angled to coffee table (already on main) |
| side_table_01 | content/props/side_table_01.glb (0.55x0.5507x0.45 m) | [-1.6, 0, -2.2] | 0 | beside sofa (already on main) |
| ceramic_vase_01 | content/props/ceramic_vase_01.glb (on-main (see manifest)) | [-1.6, 0.55, -2.2] | 0 | on side table (already on main) |
| throw_pillows_01 | content/props/throw_pillows_01.glb (on-main (see manifest)) | [-0.4, 0.45, -2.15] | 0 | on sofa — y approx, verify in render (already on main) |
| modern_ceiling_lamp_01 | content/props/modern_ceiling_lamp_01.glb (0.4316x0.9516x0.4317 m) | [0, 1.83, 0] | 0 | ceiling lamp (L6c) |
| potted_plant_04 | content/props/potted_plant_04.glb (0.1679x0.2675x0.1848 m) | [2.7, 0, 2.1] | 0 | corner dressing (L6c) |

## Kitchen — 5.0 x 3.0 x 4.0 m

| item | file | pos [x,y,z] | rotY | notes |
|---|---|---|---|---|
| dining_table | content/props/dining_table.glb (2.2559x0.877x1.3902 m) | [-1.2, 0, -1.2] | 0 | dining table (already on main, 2.26x0.88x1.39 m) |
| dining_chair_02 | content/props/dining_chair_02.glb (0.4336x0.9734x0.5764 m) | [-1.7, 0, -0.35] | 180 | faces table (already on main) |
| dining_chair_02 | content/props/dining_chair_02.glb (0.4336x0.9734x0.5764 m) | [-0.7, 0, -0.35] | 180 | faces table (already on main) |
| modern_wooden_cabinet | content/props/modern_wooden_cabinet.glb (2.44x0.6802x0.6844 m) | [1.2, 0, -1.7] | 0 | low wide cabinet against -z wall (L6c, 2.44x0.68x0.52 m) |
| painted_wooden_cabinet_02 | content/props/painted_wooden_cabinet_02.glb (1.068x3.0043x0.6544 m) | [2.1, 0, 1.2] | -90 | tall cabinet against +x wall (L6c, 1.00x2.57x0.73 m) |
| dishware_plastic_smallPlate_a01 | content/props/dishware_plastic_smallPlate_a01.glb (0.0992x0.0455x0.0992 m) | [-1.7, 0.877, -1.2] | 0 | plate, place setting 1 (GSO, already on main) |
| dishware_bowl_a01 | content/props/dishware_bowl_a01.glb (0.1627x0.0548x0.1627 m) | [-1.7, 0.923, -1.2] | 0 | stacked on plate, plate top 0.923 (GSO) |
| dishware_mug_a01 | content/props/dishware_mug_a01.glb (0.1144x0.08x0.0902 m) | [-0.7, 0.912, -1.2] | 0 | y offset: mug origin mid-height, bbox y -0.035..0.045 (GSO) |
| dishware_cup_tea_a01 | content/props/dishware_cup_tea_a01.glb (0.1188x0.1019x0.0842 m) | [-1.7, 0.877, -0.8] | 0 | place setting 2 (GSO) |
| dishware_glass_8oz_a01 | content/props/dishware_glass_8oz_a01.glb (0.0662x0.1004x0.0662 m) | [-0.7, 0.877, -0.8] | 0 | place setting 2 (GSO) |
| food_beverage_beerBottle_a01 | content/props/food_beverage_beerBottle_a01.glb (0.06x0.2215x0.06 m) | [-1.2, 0.877, -1.2] | 0 | table centre (GSO) |
| modern_ceiling_lamp_01 | content/props/modern_ceiling_lamp_01.glb (0.4316x0.9516x0.4317 m) | [0, 1.83, 0.1] | 0 | ceiling lamp over island (L6c) |

## Street — 20.0 x 3.0 x 8.0 m

| item | file | pos [x,y,z] | rotY | notes |
|---|---|---|---|---|
| street_lamp_01 | content/props/street_lamp_01.glb (0.7043x3.8706x0.3865 m) | [-6, 0, 3.3] | 0 | on north sidewalk (L6c, 3.87 m tall) |
| street_lamp_01 | content/props/street_lamp_01.glb (0.7043x3.8706x0.3865 m) | [6, 0, -3.3] | 0 | on south sidewalk (L6c) |
| modular_street_seating | content/props/modular_street_seating.glb (1.8624x0.7334x1.1694 m) | [0.2, 0, 3.3] | 0 | on north sidewalk; origin offset x -0.19, centred by +0.2 (L6c, 4.34 m) |
| rollershutter_door | content/props/rollershutter_door.glb (1.08x2.4x0.3001 m) | [-1.0, 0, -3.85] | 0 | in facade_s shopfront gap; origin offset x +1.0, spans -1.54..1.54 (L6c) |
| Barrel_01 | content/props/Barrel_01.glb (0.563x0.88x0.563 m) | [-8, 0, 3.3] | 0 | north sidewalk (L6c) |
| Barrel_01 | content/props/Barrel_01.glb (0.563x0.88x0.563 m) | [8.5, 0, -3.3] | 0 | south sidewalk (L6c) |
| potted_plant_04 | content/props/potted_plant_04.glb (0.1679x0.2675x0.1848 m) | [9, 0, 3.3] | 0 | north sidewalk corner (L6c) |

## Store — 6.0 x 3.4 x 5.0 m

| item | file | pos [x,y,z] | rotY | notes |
|---|---|---|---|---|
| Shelf_01 | content/props/Shelf_01.glb (1.0034x2.0803x0.257 m) | [-2.8, 0, -1.0] | 90 | against west wall (L6c, 1.00x2.08x0.26 m) |
| Shelf_01 | content/props/Shelf_01.glb (1.0034x2.0803x0.257 m) | [-2.8, 0, 0.8] | 90 | against west wall (L6c) |
| GothicCabinet_01 | content/props/GothicCabinet_01.glb (1.7191x2.8096x1.0156 m) | [2.3, 0, -1.8] | -90 | display cabinet against east wall (L6c, 1.72x2.36x1.13 m) |
| wooden_bookshelf_worn | content/props/wooden_bookshelf_worn.glb (1.374x2.0634x0.5813 m) | [2.6, 0, 1.0] | -90 | against east wall (already on main) |
| Barrel_01 | content/props/Barrel_01.glb (0.563x0.88x0.563 m) | [-2.5, 0, 2.0] | 0 | shop barrel (L6c) |
| Barrel_01 | content/props/Barrel_01.glb (0.563x0.88x0.563 m) | [2.5, 0, 2.0] | 0 | shop barrel (L6c) |
| modern_ceiling_lamp_01 | content/props/modern_ceiling_lamp_01.glb (0.4316x0.9516x0.4317 m) | [0, 2.23, 0] | 0 | ceiling lamp, ceiling 3.4 m (L6c) |

## Hallway — 8.0 x 2.8 x 1.6 m

| item | file | pos [x,y,z] | rotY | notes |
|---|---|---|---|---|
| hanging_industrial_lamp | content/props/hanging_industrial_lamp.glb (0.5496x1.3554x0.5496 m) | [-2, 2.8, 0] | 0 | hangs from ceiling, origin at top, lamp 1.46..2.80 (L6c) |
| hanging_industrial_lamp | content/props/hanging_industrial_lamp.glb (0.5496x1.3554x0.5496 m) | [2, 2.8, 0] | 0 | hangs from ceiling (L6c) |
| ornate_mirror_01 | content/props/ornate_mirror_01.glb (0.4865x0.7442x0.026 m) | [0, 1.6, 0.72] | 180 | on +z wall, faces -z into hall (already on main) |
| potted_plant_04 | content/props/potted_plant_04.glb (0.1679x0.2675x0.1848 m) | [3.6, 0, 0.45] | 0 | end of hall (L6c) |
