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
