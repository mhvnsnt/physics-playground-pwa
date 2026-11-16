# SQFX Jiggle — Clean-Room Geometry Nodes System (design)

**Status:** built and proven. Implementation in `scripts/build_gn_jiggle_v2.py`,
node group `SQFX_Jiggle_v2` in `blends/sqfx_jiggle_v2.blend`
(**120 nodes / 187 links**).
**Original code:** written from BEHAVIOR-SPEC.md observable behavior only. No SquishyFX
code inspected, bought, or downloaded. No Softbody PRO .blend used (docs studied only).
**Blender:** 5.2.3, Geometry Nodes Simulation Zones. No proxy mesh, no bake, real-time.

## v2 — one sim zone per mesh (the v1 stacking bug)

v1 applied ONE GN modifier per zone per mesh. Measured on Adri: the left breast
(1st modifier) displaced EXACTLY 0.00mm at every frame — each later sim-zone
modifier resets earlier zones' verts to REST (a sim zone's input geometry is the
previous frame's OWN output, so upstream displacement never reaches later
zones). Only the last modifier (glutes) survived. **v2 fixes this with ONE
sim zone per mesh.** Per-model/per-zone tuning is baked as per-vertex mesh
attributes by `scripts/apply_model.py`:

| attribute | meaning |
|---|---|
| `sqfx_mask` | union mask (max weight over all zones on this mesh) |
| `sqfx_stiff` | stiffness 0..1, per vertex |
| `sqfx_damp` | damping 0..1, per vertex |
| `sqfx_mass` | mass, per vertex |
| `sqfx_maxdisp` | max displacement (m), per vertex |
| `sqfx_rspeed` | ripple speed (m/s), per vertex |
| `sqfx_rdecay` | ripple decay, per vertex |
| `sqfx_slapamp` | slap amplitude, per vertex |

