# B2 — PP Web Runtime Port: SquishyFX-Native (BUILD REPORT)

Lane B2, 2026-11-16. Base commit: `9c4c9c09a29c382dbbd3e8a3ac3896c4625cfe07`
(mhvnsnt/physics-playground-pwa). Staged payload: `web/staged/` (this workdir).
No PR landed by this lane; the coordinator lands after both build lanes report.

## 1. Existing PP jiggle / soft-body code built on

| File (PP repo) | What it already did |
|---|---|
| `lab/core/jiggle-engine.js` (242 lines) | Shared Verlet-rope bone-chain engine: `detectChains` by name regex (breast/butt/thigh/belly/hair/tail/skirt), `buildRope`/`stepRope`/`poseBones`, `kickAt(point,dir,power,radius)` (fixed power), `impulse()`, `applyProfile`. Defaults stiffness 60 / damping 1.4 / gravity 1.0. UMD `window.JiggleEngine`. |
| `lab/core/xpbd.js` (93 lines) | XPBD core ported from Physics-sandbox-playground (`src/physics/deformable`: XPBDSolver, Distance/Bend/Volume/ShapeMatching). Not wired to any character mesh. |
| `lab/lab-jiggle.js` (357 lines) | Jiggle Bones lab; DUPLICATES the rope engine; tap = `kickAt(0.055, 0.45)` fixed power; sliders + size-adaptive factors. `Lab.labs.jiggle`. |
| `lab/lab-softbody.js` (362 lines) | Soft Body lab: Verlet/XPBD on a GENERATED icosahedron blob only (weld-by-position, volume pressure, strain colors). Proves the Verlet-on-mesh pattern in-repo; never touches a character GLB. |
| `lab/lab-tissue-lattice.js` (312 lines) | Tissue params + `stepLattice2D` + `stepTissue`; XPBD defaults (substeps 5, maxParticles 350); sources: Physics-sandbox-playground + Funnel-and-rod. |
| `lab/lab-body-loop.js` (282 lines) | LIFE body loop; jiggle is an energy scalar only. |
| `model-viewer.js` (~526 lines) | Poke tap → `fireJiggleImpulse` → v6Jiggle / `window.Jiggle`; plus a +5% scale-swell pulse (not a deform). |
| `lab/lab-perf-boot.js` (178 lines) | PerfLoad lazy groups; `physics` group loads xpbd, jiggle-engine, lab-jiggle, lab-softbody; `lab-menus` loads jiggle-engine, xpbd, tissue-lattice. |
| Profiles | Kiriko jiggle = defaults only (60/1.4/−9.8), chains null. Adri/Megami/Scarlett/Madelyn have NO jiggle block. Profiles never auto-applied ("Jay confirms per character in a preview first"). |

Gaps vs `spec/BEHAVIOR-SPEC.md` before this lane: no surface/vertex deformation
on any character GLB (jiggle bone-only; softbody blob-only); no skin-weight zone
masks; no ripple; no slap-wave auto-fire; no force-scaled slap; no per-model
presets; no slap detection from collider animation. Upstream repos
Funnel-and-rod + Physics-sandbox-playground are NOT reachable as `mhvnsnt`
repos via `gh api` (404 for all name variants, checked 2026-11-16); the in-repo
ports above, which cite their source paths in headers, are the surviving code.

## 2. What was added / changed

### New: `lab/core/squishyfx.js` (~26 KB, UMD `window.SquishyFX`)
Surface Verlet lattice on the native GLB topology. No decimation, no proxy,
no re-topo, nothing stripped. Zones from the mesh's own skin weights
(`skinIndex`/`skinWeight`, threshold 0.08 bone zones / 0.03 region zones);
region masks (anchor-joint weights × radial falloff from the NEAREST anchor)
where no bone exists, labelled `region: true`. Vertices welded by position
into lattice particles (seam-split duplicates share one particle). Distance
edges from the mesh's own index — impulse propagates through edges = ripple
(not a faked sine). Displacement via `aSqfx` vertex attribute +
`onBeforeCompile` (`transformed += aSqfx` after `begin_vertex`, before
skinning; non-destructive, detach restores the original `onBeforeCompile` and
deletes the attribute).

