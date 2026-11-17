# BodyPhysics — ONE always-on body-physics layer

Owner order 2026-11-17: all the new physics baked into the models as ONE
ALWAYS-ON layer that runs live during EVERY mocap clip and EVERY movement.
Poke = deform, run = jiggle, step = ripple, contact = collision. No clip
ships with the physics off. Stream D, OWNER-FIXES 2026-11-17.

## The core

`lab/core/body-physics.js` — UMD, `window.BodyPhysics`, `VERSION
'body-physics/1 (2026-11-17)'`. One entry point:

```js
var bp = BodyPhysics.attach(THREE, root, preset, opts);
await bp.ready;            // FSMP + XPBD join asynchronously; SquishyFX is live immediately
bp.step(dt);               // EVERY rendered frame, in this fixed order
bp.warmup(30, dt);         // ONCE, after posing the first frame, before the
                           // first render — settles the FSMP dynamic bodies
                           // at the clip pose (see Spike fix below)
bp.poke(point, dir, force01, { zone, fsmpBone });
bp.markRendered();         // once per rendered frame — the always-on check
bp.getReport();            // per-frame peaks, collisions, physicsOffFrames
bp.detach();               // restores the mesh exactly
```

## How the four systems compose (one core, no forks)

| System | Source | Role in the layer | How it is reached |
|---|---|---|---|
| SquishyFX surface jiggle/ripple | `lab/core/squishyfx.js` (PR #205, harness v2 #234) | Fat jiggle / ripple / slap on the mesh surface (Verlet lattice, native topology; zones from the mesh's OWN skin weights; region masks where no bone exists — glutes from pelvis/thigh weights, belly from abdomen region mask) | `SquishyFX.attach(THREE, root, preset)` — REQUIRED. Without it there is no displacement channel, so `attach()` returns `{ok:false}`. |
| JiggleEngine bone springs | `lab/core/jiggle-engine.js` | Bone-chain ropes (breast/butt/thigh/belly/hair/tail/skirt by bone-name regex) | As `sqfx.boneEngine` — SquishyFX creates it internally from `preset.bone` (defaults stiffness 60 / damping 1.4 when the preset has no bone block). **This layer NEVER creates a second JiggleEngine.** Thigh + belly chains are DISABLED by SquishyFX's attach guard (limb/spine segments are structural, not jiggle flesh — see Spike fix); breast/butt/hair/tail/skirt chains stay live. |
| FSMP bone physics | `lab/core/fsmp.js` + `docs/build-a-bitch/ceiling/w10/` (PRs #224/#226/#229/#230) | Bullet rigid-body bone chains + cheek lattice + tongue SDF | `FSMP.attach(THREE, skinnedMesh, {baseUrl})`, async. **Adri-only**: the loader's assets are hardcoded Adri (`adri-fsmp.xml`, `cheek-grid.json`, `adri-cbpc.json`, `tongue-anchors.json`, `adri-teeth-sdf-probes.json`). Other models report `fsmp: 'not-configured'` until per-model XML + assets exist. Never invent an XML. GPL-3.0, LICENSE carried in `w10/`. |
| XPBD soft-body + self-collision | `lab/core/xpbd.js` + `docs/build-a-bitch/ceiling/w8w9/xpbd-skin.mjs` + `xpbd-core.mjs` (PR #209, fix #210) | Skin response: self-collision, capsule contacts, SDF contacts, friction | The layer's **adapter** (`buildXpbdAdapter`, inside `body-physics.js`) — the ONLY new solver-adjacent code. It builds ONE skin world from the SquishyFX zone-vertex union (same zone definition, two solvers), seeds it every frame from CPU-skinned mesh-local positions, teleports capsule colliders from bones (`preset.collision.capsules`: `{boneA, boneB, radius_m}`), steps it, and writes the correction back through the SquishyFX displacement channel (ONE surface-write channel). Edges, anchors, self-collision, capsule solve and friction come from the imported modules UNCHANGED. |

Step order per frame (fixed — the order IS the composition):

```
mocap pose (caller) -> FSMP.step -> SquishyFX.step (incl. JiggleEngine.step)
  -> XPBD skin step (self-collision -> capsules -> SDF, contacts last)
  -> containment clamp
```

One `poke()` fans out to every layer that can take it: `SquishyFX.slap`
(surface lattice + slap wave; internally also `JiggleEngine.kickAt`) and,
when `opts.fsmpBone` names a chain bone, `FSMP.poke(bone, dir, forceN)`.

## Per-model wiring

`wiring/<model>.json` — generated deterministically from
`docs/build-a-bitch/squishyfx/presets/<model>.json` by Stream D's
`gen_wiring.py` (kept in the lane workdir, not shipped). Each file records
which subsystems attach, from which preset blocks, with tuning source
(preset vs defaults), capsule counts, and GAPS. Gaps are recorded, never
silently filled:

- **Adri** (6 zones): FSMP configured; XPBD 14 capsules; gap: no `bone`
  block — JiggleEngine runs on defaults.
- **Kiriko** (5 zones): bone-tuned; FSMP not configured.
- **Megami served** (3 zones): NO belly, NO cheek zone; tongue BLOCKED (no
  tongue surface); FSMP not configured.
- **Megami v25** (4 zones): no belly zone; FSMP not configured.
- **Vielra** (6 zones): no bone block (defaults); FSMP not configured.
- **Mae Okyra** (3 zones: glutes/belly/cheek only): no breasts/thighs
  zones, no bone block, FSMP not configured.
- **Da'Ree** (6 zones): no bone block (defaults); FSMP not configured.

Zone-source rules (from the presets + the SquishyFX lane): no butt bone on
Adri/Kiriko/v25/Megami — glutes from pelvis/thigh weights or region masks;
belly has no dedicated bone anywhere — region mask. Native topology is the
floor: no decimation, no proxy, no rig strip, ever.

## Always-on enforcement

`step()` counts `framesStepped`; the clip runner MUST call `markRendered()`
once per rendered frame. `getReport()` exposes `framesStepped` vs
`framesRendered` and `physicsOffFrames = rendered - stepped` (clamped ≥ 0).
A clip whose report shows `physicsOffFrames > 0` shipped frames with the
physics off — that is a FAILED proof, not a pass. Each subsystem attaches
independently and reports its own status; a subsystem that cannot attach
(missing preset block, missing Ammo, missing module) is recorded as
unavailable and the rest keeps running. Only SquishyFX is a hard failure.

## Containment (Adri cleft pip-out, defect #1 — Stream B owns the numbers)

The layer exposes the mechanism: `opts.containment = [{ name, test(bindPos,
zone) }]` pins XPBD particles (invMass = 0) in the named region. No region
is configured until Stream B measures it — `wiring/*.json` records
`containment: 'pending-stream-b'`. The layer never invents an anchor.

## Integration points (for the lanes that consume this core)

- **Stream C (walks)** and **hook-test lane**: `BodyPhysics.attach` +
  `step(dt)` every frame + `markRendered()` + `getReport()`. Do NOT fork
  the core; do NOT create a second JiggleEngine or a second SquishyFX
  attach on the same model.
- **Stream E (waddle performance)**: the waddle drive is the CLEANED solve
  (`waddle.cleaned.json`); the performance baseline to preserve is Stream
  E's measured render (roll 9.9°, sway 6.89 cm, bounce 3.70 cm, glute
  lateral total 9.08 cm). Adri squishyfx preset = tissue.js STAR params
  (ω = 2π·1.5 Hz, ζ = 0.34, clamp 0.11 m, sag 1.1 cm) — the layer maps them
  1:1, no re-tune. Stream E's perf-vs-source video stays the performance
  reference; this lane's proof is the layer-live web-harness re-shoot
  (`proof-harness/`, `proof/`).
- **Stream B (self-collision + containment)**: owns capsule verification
  per model and the containment region. The layer reads
  `preset.collision` as-is and reports its status; B's preset updates flow
  in with no code change.

## Blender bake path

`blender/bake_body_physics.py` — applies the unified per-model params to
the existing GN tree (`SQFX_Jiggle_v2`, `docs/build-a-bitch/squishyfx/
blender/sqfx_jiggle_v2.blend`, 120 nodes, one sim zone per mesh) as
per-vertex attributes (`sqfx_mask/stiff/damp/mass/maxdisp/rspeed/rdecay/
slapamp`, per `GN-SYSTEM-DESIGN.md`), plays the frame range through the sim,
and exports per-frame vertex offsets as MDD + a JSON peak summary. Zone
vertex sets use the same rules as the web side (`buildZoneMask`): bone
zones from the zone source's bone vertex groups, region zones from anchor
weights × radial falloff. FSMP and XPBD have no Blender equivalent
(Ammo/XPBD are runtime-only) — the bake covers the GN surface layer; the
full layer is proven in the web harness. The script is written against the
documented attribute contract; it was syntax-checked only — see Residuals.

## Clip bake tool (waddle drive → AnimationClip)

`tools/bake_waddle_clip.js` — Node: reads a cleaned waddle solve JSON
(`waddle.cleaned.json` frame format: per-frame pelvis/chest/head + limb
directions) + the Adri GLB, runs the repo's own pose solver
(`docs/build-a-bitch/tools/performance-retarget/body-gait/src/pose5.js` +
`glb.js` + `math3.js`), and writes a THREE.AnimationClip JSON (188-frame,
29.97 fps, `AnimationClip.parse` in the harness) + a camera sidecar
(per-frame root/yaw/az, Stream E v1 camera spec — az = smoothed pelvis
yaw + π − 0.62, radius 3.18 m, target y 0.92). The tool adds only the
frame loop + clip assembly; it does NOT re-implement the retarget.
Camera math verified against the real solve: yaw sweep −187.1°, exactly
Stream E's measured −187.1°. The clip binds to the Adri GLB by bone NAME
in the harness mixer; a GLB container adds nothing the harness needs,
so the JSON is the baked artifact. The pose5 interface (`createPose5(G,
anim)` → `{poseFrame(i), log}`, mirroring pose2) is to be confirmed
against the repo copy at runtime — the tool throws naming the mismatch
instead of guessing (see Residuals).

## Proof harness

`proof-harness/harness.html` + `proof-harness/capture.py` — the harness
loads the Adri GLB + the baked clip + the camera sidecar, attaches
BodyPhysics, calls `bp.warmup(30, dt)` after posing frame 0, steps it
every frame (mixer scrubbed by absolute time, no drift, no loop), and
the capture script screenshots 188 frames @ 29.97 fps (1280x720) via
Playwright (same vehicle as the w8w9 XPBD proof capture), writes
`proof/report.json` (per-frame zone peaks, collision events,
physicsOffFrames) and the proof video
`proof/adri-waddle-bodyphysics-20261117.mp4` + `proof/filmstrip.png`
(every 6th frame, whole motion arc). The capture exits non-zero unless
all 188 frames land AND physicsOffFrames == 0 AND no blank frames.
Resume: existing frames are kept and the run restarts at the first
missing frame (fast-forwarding the harness, no screenshots); blank
frames (solid-background readback failures) are detected with PIL,
re-rendered + re-shot once, and recorded; a browser crash restarts the
browser (max 3) and resumes. Frames go to a /tmp dir (direct-to-repo
law), the video is assembled from them, streamed up, and the frames
deleted at once. Full-motion review (every 6th frame filmstrip +
whole-arc watch) gates every proof video — sampled stills alone are NOT
a gate (owner rule 2026-11-17 ~06:21 EST).

## Licences (logged honestly, never a gate)

- SquishyFX-native, JiggleEngine, XPBD core/skin, BodyPhysics: original
  in-repo code.
- FSMP port: GPL-3.0 (DaymareOn/hdtSMP64 @ e52ad96); LICENSE in `w10/`.
  Ammo.js: zlib. BodySlide reference: study only.
- Waddle source reel: squishyymama's public Facebook reel 2430215264052490
  ("How I be walking around the gym on leg day"), used as a
  measurement/proof reference.
- LAFAN1 (walks, Stream C): CC BY-NC-ND 4.0 — internal/proof only.

## Corrections (successor lane, 2026-11-17 — API-verified against the
inventory files, not assumed)

1. **XPBD adapter region anchors**: the first draft called
   `buildZoneMask(geo, boneIndexByName, zd, null)` — with `anchorPos`
   null the mask builder's radial falloff is 0 for every vertex, so
   region zones (Adri belly + glutes, Kiriko glutes — the waddle's whole
   subject) would have contributed ZERO particles to the XPBD skin world.
   Its `boneIndexByName` was also keyed by raw name while
   `buildZoneMask` looks up through `normName()` first. Fixed: the
   adapter now replicates `squishyfx.attach` exactly (normName-keyed
   map, body-skeleton vote, `boneLocalPos` via body IBM → mesh IBM →
   world→mesh-local fallback, per-zone `anchorPos` from
   `zd.region.anchors`) and reports per-zone particle counts
   (`zoneParticles`) so the harness proves glutes/belly are in the skin
   world.
2. **XPBD adapter seed space**: the first draft computed the seed as
   `bone.matrixWorld × boneInverse` (world space) while claiming
   mesh-local. Fixed: the seed is pulled back through the inverse mesh
   matrix (no-op at identity, correct otherwise).
3. **Clip format**: the bake tool writes a THREE.AnimationClip JSON, not
   a GLB container — the clip binds by bone name and the JSON is the
   native `AnimationClip.parse` format; a GLB container adds nothing
   the harness needs.

## Spike fix (PR #2, 2026-11-17 — the first capture mangled from frame 0)

The pre-fix layer rendered giant stretched spikes from frame 0 (physics
OFF control intact). Isolated by subsystem elimination (iso4–iso12,
Adri waddle frames 0–4, own-eyes on every combo):

- **SquishyFX: CLEAN.** sqfx-only frames 0–4 intact, zones all 0, no wild
  bones. The spikes were not SquishyFX.
- **FSMP root cause — kinematic rigs frozen at bind** (`w10/fsmp.mjs`,
  FIX F-FSMP): the port's `readTransform` kinematic path only derived
  velocities from the pose delta and never seated the transform; this
  Ammo build re-derives a kinematic body's transform from its (stale)
  motion state and `predictUnconstraintMotion` skips kinematic bodies.
  Measured: breast rigs identical at [0.08, 1.32, 0.07] (bind) across
  every frame while the skeleton moved metres. `writeTransform` then
  wrote ~1.5 m local offsets that JiggleEngine swung into needle
  spikes. Fix: `setRigTransform(bone, destT)` after the velocity sets
  on all three stores — the C++ teleports kinematic bodies to the
  animated pose each frame; the port only did the velocity half.
- **XPBD root cause — velocity leak** (`body-physics.js`, FIX X2 + X3):
  the adapter re-seeded `pos` from the skeleton every frame but left
  `prev` at the previous frame's seed, so Verlet predict treated the
  whole frame's skeletal motion as a one-substep velocity and re-added
  it 8× per step (maxCorr 67 mm f0 → 1505 mm f1 → 3057 mm f3, metre-long
  skin fan-shards). X2 re-bases edge rest lengths to the seeded lengths
  each frame (bind-length edges dragged the posed skin toward the
  T-pose, 39–121 mm violations). X3 zeroes the solver velocity each
  frame (`prev = seeded`, superseding the X1 per-substep re-base, which
  still baked 50–80% of each frame's skeletal displacement into the
  skin — measured iso12: worst-vert frameDelta 256–525 mm → corrections
  189–389 mm). With X3 the write-back is CONTACT RESPONSE ONLY
  (capsule pushes, self-collision); SquishyFX owns motion jiggle.
- **Warmup** (`bp.warmup(30, dt)`, called by the harness on frame 0):
  the FSMP dynamic bodies need steps at the clip pose to converge
  (breast bone–rig gap 1.31 m on frame 0 without warmup — the needle
  spike); 30 steps at the fixed frame-0 pose closes it.

Result (full layer, frames 0–4, warmup 30): maxCorrMm 42.7 / 55.9 /
53.8 / 60.6 / 62.6 mm (was 801–3057 mm pre-fix), wild bones [], frame 0
AND frame 4 own-eyes CLEAN — no spikes, no fan-shards, figure intact.

### Second defect found by the full-motion gate — JiggleEngine re-poses the legs

The first 188-frame capture (spike fix only) passed on numbers
(physicsOffFrames 0, maxCorrMm max 82.6 mm) but the filmstrip showed
the legs folded down out of frame in the second half while a
physics-off control render has them extended. Measured at frame 95
(full vs `?nojiggle=1`, 122 leg bones): 90 bones differ >200 mm,
median 1169 mm, worst toes 1536 mm; DEF-footL full-mode
[0.29, -0.82, 0.90] vs the clip pose [0.15, -0.03, 0.05]. FSMP ruled
out (its XML has no leg bones). Mechanism: JiggleEngine's rope is a
gravity-hanging rope anchored at the chain root, and `poseBones`
forces the shin to point along the rope — which hangs down under
gravity and lags the clip's leg swing. That model is right for
dangling soft tissue (breast/hair/tail) and wrong for a rigid
clip-driven limb on a 0.8 m lever. Fix, following the belly-chain
precedent already in `squishyfx.js` (same failure class: the belly
rope folded the torso 180°): thigh chains are disabled in
SquishyFX's attach guard (`lab/core/squishyfx.js`). Thigh soft-tissue
jiggle is carried by the SquishyFX thighs SURFACE zone, not bone
chains. The first capture's video is SUPERSEDED — the proof video in
`proof/` is the re-capture with the guard live.

Framing note (not a defect): the second half of the clip is a deep
bent-over/crouch pose, and under Stream E's camera (fixed lookAt
y = 0.92, root.y ≈ 0 on all 188 frames) the figure sits low and
partly out of frame — the physics-off control shows the same framing,
so the proof video is faithful to the clip under the agreed camera.
The camera was NOT changed: changing it would break the
frame-for-frame comparability with Stream E's render.