The per-vertex params are a **weight-normalized blend** over the zones that
cover each vertex (a plain max() let one zone's 50mm MaxDisp dominate
overlapping breast verts and produced a 62.72mm peak vs a 28mm preset; the
blend caps each vertex at its own zones' weighted params).

## Node-tree structure (one group, one modifier per mesh)

```
Group Input ──► Simulation Zone ──► Group Output
                  │  (state per point)
                  │  sqfx_rest    (Vector)  rest position, captured frame 1
                  │  sqfx_init    (Float)   1 once rest is captured
                  │  sqfx_disp    (Vector)  spring displacement
                  │  sqfx_vel     (Vector)  spring velocity
                  │  sqfx_hit     (Float)   1 once the first real hit fired
                  │  sqfx_hit_t   (Float)   scene time of latest hit
                  │  sqfx_origin  (Vector)  impact point of latest hit
                  │  sqfx_hit_dir (Vector)  hit direction, latched at hit frame
                  │  sqfx_col_prev(Vector)  collider location, previous frame
                  └────────────────────────┘
   Set Position is INSIDE the zone: absolute REST + (disp + ripple) * mask.
   (Sim state attributes do NOT survive outside the zone, so the displacement
   must be applied inside it. The zone's input geometry is the previous
   frame's output, so REST is captured into state on frame 1 and the position
   is always recomputed as REST + offset — never pos + offset.)
```

### Inside the Simulation Zone, per frame (order matters)

1. **dt** — Scene Time (frame) minus previous frame, / fps. Clamped 1e-4..0.1.
   Sim Input exposes Delta Time.
2. **Collider velocity** — Object Info (collider object) `Location` minus
   `sqfx_col_prev`, / dt. Speed = length. Direction = normalized velocity.
   This is the hit direction (spec §1.2: throw along the hit direction).
   **The collider location is WORLD space and vertex positions are LOCAL
   space** — the tree assumes local == world. `apply_model.py` bakes any
   non-identity object transform into the mesh data at apply time (units
   normalization; Madelyn's cm-scale data + 0.01905 object scale made the
   tree see the collider ~48.5m away and produce exactly zero).
3. **Contact** — for each point: `pen = colliderRadius - distance(position, colliderLoc)`.
   Contact weight = smoothstep(0, radius, pen) * mask. Contact area moves most
   (spec §1.3): falloff is by penetration depth, so the deepest-pressed points
   move most and the zone edge moves least.
4. **Hit detection / Slap Wave trigger** — GLOBAL contact onset: an
   `Attribute Statistic` Min over all points of distance(point, collider) <
   radius = global contact; a hit fires on the rising edge of that global
   signal AND collider speed > `HitThreshold`. On a hit frame:
   `sqfx_origin = touch point`, `sqfx_hit_t = now`, `sqfx_hit_dir = dir`,
   impulse `J = dir * speed * slapAmp * contactWeight`.
   (Per-point onset failed: only contact points got a valid hit_t and the
   ripple never left the contact patch. The global onset fixes it.)
   `sqfx_hit` is 0 until the first real hit — this gates the ripple, so no
   phantom ripple fires from the uninitialized hit state (hit_t=0, origin
   (0,0,0)) before any hit. `sqfx_hit_dir` is latched at the hit frame —
   the live collider direction degenerates to (0,0,0) when the collider
   stops, which used to produce a uniform pulse.
   Touch point = collider LEADING face: `COLLOC + dir * radius`
   (the trailing face was wrong). On non-hit frames origin/hit_t/hit_dir are
   carried forward unchanged (ring-out, §2.2).
   The spring impulse J is applied on every contact frame, not only on the
   hit frame (continuous press), by design.
5. **Fat Jiggle spring (explicit integrator, per point, masked)**
   `k = stiffness * 400 ; c = damping * 2 * sqrt(k * mass)`
   `acc = (-k * disp - c * vel) / mass`
   `vel += (acc + J/dt) * dt ; disp += vel * dt ; |disp| clamped to maxDisp`
   Decaying oscillation with overshoot = natural settle (§1.4); the integrator
   has no noise term, so rest is clean (§1.5).
6. **Ripple (surface wave, §2.1/2.2)** — `age = now - hit_t`;
   `front = rippleSpeed * age` (metres); per-point `R = distance(position, origin)`;
   `band = exp(-((R - front)/width)^2)`; `phase = sin(2π (R - front)/0.12)`;
   `ripple = normal * band * phase * slapAmp * exp(-rippleDecay * age * 3) * mask`,
   gated by `sqfx_hit`. Waves radiate from the exact impact point, ring out
   after the collider leaves. Verified on the test sphere: the peak ring
   marches outward at ~1.2 m/s = RippleSpeed.
7. **Slap Wave ( §3 )** — same ring as Ripple, auto-fired per slap (§3.1/3.2:
   hits re-detected from the collider animation every frame; changing the
   animation re-times the waves — there is no baked hit list to recalculate).
   Two trigger modes (§3.3): SPHERE = ring above (expanding sphere from impact);
   PLANE = front is a plane sweeping along the hit direction:
   `s = dot(position - origin, dir)`; `band = exp(-((s - front)/width)^2)`.
   Speed slider in m/s (§3.4); Amplitude / width / duration inputs (§3.5).
   Manual mode (§3.6): a float input `ManualFire` (1 = fire) OR'd into the hit.
   Note: with ManualFire held at 1 the ripple pattern is frozen (AGE stuck at 0)
   and a static collider gives the spring no impulse — ManualFire is a trigger,
   not a continuous drive.

### Outside the zone

Group Output passes the zone output through unchanged. Disable the modifier =
mesh exactly as it was (non-destructive, §6). Mask = Named Attribute (float)
named by the `Mask Attribute` string input — the union mask `sqfx_mask`,
read unconverted.

## Per-model wiring

One `SQFX` modifier per mesh, all sharing the same node group. Zone masks are
built from each model's OWN bone weights / DAZ groups (or bone-anchored
geometric masks where no bone exists — belly and glutes on Adri have no
dedicated bone). Inputs driven from `presets/<model>.json`
(stiffness/damping/mass/maxDispMm/rippleSpeedMs/rippleDecay/slapAmp per zone).
Per-model tuning, never one global setting — but see BUILD-REPORT.md: the
breast preset is currently identical (Soft Flesh 28mm / SlapAmp 1.0) on every
model, and the large-breasted models (Kiriko, Scarlett) show a subtler dent
for it; per-model SlapAmp/MaxDisp tuning is the open follow-up.

