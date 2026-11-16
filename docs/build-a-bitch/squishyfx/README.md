# SquishyFX-native — PP web runtime port

Clean-room, original-code port of the **observable behavior** of SquishyFX
v3.49 (Fat Jiggle + Ripple + Slap Wave) into the physics-playground-pwa web
runtime (three.js r147, runs live in the browser, no bake). The paid add-on
($15, Superhive) was **not** bought, downloaded, or cracked. Its public
behavior spec is `spec/BEHAVIOR-SPEC.md` in the
`_squishyfx-native-20261116` lane workdir; the free-tool survey is
`survey/FREE-TOOLS.md`; the model inventory (native topology, rigs, zone
bones) is `inventory/MODELS.md`.

## What exists already (built on, not replaced)

| File | What it does | SquishyFX use |
|---|---|---|
| `lab/core/jiggle-engine.js` | Shared Verlet-rope bone-chain engine (detectChains by name regex, buildRope/stepRope/poseBones, kickAt, applyProfile). Defaults 60 / 1.4 / 1.0. | **Bone layer, delegated.** `squishyfx.js` calls `JiggleEngine.create` + `kickAt` (force-scaled power). No second rope solver. |
| `lab/core/xpbd.js` | XPBD core ported from Physics-sandbox-playground (Body/Distance/Volume/ShapeMatch/Solver). | Vocabulary shared: the surface lattice is a Verlet lattice in the same family (distance edges + rest-shape springs). |
| `lab/lab-jiggle.js` | Jiggle Bones lab (duplicates the rope engine; tap = fixed-power kickAt 0.055). | Reference UI pattern; `lab-squishyfx.js` mirrors its ctx/listener shape. |
| `lab/lab-softbody.js` | Verlet/XPBD on a generated icosahedron blob (weld-by-position, volume pressure, strain colors). | Proves the weld + Verlet-on-mesh pattern in-repo; this port applies it to a real character GLB. |
| `lab/lab-tissue-lattice.js` | Tissue params + stepLattice2D + stepTissue; XPBD defaults. Sources: Physics-sandbox-playground + Funnel-and-rod. | Parameter heritage (XPBD substeps/compliance). |
| `lab/lab-body-loop.js` | LIFE body loop; jiggle as an energy scalar. | Untouched. |
| `model-viewer.js` | Poke tap → fireJiggleImpulse → v6Jiggle / window.Jiggle. | Extended: SquishyFX `slap()` first (exact hit point + direction), existing paths as fallback. |

Upstream repos Funnel-and-rod and Physics-sandbox-playground are **not**
reachable as `mhvnsnt` repos via the GitHub API (404, checked 2026-11-16);
the in-repo ports above — which cite their source paths in their headers —
are the surviving code, and this port builds on those.

## New files (this payload)

| File | What it is |
|---|---|
| `lab/core/squishyfx.js` | Core runtime module (UMD `window.SquishyFX`). Surface Verlet lattice on the native GLB topology; zone masks from the mesh's own skin weights; region masks where no bone exists; ripple via edge coupling; Slap Wave sphere/plane triggers; force-scaled `slap()`; shader-injected displacement; per-model presets. |
| `lab/lab-squishyfx.js` | Lab UI (`Lab.labs.squishyfx`): preset load, Soft touch / Slap buttons, wave-mode chips, per-zone chips, tap-to-slap (force follows tap speed). |
| `docs/build-a-bitch/squishyfx/presets/<model>.json` | Per-model presets (PRESET SCHEMA v1, shared with the Blender lane): `adri`, `megami-v25`, `megami-served`, `kiriko`, `scarlett`, `madelyn`, `three-bodies`. |
| `lab/lab-perf-boot.js` (edit) | PerfLoad `physics` group loads `lab/core/squishyfx.js` (after `jiggle-engine.js`) + `lab/lab-squishyfx.js` (after `lab-jiggle.js`). |
| `model-viewer.js` (edit) | `fireJiggleImpulse(target, point, dir)` tries SquishyFX `slap()` first. |

## How the surface layer works

1. **Zones from the model's own weights.** For each preset zone, the mask
   is the sum of `skinWeight` over the zone's joints (`skinIndex` /
   `skinWeight` attributes), threshold 0.08. Where the inventory proves no
   bone exists (all bellies; Adri/Kiriko/v25 glutes), the mask is a
   **labelled region mask**: anchor-joint weights × radial falloff from
   the nearest anchor joint. Presets say `region: true` on such zones.
2. **Native topology, no proxy.** Zone vertices are welded by position
   into lattice particles (seam-split duplicates share one particle, so
   no seam cracks). Distance edges come from the mesh's own index.
   Nothing is decimated, proxied, re-topologized, or stripped.
3. **Ripple is propagation, not a faked sine.** An impulse at one point
   travels across the surface through the edge constraints and rings out
   with damping — waves radiate from the exact hit point and continue
   after the collider leaves (spec §2).
4. **Slap Wave (spec §3).** Every `slap()` auto-fires a wave: an
   expanding-sphere front or a plane sweep along the hit direction, at
   `rippleSpeedMs` (m/s), re-kicking particles as the front passes.
   Stacks with Fat Jiggle on the same zone.
