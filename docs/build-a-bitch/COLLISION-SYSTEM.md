# Collision System — Architecture (body ↔ hair ↔ face contact)

**Status:** Phase A landed 2026-11-09 (continuation lane 3). Runtime core +
baker + first character bake (Megami) ship in Western Heart
(`game/js/collision.js`, `tools/collision/bake-collision.mjs`); this doc is
the physics-family contract both repos build against. Western Heart twin:
`docs/handoffs/COLLISION-SYSTEM-2026-11-09.md` (clean naming — the system
name in this repo never appears there).

**The order (owner, 2026-11-09):** collision between the models' own bodies,
industry standard, universal across all models, proven first on Megami. No
phasing anywhere. Canonical cases:

1. Hair touching shoulders **sits on** the shoulders, is pushed around and
   moved by them — never through skin.
2. A tongue coming out **pushes the jaw and teeth out of the way and pushes
   the lip down**, realistically — never tongue-through-lips/teeth clipping.

## 1. Shape of the system

Production real-time character contact is a **stack**, not one trick. Each
layer below is the pattern a named production system uses; the right column
is what ships here.

| Layer | Production pattern | Here |
|---|---|---|
| Analytic colliders | Unreal Physics Asset (PhAT): capsules/spheres fitted per bone; Unity Cloth & Magica Cloth 2 collider sets (sphere/capsule pairs) are the runtime surface hair/cloth collide against | Per-character collider set **fitted from the skinned bind pose** (radii = measured percentiles of dominant-joint skin vertices), posed per frame by bone |
| Baked distance field | AMD TressFX ships an SDF collision mesh (`.tfxmesh`) per character; Unreal mesh distance fields do the same job | Per-character SDF grid baked offline from the character's own skinned bind surface (head/neck/shoulders/chest region), Int16-quantized, trilinear-sampled at runtime |
| Solver | XPBD (Macklin, Müller, Chentanez 2016) + Small Steps (Macklin et al. 2019): positions are **projected** out of penetration every substep; contact is inelastic with Coulomb-style friction, so things **rest and drag** on surfaces instead of bouncing or sinking | The game's XPBD cloth (ported from jspdown/cloth, MIT) and the spring-bone hair solver both consume the shared collision core (`BodySDF.project`, `collideSphere/Capsule`, `applyContactFriction`) |
| Self-collision | Müller et al. 2007 (PBD) spatial-hash particle collision; Magica Cloth 2's high end is PointTriangle + EdgeEdge | Spatial-hash particle self-collision in the core, topological neighbours excluded. **Labelled honestly:** particle form is the real-time-budget version; PointTriangle/EdgeEdge is the documented upgrade path, not what ships |
| Facial contact | Film face pipelines run lip-collision de-intersection passes; JALI (Edwards et al.) separates jaw drive from lip drives so the mouth's own controls make room | **Contact-driven coupling** (`solveArticulatorCoupling`): penetration is measured against a drive-deformed mouth SDF; the solver spends jaw opening first, then lip parting, then deflects the tongue along the field gradient — iterated to zero residual penetration. See `FACE-CONTACT-SPEC.md` |

Two solver consumers existed before this system and are **kept**, not
replaced: the spring-bone hair driver (Tekken/DAZ chain pattern) and the
XPBD cloth. This system is the shared collision layer both plug into
(`opts.collision`), built by `collisionSetFromData()` from baked data.
A character with no baked data simply gets no set (fail-silent, as before).

## 2. The SDF bake (the part that has to be exactly right)

The bake failed three predecessor sessions; the failure is root-caused and
the fix is part of this architecture because every future character bake
depends on it:

1. **BVH index rewrite.** `new MeshBVH(geometry)` in three-mesh-bvh
   **rewrites the geometry's index buffer** by default. Any code that maps
   `closestPointToPoint`'s `faceIndex` back through the *source* index
   array then reads the wrong triangle. Measured on Megami: 1178/2000
   sign mismatches (59%). The baker builds the BVH with
   `{ indirect: true }`, which leaves the geometry untouched and the
   lookups exact.
