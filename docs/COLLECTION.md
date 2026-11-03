# The Intake Collection in Physique Lab

Everything the model-intake pipeline collected (see `model-intake/` in the
workspace: INTAKE.md / SETUP.md / batch2-manifest.json) lands in this repo
in waves. The manifest is the source of truth — data files here are
**generated** from it by `tools/build-collection-data.py`, never
hand-listed.

## Wave 1 — props + environments (Poly Haven, all CC0)

**Props** — `content/props/<slug>.glb` (each verified glTF set packed to a
single GLB), catalogued in `content/props.json` (+ precached twin
`content/props-data.js`). 12 items: 5 rigid (dining table, dining chair,
barrel, rocking chair*, brass vase*), 4 soft (sofa, armchair, gothic bed,
throw pillows — cloth-like), 1 container (bleach bottle), 2 fracture
(ceramic vase + antique ceramic vase, a matched threshold pair).
(* = intake spares over the 10-prop quota.)

**Environments** — `content/environments/<slug>_1k.hdr`, catalogued in
`content/scenes.json` (+ `content/scenes-data.js`). 7 HDRI stages: Brown
Photo Studio, Blue Photo Studio, Art Studio, Abandoned Games Room,
Ballroom, Autumn Park, Alps Field. 3 static scene pieces live in
`content/scenes/pieces/` (outdoor table + chair set, large castle door,
modular chainlink fence); each scene entry names the pieces it dresses
with.

**The lab** — `lab/lab-collection.js` ("Props & Scenes" in the lab
picker):
- Spawn menu grouped by physics class, each group carrying its solver
  profile from the data file. Props drop in as Rapier dynamic bodies with
  a bounding-box collider and the class profile (density / friction /
  restitution / damping). Soft is a solver *profile* (low density, high
  damping) — the deformable XPBD proxy is a follow-up, not faked here.
  Container marks a fluid-fill proxy point that pairs with the Funnel
  lab's fluid matrix.
- Fracture props listen to Rapier contact-force events: past their
  `breakImpulse` (ceramic 6, antique 9 — the calibration pair) the mesh
  swaps to shards and the impact force is reported.
- Scene picker loads the HDRI through `vendor/three/RGBELoader.js`
  (three r147, MIT — see vendor/SOURCES.md) → PMREM: it becomes both
  `scene.environment` (lighting) and the equirect `scene.background`,
  and the scene's pieces drop in with fixed colliders. Leaving the lab
  restores the default studio environment and background.
- Every prop/scene button shows its **test brief, author and license**
  in the detail line — attribution stays attached, per the intake
  contract.

## Wave 2 — characters

The four downloaded SmutBase models (Essi, Poppy, Qhala, O'rn) convert
from their intake `.blend` originals (which stay in model-intake — never
deleted) to textured, rigged GLBs under `examples/<name>/` and register
in `content/models.json` with their license + author and a physics
profile (spring params shaped like the Jiggle lab's, per each manifest
entry's `intended_test`). Poppy is labelled truthfully as the BigGreen
League of Legends fan model she is (CC BY-NC-ND 4.0), not a World of
Vaira original — see the corrected manifest entry.

## Wave 3 — pending other lanes

Six refill models (browser lane) and the owner's hand-picked SmutBase
project (its own full-treatment lane) join the same structure when their
lanes land them; they are tracked in
`~/workspace/agent-ops/checkpoints/collection-landing.json`.

## Regenerating the data files

```
python3 tools/build-collection-data.py <path-to-batch2-manifest.json> .
```