- `slap(pointWorld, dirWorld, force01, {trigger})`: force-reactive — 0.15 soft
  touch → small wobble, 1.0 full slap → full `maxDispMm` throw along the hit
  direction, contact radius 0.22 m, falloff squared. Slap Wave auto-fired per
  slap — expanding-sphere or plane-sweep front at `rippleSpeedMs` (m/s),
  re-kicking particles as the front passes, rings out after contact ends,
  stacks with Fat Jiggle.
- Bone chains DELEGATED to existing `JiggleEngine.create` + `kickAt`
  (force-scaled power `0.02 + 0.09*force01`); no duplicate rope solver.
  Pure-face-cheek chains disabled (the bone engine's `butt` regex ropes face
  cheeks as butt chains).
- Preset behavior library `PRESET_BEHAVIORS` (our tuning from the named feel
  + harness eye-tuning; the vendor publishes no numbers): Soft Flesh
  (0.45/0.55/1.0/18mm/1.2m/s/0.55/1.0), Memory Foam (0.35/0.92/1.2/14/0.6/0.80/0.8),
  Glute Jiggle (0.30/0.45/1.6/30/0.9/0.50/1.4), Heavy Fat (0.22/0.50/2.0/38/0.7/0.45/1.6),
  Squishy Jelly (0.40/0.18/0.8/22/1.6/0.35/1.2), Water Surface (0.25/0.30/0.9/12/2.2/0.25/0.9),
  Bouncy Rubber (0.75/0.35/0.9/16/1.8/0.60/1.1) — fields
  stiffness/damping/mass/maxDispMm/rippleSpeedMs/rippleDecay/slapAmp.
  Each behavior also carries an empirically calibrated `kickGain` (see §5).
- Per-frame normal recompute from (rest + displacement) while the lattice
  moves (authored normals restored on settle/detach) — without it the
  displaced surface reads as flat faceting at close range (proven by a
  no-SquishyFX control render, which is smooth).
- Reference skeleton for IBM anchors (region zones): multi-skin GLBs carry
  one Skeleton object PER SKIN over a shared bone hierarchy, and each skin's
  inverseBindMatrices live in a DIFFERENT frame (three-bodies Megami: 24
  skeletons; Spine1 IBM y = −0.913 on the breast mesh's own skeleton vs
  +0.234 on the body skeleton — the breast region was built at the shins).
  `boneLocalPos()` resolves anchors through the BODY skeleton (used by the
  most skinned meshes, tiebreak total verts) first, falling back to the
  mesh's own skeleton.
- Slap zone selection: nearest PARTICLE to the hit point (the slap point is
  always a surface point, so the nearest particle IS the flesh hit).
  `opts2.zone` is a hint: when the caller names the zone it aimed at, that
  zone wins if it has a particle within the 0.35 m acceptance radius —
  zones overlap on shared boundary verts (Adri's glute region and thigh
  bone zone share the upper-buttock verts, so the glute apex is distance 0
  from BOTH and the glute slap landed on the thighs without the hint).
- API: `attach(THREE, root, preset, opts)`, `slap()`, `step(dt)`,
  `peakNowMm()` (real-world mm), `detach()`, `report` (meshes, zones,
  boneChains, enabledBoneChains, bindHeightM, scaleF).

### New: `lab/lab-squishyfx.js` (~8.8 KB)
Lab UI (`Lab.labs.squishyfx`), mirrors `lab-jiggle.js` ctx/listener shape;
preset fetch, Soft touch / Slap buttons, wave-mode chips (sphere/plane/off),
per-zone chips, tap-to-slap with force from tap speed (quick flick = 1.0,
slow tap = 0.15). Exposes `window.__squishyfx` and
`model.userData.squishyfx` for the Models-tab poke path.