## Proven numbers (see BUILD-REPORT.md for the full table)

- Test sphere: hard slap peak 26.26mm vs soft touch 14.84mm (force scaling
  PASS); peak throw direction dot Y = +1.000; rebound overshoot dot −1.000;
  settle 0.01mm at f96 (0.04% of peak) PASS.
- Adri: peak 47.47mm @f22, settle f50, f96 0.09mm — GATE PASS.
- Madelyn: peak 20.85mm @f20, settle f31, f96 0.00mm — GATE PASS.
- Kiriko: 15.43mm @f21, settle f31, f96 0.00. Scarlett: 9.55mm @f27, settle f31.
  Adri-3b: 13.25mm @f21. Kiriko-3b: 14.68mm @f21. Megami-3b: re-proved after
  the aim fix (see report). Megami-v25: pending (OOM in the batch run).

## Blender 5.2 API facts recorded while building (do not re-derive)

- Math node has NO `CLAMP` op — use `ShaderNodeClamp`.
- Compare node has only 2 inputs (A, B), no epsilon.
- Vector Math SCALE scalar is `inputs[3]`.
- LENGTH / DISTANCE / DOT_PRODUCT scalar results are on `outputs[1]` ('Value'),
  NOT `outputs[0]`.
- Modifier inputs are NOT set via `mod["Input_2"]` — use
  `getattr(mod.properties.inputs, <identifier>).value`, identifier e.g.
  `Socket_2` from `tree.interface.items_tree`.
- `GeometryNodeXPBDSolver` exists but takes a physics 'World' bundle — not a
  per-vertex spring; the Sim Zone's own integrator is the right layer.
- Sim Input exposes `Delta Time`. State via
  `sim_out.state_items.new('FLOAT'|'VECTOR', name)` + `attribute_domain='POINT'`;
  pair with `sim_in.pair_with_output(sim_out)`.
- Node groups need `tree.use_fake_user = True` or they are dropped on save.
- Extensions-package install (`bpy.ops.extensions.package_install_files`) FAILS
  headless ("Repository not set") — legacy addon-path enable is used instead.
- Headless recipe: `xvfb-run -a env -u PYTHONPATH <blender-5.2.3> -b
  --factory-startup --python <script>` (a user addon in
  `~/.config/blender/5.2/scripts/addons/` fails headless — GPU not initialized).

## What is NOT in this build (honest scope)

- Squish / Squish & Inflate / Squish Organic / Penetration / Mutual Contact
  (spec §4) are NOT built in this lane — the brief orders Fat Jiggle + Ripple +
  Slap Wave. They are separate node groups on the same collision core and are
  listed as follow-up work in BUILD-REPORT.md.
- No XPBD Solver node is required: the spring integrator above IS the solver
  for the jiggle/ripple behavior.
- Bake to shape keys / Alembic / OBJ-seq export: supported by Blender natively
  (apply modifier per frame / export); not demonstrated in this lane.

## v1 (superseded, kept for reference)

`blends/sqfx_jiggle_v1.blend` (`SQFX_Jiggle_v1`, 110 nodes / 178 links,
builder `scripts/build_gn_jiggle.py`) applied ONE modifier per zone per mesh
and suffered the stacking bug above. Kept as `blends/sqfx_jiggle_v1.blend.bak`
alongside the v1 blend. All model applications use v2.
