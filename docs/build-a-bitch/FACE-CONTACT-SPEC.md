# Face Contact — tongue / lips / teeth / jaw (Phase C spec)

**Status:** Spec + solver landed 2026-11-09. The solver core ships and is
unit-proven; the per-character face bake **waits on the GNM head** for the
character (for Megami: the GNM face lane). Nothing in this phase is proven
on the current pre-GNM head, and no proof may be faked on it — when the
head lands, the bake below runs and the proof standard in §5 applies.

**The requirement (owner, 2026-11-09):** when a tongue comes out it pushes
the jaw and teeth out of the way and pushes the lip down realistically,
like real life — the tongue never phases through lips or teeth.

## 1. The production pattern

Film and game face pipelines do not let solids interpenetrate and fix it
afterwards; they **de-intersect by driving the face**: lip-collision
passes push lip shapes apart, and JALI's central design decision —
**jaw drive and lip drives are independent control spaces** — exists
precisely so contact can be resolved by spending the mouth's own motion:
open the jaw, part the lips, and only then deflect the intruding surface.
That is the solver contract here.

## 2. Solver (landed, head-agnostic)

`solveArticulatorCoupling(points, oracle, drives, opts)` in the shared
collision core (Western Heart `game/js/collision.js`; this repo's runtime
consumes the same core):

- `points` — tongue surface sample points, head space.
- `oracle.sample(x, y, z, drives)` — signed distance to the mouth solids
  **as deformed by the current drives** (negative = inside a solid).
- `oracle.gradient(x, y, z, drives, out)` — field gradient.
- `oracle.classify(x, y, z)` — `'lower' | 'upper' | 'other'`: which
  assembly a contact belongs to (lower = jaw-driven, upper = lip-driven).
- `drives = { jaw (rad), lipLower (m), lipUpper (m) }` with limits
  (defaults: jaw ≤ 0.55 rad ≈ 31°, lipLower ≤ 20 mm, lipUpper ≤ 15 mm —
  inside the oral biomechanics ranges in `GAG-VOMIT-SCIENCE.md`).

Iteration (to a fixed point, max 4): worst lower-region penetration
spends jaw opening first (converted through the jaw lever, incisor drop
per radian), the remainder parts the lower lip; upper-region penetration
parts the upper lip; then every still-penetrating tongue point is
projected out along the gradient. **Exit condition: residual
penetration ≤ 0.5 mm** (unit-proven against an analytic mouth: a tongue
blade thrust through closed lips ends penetration-free with jaw and lips
visibly driven; a tongue at rest changes no drives).

## 3. Per-character face data (the bake that waits on the head)

```
customization/collision/<character>/
  <character>-face.json     format, frames, drive limits, region map ref
  <character>-mouth.sdf.json + .bin
```

- **Source meshes:** the GNM head's own solids — upper teeth + gums,
  lower teeth + gums (jaw assembly), lip volume (upper/lower), tongue
  rest shape. GNM carries head + eyeballs + teeth + tongue in one
  statistical space, which is why this bake is defined on the GNM head
  and not on the current head.
- **Frame:** head space (head bone bind frame). Grid over the mouth
  region only, voxel ≤ 2 mm (the mouth is a centimetre-scale contact
  problem; the body field's 8.5 mm is far too coarse).
- **Region segmentation:** a second Int8 grid, same lattice: 0 = other,
  1 = upper assembly, 2 = lower assembly, assigned at bake time from
  the source mesh each surface region came from. `classify()` reads it.
- **Drive deformation at sample time:** the field is baked at rest
  drives. Sampling with drives ≠ rest transforms the query point into
  each assembly's frame instead of re-baking: lower-assembly distances
  are sampled with the point rotated by `−jaw` about the TMJ axis
  (position recorded in the JSON, from the head's jaw joint) and
  translated by `−lipLower`; lip sub-volumes similarly. The oracle
  takes the min over assemblies — the same union semantics as the
  body field, and the sign is ray parity (see `COLLISION-SYSTEM.md`
  §2 — the index-rewrite and parity findings apply verbatim).
- **Tongue side:** tongue sample points come from the character's
  tongue rig/morph surface at the animated pose; the solver's
  deflections write back as tongue pose corrections, and the returned
  drives add to the performance's jaw/lip channels (they compose with
  the expression layer — contact is a floor the performance cannot
  violate, not a replacement for it).

## 4. What is wired now vs what waits

| Piece | State |
|---|---|
| Coupling solver + drive limits + region contract | **Landed**, unit-proven on an analytic mouth |
| Oracle interface (sample/gradient/classify under drives) | **Landed** as the solver's contract |
| Megami mouth SDF + region grid | **Waits** on the GNM head GLB (teeth/tongue in GNM space) |
| Tongue sample extraction from the GNM tongue | **Waits** on the same |
| Runtime hookup in the performance/expression layer | After the bake; the hook point is the jaw/lip channel composition |

## 5. Proof standard (when the head lands)

A tongue-out performance clip, before/after: before = performance drives
only (tongue clips lips/teeth, measured residual penetration reported);
after = coupling on (residual ≤ 0.5 mm, jaw/lip drive traces plotted —
the jaw visibly drops and the lower lip is pushed down as the tongue
passes). Parent watches the whole video before the owner sees it.
