/* generated from content/props.json — do not hand-edit. */
window.PROPS_DATA = {
  "generated_from": "batch2-manifest.json (model-intake) via tools/build-collection-data.py — do not hand-edit",
  "groups": [
    {
      "class": "rigid",
      "label": "Rigid",
      "profile": {
        "angularDamping": 0.4,
        "density": 600,
        "friction": 0.7,
        "linearDamping": 0.05,
        "restitution": 0.08
      },
      "solver": "Rapier dynamic rigid body, box collider from bounding box"
    },
    {
      "class": "soft",
      "label": "Soft",
      "profile": {
        "angularDamping": 1.6,
        "density": 220,
        "friction": 0.9,
        "linearDamping": 1.1,
        "restitution": 0.32
      },
      "solver": "Rapier dynamic body with soft solver profile (low density, high damping, springy restitution). Deformable XPBD proxy is a follow-up; pillows double as cloth-like drape tests."
    },
    {
      "class": "container",
      "label": "Container",
      "profile": {
        "angularDamping": 0.6,
        "density": 380,
        "fluidProxy": true,
        "friction": 0.5,
        "linearDamping": 0.1,
        "restitution": 0.15
      },
      "solver": "Rapier rigid shell + fluid-fill proxy point (pairs with the Funnel lab's fluid matrix)"
    },
    {
      "class": "fracture",
      "label": "Fracture",
      "profile": {
        "angularDamping": 0.4,
        "density": 520,
        "friction": 0.6,
        "linearDamping": 0.05,
        "restitution": 0.05
      },
      "solver": "Rapier rigid until impact force passes breakImpulse, then fracture swap to shards. The two ceramics are a matched threshold-comparison pair."
    }
  ],
  "props": [
    {
      "author": "Aron Łyczek",
      "file": "content/props/dining_table.glb",
      "intended_test": "flat-surface stacking, standing/collision footprint, multi-prop piles",
      "label": "Dining Table",
      "license": "CC0 (Poly Haven)",
      "name": "dining_table",
      "physics_class": "rigid",
      "source_url": "https://polyhaven.org/a/dining_table"
    },
    {
      "author": "James Ray Cock",
      "file": "content/props/dining_chair_02.glb",
      "intended_test": "throwing + toppling torque, leg-vs-floor contacts",
      "label": "Dining Chair 02",
      "license": "CC0 (Poly Haven)",
      "name": "dining_chair_02",
      "physics_class": "rigid",
      "source_url": "https://polyhaven.org/a/dining_chair_02"
    },
    {
      "author": "Serhii Khromov",
      "file": "content/props/barrel_03.glb",
      "intended_test": "rolling dynamics, cylinder stacking, knock-over chains",
      "label": "Barrel 03",
      "license": "CC0 (Poly Haven)",
      "name": "barrel_03",
      "physics_class": "rigid",
      "source_url": "https://polyhaven.org/a/barrel_03"
    },
    {
      "author": "Jorge Camacho",
      "file": "content/props/Rockingchair_01.glb",
      "intended_test": "oscillation/rocking decay — spring-fit comparison against chair rocking curves",
      "label": "Rocking Chair 01",
      "license": "CC0 (Poly Haven)",
      "name": "Rockingchair_01",
      "physics_class": "rigid",
      "source_url": "https://polyhaven.org/a/Rockingchair_01",
      "spare": true
    },
    {
      "author": "Rico Cilliers",
      "file": "content/props/brass_vase_01.glb",
      "intended_test": "dense small rigid: ballistics + high-mass-small-volume throws",
      "label": "Brass Vase 01",
      "license": "CC0 (Poly Haven)",
      "name": "brass_vase_01",
      "physics_class": "rigid",
      "source_url": "https://polyhaven.org/a/brass_vase_01",
      "spare": true
    },
    {
      "author": "Kirill Sannikov",
      "file": "content/props/Sofa_01.glb",
      "intended_test": "seating collision, soft landing absorption, body-vs-cushion contact",
      "label": "Sofa 01",
      "license": "CC0 (Poly Haven)",
      "name": "Sofa_01",
      "physics_class": "soft",
      "source_url": "https://polyhaven.org/a/Sofa_01"
    },
    {
      "author": "Kirill Sannikov",
      "file": "content/props/ArmChair_01.glb",
      "intended_test": "single-seat containment, seated pose contact, push/slide friction",
      "label": "Armchair 01",
      "license": "CC0 (Poly Haven)",
      "name": "ArmChair_01",
      "physics_class": "soft",
      "source_url": "https://polyhaven.org/a/ArmChair_01"
    },
    {
      "author": "Kirill Sannikov",
      "file": "content/props/GothicBed_01.glb",
      "intended_test": "large soft landing surface, full-body drop/ragdoll settle",
      "label": "Gothic Bed 01",
      "license": "CC0 (Poly Haven)",
      "name": "GothicBed_01",
      "physics_class": "soft",
      "source_url": "https://polyhaven.org/a/GothicBed_01"
    },
    {
      "author": "Serhii Khromov",
      "file": "content/props/throw_pillows_01.glb",
      "intended_test": "soft projectiles, drape-look rest states, XPBD cloth-adjacent proxy tests",
      "label": "Throw Pillows 01",
      "license": "CC0 (Poly Haven)",
      "name": "throw_pillows_01",
      "physics_class": "soft",
      "source_url": "https://polyhaven.org/a/throw_pillows_01",
      "tags": [
        "cloth-like"
      ]
    },
    {
      "author": "James Ray Cock",
      "file": "content/props/bleach_bottle.glb",
      "intended_test": "small container handling, fluid-adjacent fill proxy, grip-size collision",
      "label": "Bleach Bottle",
      "license": "CC0 (Poly Haven)",
      "name": "bleach_bottle",
      "physics_class": "container",
      "source_url": "https://polyhaven.org/a/bleach_bottle"
    },
    {
      "author": "James Ray Cock",
      "breakImpulse": 6,
      "file": "content/props/ceramic_vase_01.glb",
      "intended_test": "fracture threshold calibration (ceramic), drop-height break tests",
      "label": "Ceramic Vase 01",
      "license": "CC0 (Poly Haven)",
      "name": "ceramic_vase_01",
      "physics_class": "fracture",
      "source_url": "https://polyhaven.org/a/ceramic_vase_01"
    },
    {
      "author": "James Ray Cock",
      "breakImpulse": 9,
      "file": "content/props/antique_ceramic_vase_01.glb",
      "intended_test": "second ceramic profile: fracture threshold comparison vs ceramic_vase_01",
      "label": "Antique Ceramic Vase 01",
      "license": "CC0 (Poly Haven)",
      "name": "antique_ceramic_vase_01",
      "physics_class": "fracture",
      "source_url": "https://polyhaven.org/a/antique_ceramic_vase_01"
    }
  ]
};