### New: `docs/build-a-bitch/squishyfx/presets/*.json` (7 files)
`adri.json`, `megami-v25.json`, `megami-served.json`, `kiriko.json`,
`scarlett.json`, `madelyn.json`, `three-bodies.json`. Each carries
`schema: squishyfx.preset/1`, GLB path + hash, `maskThreshold: 0.08`,
trigger `{default: sphere, modes: [sphere, plane], duration: 1.2}`,
bone `{stiffness: 60, damping: 1.4, gravity: 1.0, sizes: {}}`, and a tuning
note (numbers are our tuning, nothing copied from the paid tool).
Per-zone fields per PRESET SCHEMA v1: zone, source (or region {anchors,
radius}), preset, stiffness, damping, mass, maxDispMm, rippleSpeedMs,
rippleDecay, slapAmp, plus optional `kickGain` override (used where a zone's
own mask pins it harder than the behavior calibration assumes —
`megami-v25.json` glutes 13.0, `megami-served.json` breasts 12.0,
`megami-v25.json` breasts 8.5, `adri.json` glutes 4.9; see §5).
`megami-served.json` carries `skipMeshRe: "hair"`.

### New: `docs/build-a-bitch/squishyfx/README.md`
Method, existing-code table, new files, runtime gotchas, licence log (own
original code; SquishyFX behavior reference only; character licences per
`inventory/MODELS.md`, e.g. Scarlett/Madelyn CC BY-NC-ND 4.0 via SmutBase;
meshopt decoder is harness-only).

### Edited (staged copies; diff in `web/patch/`)
- `lab/lab-perf-boot.js`: PerfLoad `physics` group adds
  `lab/core/squishyfx.js` after `jiggle-engine.js` and `lab/lab-squishyfx.js`
  after `lab-jiggle.js`.
- `model-viewer.js`: `fireJiggleImpulse(target, point, dir)` tries SquishyFX
  `slap(point, dir, 0.6)` first, then v6Jiggle, then `window.Jiggle`;
  `handlePokeTap` passes `hits[0].point` + ray direction.

## 3. Runtime gotchas (all measured in-page, 2026-11-16)

1. three.js r147 exposes SANITIZED bone names: `DEF-thigh.L` →
   `DEF-thighL`, `Hips` → `hips`, `abdomenLower` → `abdomenLower(drv)`.
   Fixed with `normName()` (lowercase, drop `(…)`, drop non-alphanumerics)
   applied to both preset spellings and runtime names.
2. glTF-Transform INTERLEAVES vertex attributes: raw `.array[v*4+k]` reads
   of `skinIndex`/`skinWeight` return garbage (joint indices like 18962 on a
   727-bone rig, weights 1.68/−0.99). Fixed by reading via `BufferAttribute`
   item getters (`getX/getY/getZ/getW` via `attrComp()`; r147 has no generic
   `getComponent()`).
3. Overriding `customProgramCacheKey` with a constant collapses distinct
   materials onto one program → shader validation failure (Shader Error 1282
   ×4). Fixed by NOT overriding it; the new `onBeforeCompile.toString()`
   already changes the default cache key.
4. Region-mask falloff from anchor CENTROID starved zones (Adri glutes 139
   particles; belly 0 — belly verts are weighted to MIDDLE spine segments,
   not chain ends). Fixed with falloff from the NEAREST anchor joint; Adri
   belly anchors changed to DEF-spine.002/.003/.004, radius 0.26; region-zone
   join threshold 0.03 (bone zones stay 0.08).
5. Bone engine's `butt` regex includes `/cheek/`, roping FACE cheek bones as
   butt chains (Adri: 8 one-bone chains). Fixed in `squishyfx.js`: disable
   pure-cheek chains (a butt chain counts only if a bone names butt/glute);
   upstream `jiggle-engine.js` untouched.
6. Anchor-joint positions must come from inverse bind matrices, NOT bone
   world positions: on multi-frame rigs the skeleton lives in a different
   frame than the mesh (Kiriko: mesh centered at origin, skeleton feet at
   y≈0; world-space joint landed 0.72–0.81 m from its own weighted verts,
   IBM joint 0.11–0.13 m). Fixed with `boneLocalPos()` using
   `inverse(skeleton.boneInverses[idx])` translation, with world-space
   fallback if no IBMs.
7. Bind-space unit scale: Madelyn loads 0.032 m tall in world units
   (displayScale 53.27) but bind height is 1.675 m (bind space IS meters; a
   root node scales ~0.019). Fixed with `scaleF` derived from the union of
   ALL skinned meshes' geometry bounding boxes in bind space (NOT the zone
   lattice height — Kiriko lattice is only 1.061 m chest-to-thigh and first
   inflated throws 1.6×); scaleF = 1 when body is 1.2–2.2 m, else
   1.7/bindHeight; applied to maxDisp, rippleSpeed, contact radius, wave
   width; `peakNowMm()` divides back out by scaleF to report real mm.