5. **Force-reactive (spec §1).** `slap(point, dir, force01)`: 0.15 soft
   touch → small wobble; 1.0 full slap → full `maxDispMm` throw, along
   the hit direction, contact area moving most, decaying natural settle,
   no noise (Verlet + edge relaxation, no random term in the settle).
6. **Non-destructive display.** Per-frame displacement goes into a
   `aSqfx` vertex attribute, added to `transformed` after `begin_vertex`
   and before skinning via `onBeforeCompile`, so skinning, morphs, and
   animation apply on top. Detach zeroes the attribute and restores the
   original `onBeforeCompile` — disable = exactly the original mesh.
7. **Kick calibration (measured 2026-11-16).** A one-step Verlet
   velocity coasts ~1/(1-retain) before the spring catches it, so an
   unscaled kick of X mm peaked near 10X and saturated every zone at
   its clamp — a soft touch read the same 18 mm as a hard slap. Velocity
   kicks are therefore expressed in *achieved-displacement* units and
   multiplied by `kickScale = 1 - retain`, applied to the slap kick and
   the wave front alike, so a kick of X mm peaks near X mm and force
   scaling survives.
8. **Normals follow the displacement.** While the lattice moves, vertex
   normals are recomputed per frame from (rest + displacement) on a
   scratch geometry and written back via `setXYZ` (works on r147
   interleaved attributes); the authored normals are restored on settle
   and on detach. Without this the displaced surface reads as flat
   faceting at close range (proven by a no-SquishyFX control render,
   which is smooth). Limitation: morph-target deltas are not included
   in the recompute, so on heavily morphed meshes the normals lag the
   morph contribution while the lattice is moving.

## Runtime bone-name gotchas (measured 2026-11-16)

- three.js r147 exposes **sanitized** bone names: dots stripped
  (`DEF-thigh.L` → `DEF-thighL`), case shifts (`Hips` → `hips`),
  driver suffixes (`abdomenLower` → `abdomenLower(drv)`). Presets are
  written in raw glTF names (the inventory's names); `squishyfx.js`
  normalizes both sides (lowercase, drop `(…)`, drop non-alphanumerics)
  when resolving joints.
- glTF-Transform exports **interleave** vertex attributes: raw
  `.array[v*4+k]` reads of `skinIndex`/`skinWeight` return garbage
  (joint indices like 18962 on a 727-bone rig, weights of 1.68 / −0.99).
  All skin/position reads go through the `BufferAttribute` item getters
  (`getX/getY/getZ/getW`), which honor stride/offset.
- Do **not** override `customProgramCacheKey` with a constant: it
  collapses distinct materials onto one program and fails validation
  (Shader Error 1282). The new `onBeforeCompile.toString()` already
  changes the default cache key.

## Bone-layer caveats (inherited, not introduced here)

- `JiggleEngine`'s `butt` category regex includes `/cheek/`, so it ropes
  **face cheek bones** as butt chains (Adri: 8 one-bone chains).
  `squishyfx.js` disables pure-cheek chains (a chain counts as a butt
  chain only if a bone names butt/glute); the upstream regex is untouched.
- The bone layer is global stiffness/damping (60 / 1.4 defaults); per-zone
  bone tuning is via the preset's `bone.sizes`, same as `lab-jiggle.js`.

## Preset numbers

All numbers are **our tuning** from the named preset feel
(`BEHAVIOR-SPEC.md` §5) + headless-harness eye-tuning (see
`BUILD-REPORT.md` in the lane workdir). The vendor publishes no parameter
values; nothing here is copied from the paid tool. Per-zone fields follow
PRESET SCHEMA v1 in the lane `CHECKPOINT.md`.

## Proof

Headless harness (`web/harness/` in the lane workdir): Python Playwright
+ swiftshader, same pattern as `_three-bodies-20261109/capture.py`.
Per model: glute hard slap video (sphere trigger), breast soft-touch and
breast hard-slap (plane trigger) peak stills + numbers (peak mm, settle
time, step ms). See `web/proof/` + `web/BUILD-REPORT.md`.

## Licence log

- `lab/core/squishyfx.js`, `lab/lab-squishyfx.js`, presets, this README:
  our own original code, written for Physique Lab.
- Built on: `lab/core/jiggle-engine.js`, `lab/core/xpbd.js`,
  `lab/lab-softbody.js`, `lab/lab-tissue-lattice.js` (in-repo, own code;
  their headers cite Physics-sandbox-playground / Funnel-and-rod sources).
- SquishyFX (Auron3D, $15, Superhive): behavior reference ONLY — not
  bought, downloaded, or cracked. No SquishyFX code, assets, or
  parameters are in this payload.
- Meshopt decoder in the harness (`meshopt_decoder.js`, MIT, meshopt
  project) is a test-harness dependency only, not part of the payload.
- Character licences: see `inventory/MODELS.md` (e.g. Scarlett/Madelyn
  CC BY-NC-ND 4.0 via SmutBase); no model file is modified by this lane.