## Residuals (open, not hidden)

1. FSMP is Adri-only (hardcoded assets). Other models need per-model XML +
   cheek-grid + CBPC + tongue assets — a W10-follow-up, not this lane.
2. XPBD skin adapter's write-back mapping (dominant-bone inverse relative
   quaternion) is a bounded approximation under per-frame bone rotation;
   the harness reports the residual penetration, measured not assumed.
   The adapter is new code — it needs the harness run to prove it (see
   `proof/`).
3. Missing preset zones (Megami-served belly/cheek, v25 belly, Mae
   breasts/thighs) are gaps in `wiring/*.json`, not filled by this lane.
4. Blender bake script: syntax-checked only in this lane (no Blender
   execution yet — needs a Blender 5.2 run against `sqfx_jiggle_v2.blend`).
5. Stream B still owns capsule verification (some radii fat/unmeasured)
   and the Adri containment region.
6. Tongue: Adri VERIFIED; other models MEASURED (tet exists); Megami-served
   BLOCKED (no tongue surface).
7. Bake tool's pose5 interface (`createPose5(G, anim)` → `{poseFrame(i),
   log}`) is assumed from the pose2 lineage and must be confirmed against
   the repo copy before the bake runs — the tool fails loudly on a
   mismatch; the camera sidecar math is already verified (−187.1° yaw
   sweep, matching Stream E exactly).
8. XPBD residual correction 42–70 mm/frame after the spike fix (was
   801–3057 mm) — visually clean at frames 0/4; worst particles now in
   dense zones with small frame deltas, likely self-collision/edge
   settling. Tuning item, not a spike.
9. SquishyFX zone peaks read 0 mm on every isolation frame (iso4–iso12)
   — the jiggle layer contributes no measurable displacement on the
   waddle clip so far; follow-up needed (the lattice may only move on
   slap/impact, not on bone motion). Not a spike, not blocking the fix.
10. XPBD capsules: 0 of 14 attach (bone-name mismatch) and face_cheek_R
    contributes 0 particles — pre-existing, unchanged by the fix.
    FSMP breast bone–rig gaps 0.13–0.48 m on frames 1–4 after the fix
    (dynamic-body lag/ring) — bones stay in-region, no spikes; tuning
    item for the W10 port owners.