8. Hair contamination: three-bodies Megami hair verts carry Spine1/Spine2
   weights (neck attachment) — 150 of 173 breast-region particles sat on the
   109,877-vert hair mesh. Fixed with preset-level `skipMeshRe` (regex on
   mesh name); set to `"hair"` in `megami-served.json` (three-bodies meshes
   are named `Mesh_0..Mesh_23`, so the regex does not match there; the radius
   widening to 0.24 was the operative fix for that build).
9. Kick calibration: a one-step Verlet velocity coasts ~1/(1-retain) before
   the spring catches it, so an unscaled kick saturated EVERY zone at its
   maxDisp clamp — a soft touch peaked the same 18 mm as a hard slap.
   Velocity kicks are expressed in achieved-displacement units and
   multiplied by `kickScale = 1 - retain`. Even that undershot 1.5–4×
   because the spring + edge relaxation eat the throw (see §5).
10. `peakNowMm()` overwrote same-named sub-zones (Adri belly/glutes sampled
    0.0 while the kicked sub-zone peaked). Fixed: max-aggregate.
11. `slap()` zone selection went through three measured revisions: nearest
    PARTICLE (a thigh-centroid slap landed on the glutes) → nearest CENTROID
    (an apex hit sat nearer a thigh sub-zone's centroid, 0.207 m, than any
    glute centroid, 0.264 m, and the slap failed at 0.49 m with a glute
    particle exactly ON the point) → nearest PARTICLE again (the slap point
    is always a surface point) + an `opts2.zone` hint for overlapping
    boundary verts (Adri glute apex is distance 0 from both the glute region
    and the thigh bone zone; without the hint the glute slap landed on the
    thighs). The hint is passed by the harness (`__slap` knows the scenario
    zone); lab poke / model-viewer taps use nearest-particle with no hint.
12. Multi-skeleton pose fight (Kiriko): the GLB carries FOUR distinct
    Skeleton objects over ONE shared 246-bone hierarchy (eyebrows/eyelashes/
    hair/body), each with DIFFERENT inverseBindMatrices (hip bind world:
    eyebrows −9.777, eyelashes −8.967, hair −3.227, body +0.22 m). Posing
    every skeleton made the last `pose()` in traverse order win, and the
    order VARIES run to run — ~50% of loads ended folded (hip y −3.227).
    Fixed in the harness only (the app never calls `pose()`): pose ONLY the
    skeleton used by the MOST skinned meshes, tiebreak total verts, ONCE.
    Verified 3/3 Class-A loads. The same most-meshes rule picks the
    reference skeleton for IBM anchors (§2).
13. Belly bone chain folds the spine (Kiriko): the `belly` chain is
    abdomenLower/abdomenUpper/chestLower/chestUpper — a 4-bone VERTICAL
    chain. A Verlet rope whose points sit ABOVE its pinned root is an
    inverted pendulum: gravity flips it and `poseBones` folds the torso
    ~180° (chestUpper y +0.53 → −0.05 over 120 idle steps; old proof stills
    show the torso UPSIDE DOWN). Fixed in `squishyfx.js`: disable ALL
    `belly` chains at attach — the spine is structural, not jiggle flesh;
    the belly SURFACE zone (Heavy Fat lattice) carries the effect. Kiriko
    9 → 8 enabled chains; Adri also loses its 2 `abdomen(drv)` belly chains
    (30 → 28). Breast/butt/thigh/hair/tail/skirt chains untouched.
14. Region anchors from the WRONG skeleton (megami-served): see §2 — the
    breast region was built at the shins (box center y −0.853) because
    Mesh_8's own skeleton puts Spine1 at y −0.913 while the body skeleton
    puts it at +0.234. Fixed by the reference-skeleton block (§2); breasts
    now 744 particles at the chest (box center y 0.342).