2. **Sign = ray parity, not the closest-triangle normal.** The collision
   surface is a **union of shells** (body shells that touch and overlap —
   arms resting on the torso, layered lip/face shells). For a union,
   "inside" *is* the parity definition; the normal test disagrees with
   parity exactly in shell-contact zones, and there parity is correct.
   Majority of 3 skew BVH rays per oracle query; grid cells take signs
   from an exact per-row parity sweep (one ray per row).
3. **Hard gates on every bake** (a bake that fails any gate does not
   ship): ground-truth points on bone axes must read inside, clear
   points outside; row-sweep vs 3-ray oracle agreement ≥ 99% on random
   cells; **zero-level fidelity** — random points on the collision
   surface must read ≈ 0 in the baked grid (max ≤ 1.25 voxels). The
   zero level is what hair rests on; this gate is the surface itself.

## 3. Per-character data spec (shared format)

One directory per character, produced by the baker, consumed identically
by both repos' runtimes:

```
customization/collision/<character>/
  <character>-collision.json   format "wh-collision/v1" (WH naming)
  <character>-body.sdf.json    grid header: origin, voxel, dims, quant
  <character>-body.sdf.bin     Int16 grid, x-fastest, metres = raw × quant
  <character>-face.json        face contact set — see FACE-CONTACT-SPEC.md
```

- **Colliders:** `{type:'sphere', bone, offset, radius, margin, friction}`
  and `{type:'capsule', boneA, boneB, radius, margin, friction}`. `margin`
  adds the simulated thing's own radius (hair clump thickness) at runtime.
  Radii are fitted, never hand-typed.
- **SDF frame:** the field is baked in bind-pose world space and follows
  one frame bone (`Spine2` for Megami) by bind-inverse at runtime — the
  field is rigid in that frame; the analytic colliders cover the parts
  that articulate away from it (head sphere, arm capsules).
- **Region:** head/neck/shoulders/chest (Megami: x ±0.56, y 0.92–1.77,
  z ±0.46 at 8.5 mm voxels). Characters are baked per model — per-character
  isolation: data is per character, the core is shared.
- **Face set:** a separate, finer field in head space with region
  segmentation (upper/lower assemblies) — spec in `FACE-CONTACT-SPEC.md`.

## 4. Runtime contract

- `collisionSetFromData(bodyRoot, data, sdfBody)` resolves bone names
  against the **body's** skeleton (colliders live there, not on the hair
  part) and captures the SDF frame's bind inverse. Call in bind pose.
- Per substep the consumer poses the set (bone world positions), then
  every simulated point is projected: capsules/spheres first, then the
  SDF, with friction applied on any contact (tangential velocity scaled
  by `1 − μ`, inward normal velocity removed — resting contact).
- Deterministic: fixed substep order, index-order iteration, no
  wall-clock dependence inside the solve. The proof harness steps the
  same way the game does.

## 5. Licence log (honest; per standing rule licence is logged, never a gate)

| Component | Source | Licence |
|---|---|---|
| Collision core (`collision.js`) | This project | Own code; algorithms from the cited papers |
| three-mesh-bvh (bake + vendored by the game) | gkjohnson/three-mesh-bvh | MIT |
| three.js | mrdoob/three.js | MIT |
| XPBD cloth | Ported from jspdown/cloth (© 2023 Harold Ozouf) | MIT |
| Spring-bone hair solver | This project, mirroring Tekken 7 / DAZ chain data patterns | Own code |
| XPBD / PBD / Small Steps | Macklin et al. 2016; Müller et al. 2007; Macklin et al. 2019 | Published algorithms |
| JALI drive separation | Edwards et al., JALI (2016) | Published method, own implementation |
| TressFX SDF pattern | AMD GPUOpen | Pattern reference; no TressFX code ships |
| Magica Cloth 2, Unreal PhAT, Unity Cloth | Commercial | Documented as the production patterns mirrored; not pulled (engine/asset-store products, not libraries) |

## 6. Proof standard

Phase B (Megami) is not done on unit tests: it is a **video** — the same
head motion run with collision off (current shipping behaviour: hair
phases through the shoulders) and on (hair rests on the shoulders and is
pushed around by them), with **measured penetration** for both runs
sampled against the baked field. The parent watches the whole video
before the owner sees it. Numbers + video land with the Phase B PR.
