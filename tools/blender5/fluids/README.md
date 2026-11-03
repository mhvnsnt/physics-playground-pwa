# Fluid stack — in-house FLIP workflow (Top-50 #46)

**Status: WIRED+USED (in-house build).** The paid original (FLIP Fluids,
~$79) stays purchase-gated for the owner; this stack delivers the same
capability class from free components and is what the pipeline uses.

## Behavior spec (studied from public material)

The workflow below was reverse-engineered from the add-on's **public**
documentation and tutorial descriptions — what it does, in what order,
with what controls. No code, assets, or names were copied.

1. **Scene roles**: a *domain* (the sim volume), *inflow* objects (liquid
   sources), *effectors/obstacles* (colliders), optional *outflow*.
2. **Helpers**: one-click setup of those roles on selected objects,
   surface-thickness on obstacles, initial-velocity on geometry inflows.
3. **Presets**: a library of starter scenes (fill / pour / splash class).
4. **Bake**: cache the sim once; scrub/render cheaply afterwards. Mesh
   sequence is the deliverable; whitewater/foam is a bake-side extra.
5. **Export**: baked mesh sequence or Alembic for DCC/renderer handoff.

## Our implementation (free components combined)

| Piece | Component | License |
|---|---|---|
| Solver | **Mantaflow** (Blender built-in) — a FLIP solver: `simulation_method=FLIP`, `flip_ratio 0.97` | GPL (Blender) |
| Setup helpers + presets | `fluid_setup.py` + `presets.json` (this folder) | repo |
| Bake + render + MP4 | `bake_fluid.py` (Cycles CPU stills → ffmpeg) | repo / ffmpeg LGPL |
| Runtime tier | PWA Funnel lab XPBD particle fluid (`lab/lab-funnel.js`) | repo (already shipped) |

Two tiers, one preset data form: hero bakes happen here; the phone plays
the XPBD tier. `presets.json` carries both the Blender geometry and the
runtime mapping for each preset (fill / pour / splash — pour mirrors the
Funnel lab's own scenario).

## Run it

```bash
BLENDER=~/workspace/_sm-fix/tools/blender-5/blender-5.2.3-linux-x64/blender  # or any 4.x/5.x
xvfb-run -a env -u PYTHONPATH $BLENDER -b \
  --python tools/blender5/fluids/fluid_setup.py -- \
  --preset pour --res 56 --frames 1 72 --out ~/fluids_pour.blend
xvfb-run -a env -u PYTHONPATH $BLENDER -b ~/fluids_pour.blend \
  --python tools/blender5/fluids/bake_fluid.py -- \
  --frames 30 54 --outdir ~/renders/pour --mp4 ~/renders/pour_bake.mp4
```

## Honest limits

- Whitewater/foam: supported by the solver as a bake-side domain option
  (`use_whitewater`), documented per-preset in `presets.json`; it roughly
  doubles bake time and is off by default. It is **not** part of the
  runtime tier and is never faked there.
- Alembic export of the baked mesh sequence is available in Blender's UI
  (File → Export → Alembic, select the domain mesh); the headless path
  ships the cache + PNG/MP4 proof, which is what the PWA consumes.
- Proof of use: see the checkpoint `~/workspace/agent-ops/checkpoints/top50-wiring.json`
  and `~/workspace/agent-ops/proofs/top50-wiring/` for the baked pour render.