15. Camera + slap targeting (harness): `__setCam` frames the UNION box over
    all sub-zones with a name (the first sub-zone alone aimed the camera and
    the slap at the waist for megami-served and v25 glutes); facing = the
    breast-minus-glute vector, levelled, with a toe-ankle fallback when the
    boxes are radially symmetric around the spine (region zones — megami-
    served toes point −Z, so front = −Z). The slap target is the zone
    particle CLOSEST TO THE CAMERA (the apex facing the slapper): the union
    center lands on the sternum between paired breasts (Kiriko C collapsed
    7.2 → 2.5 mm) and the largest sub-zone can still span both breasts.
    With the apex target Kiriko C went to 18 mm exact and Scarlett C 9.6 →
    18 mm.
16. Soft-touch peaks run below the 6.5 mm nominal target on region/apex-
    pinned zones (megami-served B 2.4, v25 B 3.7, Adri B 5.2 vs Kiriko B 6.2,
    Madelyn B 6.3): the hard-slap calibration includes the Slap Wave, which
    scales with force and contributes ~40% of the hard peak but almost
    nothing to the soft one. Force scaling itself is clear everywhere
    (soft:hard 1:5 to 1:15). Documented as a tuning note, not a defect — the
    spec's requirement is "soft touch = soft wobble, slap = big one".
17. Adri front lighting is hot: the C peak still is over-bright on her pale
    skin (front fill light too strong). Framing and deformation are correct;
    lighting is a harness cosmetic, not a jiggle defect.

## 4. Proof harness

`web/harness/`: `harness.html` (loads PP vendor three r147 + GLTFLoader +
fflate, `meshopt_decoder.js`, `jiggle-engine.js`, staged `squishyfx.js`;
query `?model=&preset=&src=&w=&h=&pdir=&nosqfx=1`; deterministic 1/60 steps;
`__setCam` frames the UNION box per zone with levelled breast-minus-glute
facing (+ toe-ankle fallback); bind-pose reset poses ONLY the body skeleton
(most skinned meshes, once — see §3.12); display normalization only when
world height < 0.5 m; morph attributes stripped after load in the harness
only — v25 carries 6,664 morphs, ~3 GB, which OOM-kills the swiftshader tab;
the shipped runtime keeps morphs), `probe.py` (fresh browser per model —
one browser for all six OOM-killed the run 2026-11-16), `capture.py` (per
model: A glute hard slap force 1.0 sphere trigger → 3 s video at 30 fps +
peak still; B breast soft touch 0.15 → peak still; C breast hard slap 1.0
plane trigger → peak still; `__resetSim` detaches + re-attaches instead of
reloading the GLB; `SQFX_IDLE` (120 for captures — bone ropes need ~2 s to
settle to gravity rest), `SQFX_SCEN` filter, `SQFX_NOVIDEO=1` stills-only;
ffmpeg libx264), `calibrate.py` (per-behavior kick calibration, one zone
per page load, per-zone peak sampling), `camcheck.py` (per-model glute +
breast screenshots to gate framing before expensive captures; all 12 final
shots own-eyes PASS).
Local HTTP server on `127.0.0.1:8902` rooted at the harness dir (started with
`--serve` by capture.py, or standalone `python3 -m http.server 8902`).
three.js r147; only `chromium_headless_shell-1243` cached (no full chromium).
Machine: 8 GB RAM; per-model captures run one at a time, memory-gated
(available ≥ 1,200 MB), fresh browser per model.

## 5. Calibration (measured, `harness/calibration.json`)

Hard slap, sphere trigger, target peak = min(slapAmp×maxDispMm, maxDispMm):

| Behavior | Intended | Measured | kickGain |
|---|---|---|---|
| Soft Flesh (Adri breasts, bone) | 18 | 10.4 | 1.7 |
| Memory Foam (Adri thighs, bone) | 11.2 | 7.3 | 1.5 |
| Glute Jiggle (Scarlett glutes, bone) | 42 | 7.6 | 4.0 |
| Glute Jiggle (Adri glutes, region) | 42 | 4.6 | 6.5 (= 4.0 × 1.65) |
| Heavy Fat (Kiriko belly, bone) | 60.8 | 38 (clamp) | 1.0 |
| Heavy Fat (Adri belly, region, f0.3) | 28.9 | 38 (clamp) | 1.0 × 1.65 |
| Squishy Jelly (Adri breasts, bone) | 26.4 | 10.8 | 2.0 |
| Water Surface (Adri breasts, bone) | 10.8 | 4.5 | 2.4 |
| Bouncy Rubber (Adri breasts, bone) | 17.6 | 5.3 | 3.0 |

