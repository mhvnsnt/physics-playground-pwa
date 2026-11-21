/* generated from content/props.json — do not hand-edit. */
window.PROPS_DATA = {
  "generated_from": "batch2-manifest.json (model-intake) via tools/build-collection-data.py — do not hand-edit",
  "groups": [
    {
      "class": "rigid",
      "label": "Rigid",
      "solver": "Rapier dynamic rigid body, box collider from bounding box",
      "profile": {
        "density": 600,
        "friction": 0.7,
        "restitution": 0.08,
        "linearDamping": 0.05,
        "angularDamping": 0.4
      }
    },
    {
      "class": "soft",
      "label": "Soft",
      "solver": "Rapier dynamic body with soft solver profile (low density, high damping, springy restitution). Deformable XPBD proxy is a follow-up; pillows double as cloth-like drape tests.",
      "profile": {
        "density": 220,
        "friction": 0.9,
        "restitution": 0.32,
        "linearDamping": 1.1,
        "angularDamping": 1.6
      }
    },
    {
      "class": "container",
      "label": "Container",
      "solver": "Rapier rigid shell + fluid-fill proxy point (pairs with the Funnel lab's fluid matrix)",
      "profile": {
        "density": 380,
        "friction": 0.5,
        "restitution": 0.15,
        "linearDamping": 0.1,
        "angularDamping": 0.6,
        "fluidProxy": true
      }
    },
    {
      "class": "fracture",
      "label": "Fracture",
      "solver": "Rapier rigid until impact force passes breakImpulse, then fracture swap to shards. The two ceramics are a matched threshold-comparison pair.",
      "profile": {
        "density": 520,
        "friction": 0.6,
        "restitution": 0.05,
        "linearDamping": 0.05,
        "angularDamping": 0.4
      }
    }
  ],
  "props": [
    {
      "name": "dining_table",
      "label": "Dining Table",
      "author": "Aron Łyczek",
      "license": "CC0 (Poly Haven)",
      "source_url": "https://polyhaven.org/a/dining_table",
      "intended_test": "flat-surface stacking, standing/collision footprint, multi-prop piles",
      "file": "content/props/dining_table.glb",
      "physics_class": "rigid"
    },
    {
      "name": "dining_chair_02",
      "label": "Dining Chair 02",
      "author": "James Ray Cock",
      "license": "CC0 (Poly Haven)",
      "source_url": "https://polyhaven.org/a/dining_chair_02",
      "intended_test": "throwing + toppling torque, leg-vs-floor contacts",
      "file": "content/props/dining_chair_02.glb",
      "physics_class": "rigid"
    },
    {
      "name": "barrel_03",
      "label": "Barrel 03",
      "author": "Serhii Khromov",
      "license": "CC0 (Poly Haven)",
      "source_url": "https://polyhaven.org/a/barrel_03",
      "intended_test": "rolling dynamics, cylinder stacking, knock-over chains",
      "file": "content/props/barrel_03.glb",
      "physics_class": "rigid"
    },
    {
      "name": "Rockingchair_01",
      "label": "Rocking Chair 01",
      "author": "Jorge Camacho",
      "license": "CC0 (Poly Haven)",
      "source_url": "https://polyhaven.org/a/Rockingchair_01",
      "intended_test": "oscillation/rocking decay — spring-fit comparison against chair rocking curves",
      "file": "content/props/Rockingchair_01.glb",
      "physics_class": "rigid",
      "spare": true
    },
    {
      "name": "brass_vase_01",
      "label": "Brass Vase 01",
      "author": "Rico Cilliers",
      "license": "CC0 (Poly Haven)",
      "source_url": "https://polyhaven.org/a/brass_vase_01",
      "intended_test": "dense small rigid: ballistics + high-mass-small-volume throws",
      "file": "content/props/brass_vase_01.glb",
      "physics_class": "rigid",
      "spare": true
    },
    {
      "name": "bookcaseOpen",
      "label": "bookcaseOpen",
      "author": "Kenney",
      "license": "CC0",
      "source_url": "https://kenney.nl/assets/furniture-kit",
      "intended_test": "shelf stacking, tall rigid footprint, book-nook dressing",
      "file": "content/props/bookcaseOpen.glb",
      "physics_class": "rigid"
    },
    {
      "name": "chair",
      "label": "chair",
      "author": "Kenney",
      "license": "CC0",
      "source_url": "https://kenney.nl/assets/furniture-kit",
      "intended_test": "seating footprint, tip-over and stacking tests",
      "file": "content/props/chair.glb",
      "physics_class": "rigid"
    },
    {
      "name": "lampRoundTable",
      "label": "lampRoundTable",
      "author": "Kenney",
      "license": "CC0",
      "source_url": "https://kenney.nl/assets/furniture-kit",
      "intended_test": "small rigid prop, knock-over tests",
      "file": "content/props/lampRoundTable.glb",
      "physics_class": "rigid"
    },
    {
      "name": "bedDouble",
      "label": "bedDouble",
      "author": "Kenney",
      "license": "CC0",
      "source_url": "https://kenney.nl/assets/furniture-kit",
      "intended_test": "large flat rigid platform, character-on-furniture staging",
      "file": "content/props/bedDouble.glb",
      "physics_class": "rigid"
    },
    {
      "name": "painted_wooden_nightstand",
      "label": "Painted Wooden Nightstand",
      "author": "Kirill Sannikov",
      "license": "CC0 (Poly Haven)",
      "source_url": "https://polyhaven.org/a/painted_wooden_nightstand",
      "intended_test": "bedroom dressing: bedside rigid, drawer-front contact",
      "file": "content/props/painted_wooden_nightstand.glb",
      "physics_class": "rigid"
    },
    {
      "name": "modern_coffee_table_01",
      "label": "Modern Coffee Table 01",
      "author": "Amin",
      "license": "CC0 (Poly Haven)",
      "source_url": "https://polyhaven.org/a/modern_coffee_table_01",
      "intended_test": "living-room dressing: low rigid tabletop, drink/food placement surface",
      "file": "content/props/modern_coffee_table_01.glb",
      "physics_class": "rigid"
    },
    {
      "name": "side_table_01",
      "label": "Side Table 01",
      "author": "James Ray Cock",
      "license": "CC0 (Poly Haven)",
      "source_url": "https://polyhaven.org/a/side_table_01",
      "intended_test": "living-room/bedroom dressing: small rigid side surface, lamp + vase stand",
      "file": "content/props/side_table_01.glb",
      "physics_class": "rigid"
    },
    {
      "name": "ornate_mirror_01",
      "label": "Ornate Mirror 01",
      "author": "James Ray Cock",
      "license": "CC0 (Poly Haven)",
      "source_url": "https://polyhaven.org/a/ornate_mirror_01",
      "intended_test": "bedroom/living-room dressing: wall-mounted rigid, 0.49x0.74 m",
      "file": "content/props/ornate_mirror_01.glb",
      "physics_class": "rigid"
    },
    {
      "name": "potted_plant_01",
      "label": "Potted Plant 01",
      "author": "Rico Cilliers",
      "license": "CC0 (Poly Haven)",
      "source_url": "https://polyhaven.org/a/potted_plant_01",
      "intended_test": "room dressing: tall rigid plant, 1.34 m — HEAVY: 176,226 tris, 6.4 MB GLB (source geometry as-is)",
      "file": "content/props/potted_plant_01.glb",
      "physics_class": "rigid"
    },
    {
      "name": "wooden_bookshelf_worn",
      "label": "Wooden Bookshelf (Worn)",
      "author": "Ulan Cabanilla",
      "license": "CC0 (Poly Haven)",
      "source_url": "https://polyhaven.org/a/wooden_bookshelf_worn",
      "intended_test": "living-room/bedroom dressing: tall rigid shelf, 1.37x2.06 m, book/prop stacking",
      "file": "content/props/wooden_bookshelf_worn.glb",
      "physics_class": "rigid"
    },
    {
      "name": "dishware_plastic_smallPlate_a01",
      "label": "Small Plate (GSO scan)",
      "author": "Google LLC (Google Scanned Objects)",
      "license": "CC BY 4.0",
      "source_url": "https://huggingface.co/datasets/g-ronimo/objects",
      "intended_test": "dining dressing: real scanned small plate, rigid, 0.10 m",
      "file": "content/props/dishware_plastic_smallPlate_a01.glb",
      "physics_class": "rigid"
    },
    {
      "name": "drawer_cabinet",
      "label": "Drawer Cabinet",
      "author": "Ulan Cabanilla",
      "license": "CC0 (Poly Haven)",
      "source_url": "https://polyhaven.org/a/drawer_cabinet",
      "intended_test": "bedroom dresser: standing/collision footprint",
      "file": "content/props/drawer_cabinet.glb",
      "physics_class": "rigid"
    },
    {
      "name": "modern_ceiling_lamp_01",
      "label": "Modern Ceiling Lamp 01",
      "author": "James Ray Cock",
      "license": "CC0 (Poly Haven)",
      "source_url": "https://polyhaven.org/a/modern_ceiling_lamp_01",
      "intended_test": "ceiling lamp: hanging mount, room lighting dressing",
      "file": "content/props/modern_ceiling_lamp_01.glb",
      "physics_class": "rigid"
    },
    {
      "name": "potted_plant_04",
      "label": "Potted Plant 04",
      "author": "James Ray Cock",
      "license": "CC0 (Poly Haven)",
      "source_url": "https://polyhaven.org/a/potted_plant_04",
      "intended_test": "small plant dressing: corner placement, collision footprint",
      "file": "content/props/potted_plant_04.glb",
      "physics_class": "rigid"
    },
    {
      "name": "sofa_02",
      "label": "Sofa 02",
      "author": "Kirill Sannikov",
      "license": "CC0 (Poly Haven)",
      "source_url": "https://polyhaven.org/a/sofa_02",
      "intended_test": "second sofa: seating/collision footprint, living-room layout",
      "file": "content/props/sofa_02.glb",
      "physics_class": "rigid"
    },
    {
      "name": "coffee_table_round_01",
      "label": "Coffee Table (Round) 01",
      "author": "Ulan Cabanilla",
      "license": "CC0 (Poly Haven)",
      "source_url": "https://polyhaven.org/a/coffee_table_round_01",
      "intended_test": "round coffee table: flat-surface stacking, collision footprint",
      "file": "content/props/coffee_table_round_01.glb",
      "physics_class": "rigid"
    },
    {
      "name": "modern_wooden_cabinet",
      "label": "Modern Wooden Cabinet",
      "author": "Patrik Pangerl",
      "license": "CC0 (Poly Haven)",
      "source_url": "https://polyhaven.org/a/modern_wooden_cabinet",
      "intended_test": "kitchen low cabinet: standing/collision footprint",
      "file": "content/props/modern_wooden_cabinet.glb",
      "physics_class": "rigid"
    },
    {
      "name": "painted_wooden_cabinet_02",
      "label": "Painted Wooden Cabinet 02",
      "author": "Kirill Sannikov",
      "license": "CC0 (Poly Haven)",
      "source_url": "https://polyhaven.org/a/painted_wooden_cabinet_02",
      "intended_test": "tall kitchen cabinet: standing/collision footprint",
      "file": "content/props/painted_wooden_cabinet_02.glb",
      "physics_class": "rigid"
    },
    {
      "name": "street_lamp_01",
      "label": "Street Lamp 01",
      "author": "Josh Dean",
      "license": "CC0 (Poly Haven)",
      "source_url": "https://polyhaven.org/a/street_lamp_01",
      "intended_test": "street lamp: tall standing prop, sidewalk placement",
      "file": "content/props/street_lamp_01.glb",
      "physics_class": "rigid"
    },
    {
      "name": "modular_street_seating",
      "label": "Modular Street Seating",
      "author": "Stuart Attenborrow",
      "license": "CC0 (Poly Haven)",
      "source_url": "https://polyhaven.org/a/modular_street_seating",
      "intended_test": "street seating: long bench, sidewalk collision",
      "file": "content/props/modular_street_seating.glb",
      "physics_class": "rigid"
    },
    {
      "name": "rollershutter_door",
      "label": "Rollershutter Door",
      "author": "MP",
      "license": "CC0 (Poly Haven)",
      "source_url": "https://polyhaven.org/a/rollershutter_door",
      "intended_test": "shop shutter door: facade placement, doorway scale reference",
      "file": "content/props/rollershutter_door.glb",
      "physics_class": "rigid"
    },
    {
      "name": "Shelf_01",
      "label": "Shelf 01",
      "author": "Gabriel Radić",
      "license": "CC0 (Poly Haven)",
      "source_url": "https://polyhaven.org/a/Shelf_01",
      "intended_test": "shop shelving: standing/collision footprint",
      "file": "content/props/Shelf_01.glb",
      "physics_class": "rigid"
    },
    {
      "name": "GothicCabinet_01",
      "label": "Gothic Cabinet 01",
      "author": "Kirill Sannikov",
      "license": "CC0 (Poly Haven)",
      "source_url": "https://polyhaven.org/a/GothicCabinet_01",
      "intended_test": "display cabinet: standing/collision footprint, store layout",
      "file": "content/props/GothicCabinet_01.glb",
      "physics_class": "rigid"
    },
    {
      "name": "Barrel_01",
      "label": "Barrel 01",
      "author": "Jorge Camacho",
      "license": "CC0 (Poly Haven)",
      "source_url": "https://polyhaven.org/a/Barrel_01",
      "intended_test": "shop/street barrel: rolling/collision footprint",
      "file": "content/props/Barrel_01.glb",
      "physics_class": "rigid"
    },
    {
      "name": "hanging_industrial_lamp",
      "label": "Hanging Industrial Lamp",
      "author": "Kuutti Siitonen",
      "license": "CC0 (Poly Haven)",
      "source_url": "https://polyhaven.org/a/hanging_industrial_lamp",
      "intended_test": "hallway hanging lamp: ceiling mount, corridor dressing",
      "file": "content/props/hanging_industrial_lamp.glb",
      "physics_class": "rigid"
    },
    {
      "name": "Sofa_01",
      "label": "Sofa 01",
      "author": "Kirill Sannikov",
      "license": "CC0 (Poly Haven)",
      "source_url": "https://polyhaven.org/a/Sofa_01",
      "intended_test": "seating collision, soft landing absorption, body-vs-cushion contact",
      "file": "content/props/Sofa_01.glb",
      "physics_class": "soft"
    },
    {
      "name": "ArmChair_01",
      "label": "Armchair 01",
      "author": "Kirill Sannikov",
      "license": "CC0 (Poly Haven)",
      "source_url": "https://polyhaven.org/a/ArmChair_01",
      "intended_test": "single-seat containment, seated pose contact, push/slide friction",
      "file": "content/props/ArmChair_01.glb",
      "physics_class": "soft"
    },
    {
      "name": "GothicBed_01",
      "label": "Gothic Bed 01",
      "author": "Kirill Sannikov",
      "license": "CC0 (Poly Haven)",
      "source_url": "https://polyhaven.org/a/GothicBed_01",
      "intended_test": "large soft landing surface, full-body drop/ragdoll settle",
      "file": "content/props/GothicBed_01.glb",
      "physics_class": "soft"
    },
    {
      "name": "throw_pillows_01",
      "label": "Throw Pillows 01",
      "author": "Serhii Khromov",
      "license": "CC0 (Poly Haven)",
      "source_url": "https://polyhaven.org/a/throw_pillows_01",
      "intended_test": "soft projectiles, drape-look rest states, XPBD cloth-adjacent proxy tests",
      "file": "content/props/throw_pillows_01.glb",
      "physics_class": "soft",
      "tags": [
        "cloth-like"
      ]
    },
    {
      "name": "bleach_bottle",
      "label": "Bleach Bottle",
      "author": "James Ray Cock",
      "license": "CC0 (Poly Haven)",
      "source_url": "https://polyhaven.org/a/bleach_bottle",
      "intended_test": "small container handling, fluid-adjacent fill proxy, grip-size collision",
      "file": "content/props/bleach_bottle.glb",
      "physics_class": "container"
    },
    {
      "name": "dishware_mug_a01",
      "label": "Mug (GSO scan)",
      "author": "Google LLC (Google Scanned Objects)",
      "license": "CC BY 4.0",
      "source_url": "https://huggingface.co/datasets/g-ronimo/objects",
      "intended_test": "dining dressing: real scanned mug, container/fluid proxy, 0.11 m",
      "file": "content/props/dishware_mug_a01.glb",
      "physics_class": "container"
    },
    {
      "name": "dishware_bowl_a01",
      "label": "Bowl (GSO scan)",
      "author": "Google LLC (Google Scanned Objects)",
      "license": "CC BY 4.0",
      "source_url": "https://huggingface.co/datasets/g-ronimo/objects",
      "intended_test": "dining dressing: real scanned bowl, container/fluid proxy, 0.16 m",
      "file": "content/props/dishware_bowl_a01.glb",
      "physics_class": "container"
    },
    {
      "name": "dishware_cup_tea_a01",
      "label": "Tea Cup (GSO scan)",
      "author": "Google LLC (Google Scanned Objects)",
      "license": "CC BY 4.0",
      "source_url": "https://huggingface.co/datasets/g-ronimo/objects",
      "intended_test": "dining dressing: real scanned tea cup, container/fluid proxy, 0.12 m",
      "file": "content/props/dishware_cup_tea_a01.glb",
      "physics_class": "container"
    },
    {
      "name": "dishware_glass_8oz_a01",
      "label": "Glass 8oz (GSO scan)",
      "author": "Google LLC (Google Scanned Objects)",
      "license": "CC BY 4.0",
      "source_url": "https://huggingface.co/datasets/g-ronimo/objects",
      "intended_test": "dining dressing: real scanned 8oz glass, container/fluid proxy, 0.10 m",
      "file": "content/props/dishware_glass_8oz_a01.glb",
      "physics_class": "container"
    },
    {
      "name": "food_beverage_beerBottle_a01",
      "label": "Beer Bottle (GSO scan)",
      "author": "Google LLC (Google Scanned Objects)",
      "license": "CC BY 4.0",
      "source_url": "https://huggingface.co/datasets/g-ronimo/objects",
      "intended_test": "dining dressing: real scanned beer bottle, container, 0.22 m",
      "file": "content/props/food_beverage_beerBottle_a01.glb",
      "physics_class": "container"
    },
    {
      "name": "ceramic_vase_01",
      "label": "Ceramic Vase 01",
      "author": "James Ray Cock",
      "license": "CC0 (Poly Haven)",
      "source_url": "https://polyhaven.org/a/ceramic_vase_01",
      "intended_test": "fracture threshold calibration (ceramic), drop-height break tests",
      "file": "content/props/ceramic_vase_01.glb",
      "physics_class": "fracture",
      "breakImpulse": 6
    },
    {
      "name": "antique_ceramic_vase_01",
      "label": "Antique Ceramic Vase 01",
      "author": "James Ray Cock",
      "license": "CC0 (Poly Haven)",
      "source_url": "https://polyhaven.org/a/antique_ceramic_vase_01",
      "intended_test": "second ceramic profile: fracture threshold comparison vs ceramic_vase_01",
      "file": "content/props/antique_ceramic_vase_01.glb",
      "physics_class": "fracture",
      "breakImpulse": 9
    }
  ]
};