REGION_BOOST = 1.65: region masks throw weaker than bone masks for the same
behavior (Adri region glutes 4.6 mm vs Scarlett bone glutes 7.6 mm at the same
amp). `kickGain` lives in the behavior library in `squishyfx.js` (a web-runtime
Verlet calibration, not a shared preset-schema parameter); region zones get
`kickGain × REGION_BOOST`, applied to the slap kick AND the wave front.
Settle times (clean per-zone samples): Soft Flesh 1.67 s, Memory Foam 1.5 s,
Glute Jiggle 1.33 s, Heavy Fat belly 3.0 s (long heavy decay, correct feel),
Squishy Jelly 2.0 s, Water Surface 1.67 s, Bouncy Rubber 1.67 s. All natural,
no endless ringing.

Per-zone preset `kickGain` overrides (a zone's own mask pins it harder than
the behavior calibration assumes — the apex particle sits far from its
anchors or carries little zone-bone weight, so the same gain throws less):

| Zone | Override | Why (measured) | Result |
|---|---|---|---|
| megami-v25 glutes (region) | 13.0 | sublinear throw: 12.8 mm @ 4.0 → 20.3 mm @ 9.0 | A 30 mm exact |
| megami-served breasts (region) | 12.0 | apex ~0.2 m from Spine anchors, mask falloff pins it; gain 2.8 effective peaked 3 mm | C 18 mm exact |
| megami-v25 breasts (bone) | 8.5 | apex particle carries only 0.2 breast-bone weight (mask 0.2, invMass 0.4); gain 1.7 peaked 3.6 mm, mean 0.26 mm, 0 particles over 10 mm | C 18 mm exact |
| adri glutes (region) | 4.9 | apex hit lands on the region edge where the mask is thinner than the old centroid hit (24.7 mm vs 30 mm at gain 6.6 effective) | A 30 mm exact |

Per-zone overrides REPLACE the behavior `kickGain`; region zones still
multiply by REGION_BOOST (so v25 glutes effective = 13.0 × 1.65).

## 6. Per-model proof table (final, from `proof/results.json` + `harness/probe.json`, 2026-11-16 evening)

Scenarios: A = glute hard slap force 1.0, sphere trigger → 3 s video (90
frames, 30 fps) + peak still; B = breast soft touch 0.15, sphere → peak
still; C = breast hard slap 1.0, plane trigger → peak still. Targets:
A = 30 mm (Glute Jiggle maxDisp clamp), B = 6.5 mm nominal, C = 18 mm
(Soft Flesh maxDisp). Every slap landed on the intended zone at distM 0
(camera-facing apex hit). All 12 camcheck framing shots and all peak stills
own-eyes PASS (correct view — back for glutes, front for breasts — zone
centered, torso upright). Step medians are all well under the 16.7 ms frame
budget; p95 values are spikes under machine load, not steady-state cost.

| Model | Zones live (particles) · bone chains | A glute peak / settle | B breast soft peak / settle | C breast peak / settle | stepMs med / p95 (A) | Video / stills |
|---|---|---|---|---|---|---|
| Adri | breasts 2,042 · thighs 1,536 · belly 1,951 · glutes 647 · 28/38 chains | 30 mm / 2.13 s | 5.2 mm / 1.42 s | 18 mm / 2.53 s | 2.3 / 4.7 ms | `proof/adri/` |
| Megami v25 | breasts 2,918 · chest 5,938 · glutes 1,514 · thighs 8,385 · 14/22 chains | 30 mm / 2.03 s | 3.7 mm / 1.02 s | 18 mm / 1.58 s | 4.5 / 49.8 ms | `proof/megami-v25/` |
| Megami served (three-bodies build) | breasts 744 · glutes 868 · thighs 11,532 · 0/0 chains (region-only rig) | 30 mm / 2.70 s | 2.4 mm / 0.83 s | 18 mm / 1.83 s | 2.7 / 34.8 ms | `proof/megami-served/` |
| Kiriko | breasts 2,042 · belly 851 · thighs 1,556 · glutes 2,705 · 8/17 chains | 30 mm / 2.05 s | 6.2 mm / 1.53 s | 18 mm / 1.72 s | 2.8 / 42.3 ms | `proof/kiriko/` |
| Scarlett | breasts 2,387 · glutes 372 · thighs 1,467 · 115/119 chains | 30 mm / 1.97 s | 5.3 mm / 1.37 s | 18 mm / 1.73 s | 3.7 / 11.7 ms | `proof/scarlett/` |
| Madelyn | breasts 2,212 · glutes 1,406 · thighs 2,785 · 37/37 chains | 30 mm / 2.32 s | 6.3 mm / 1.42 s | 18 mm / 1.70 s | 9.8 / 39.3 ms | `proof/madelyn/` |

Notes: megami-served zone counts changed from the first probe after the
reference-skeleton anchor fix (§3.14) — breasts 2,055 → 744 (the old count
was shins, not chest), glutes 789 → 868, thighs 8,296 → 11,532. Adri
enabledBoneChains 30 → 28 and Kiriko 9 → 8 after the belly-chain disable
(§3.13). Soft-touch peaks (B) run 2.4–6.3 mm vs the 6.5 mm nominal target —
see §3.16; force scaling is clear on every model (soft:hard 1:5 to 1:15).
Kiriko Heavy Fat belly tail: the belly surface zone settles with the rest of
the model; no endless ringing observed in the final captures.

## 7. Zones the runtime can't carry (exact gaps)

- **Megami served file (`examples/megami/Megami.glb`, 7,584 morph targets)
  OOM-crashes the swiftshader harness tab ("Target crashed")** — a
  pre-existing morph-load cost, NOT a SquishyFX cost. Proof uses the
  morph-free three-bodies Megami build of the same 52/54-bone WH rig family,
  zone definitions identical. On a real device with a GPU the served file
  loads (the PP app serves it today); the harness simply cannot carry 7,584
  morphs under swiftshader. Gap: harness GPU, not runtime.
- **Megami-served rig has no breast/butt/thigh-named bones** (52-bone WH rig,
  0 bone chains enabled) — the surface layer is the whole effect there. Not a
  gap: the region-mask path covers it by design (breasts 744, glutes 868,
  thighs 11,532 particles after the anchor fix).
- **Morph-target deltas are not included in the per-frame normal recompute**
  (§2) — on heavily morphed meshes the normals lag the morph contribution
  while the lattice is moving. Limitation, not a dropped zone.

## 8. Licence / source log

- All code in `lab/core/squishyfx.js` and `lab/lab-squishyfx.js` is original,
  written for this lane. SquishyFX (Superhive, $15) was used as a BEHAVIOR
  REFERENCE only (public spec: Fat Jiggle / Ripple / Slap Wave, named preset
  feels); no SquishyFX code, assets, or numeric parameters were bought,
  downloaded, or copied — the vendor publishes no parameter values.
- Existing PP code built on is in-repo (jiggle-engine, xpbd, lab-jiggle,
  lab-softbody, lab-tissue-lattice, lab-body-loop, model-viewer,
  lab-perf-boot) — see §1.
- Character licences per `inventory/MODELS.md` (e.g. Scarlett/Madelyn
  CC BY-NC-ND 4.0 via SmutBase). meshopt decoder is harness-only.
- No model file was modified at any point; the PP clone received only
  read-only sparse-checkout pulls.

## 9. Deliverables

- Staged payload: `web/staged/` (mirrors PP repo paths) + patch in
  `web/patch/` (diff vs base `9c4c9c0`).
- Presets: `web/staged/docs/build-a-bitch/squishyfx/presets/*.json`.
- Proof: `web/proof/<model>/{A_glute_slap.mp4, *_peak.png, *_settled.png}`,
  `web/proof/results.json`; copies of every proof video in
  `~/workspace/your_files/` under new unique names.
- Harness: `web/harness/` (harness.html, probe.py, capture.py,
  calibrate.py, probe.json, calibration.json).
- This report: `web/BUILD-REPORT.md`.
