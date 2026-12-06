# PMX → FSMP adapter (design + field map, ready to build)

**Why:** FSMP (Bullet bone chains in `lab/core/fsmp.js`) is the Playground's strongest physics and its bottleneck — configured for Adri only, because every other character needs a hand-made physics config and the repo rule is never invent an XML. PMX solved this: the physics ships inside the character file, in a published spec.

**Pulled:** `game-pulls/pmx/mmd-parser` (MIT, takahirox) — a working PMX parser whose source lays out the exact rigid-body and joint records. The full PMX 2.0/2.1 spec is community-published; MMD is freeware; each model's own terms are its maker's (check per model, as always).

## Field map (PMX → FSMP config)

| PMX rigid body | FSMP | Notes |
|---|---|---|
| shape type 0/1/2 (sphere/box/capsule) | collider shape | direct |
| size (radius / box dims / capsule radius+length) | collider size | direct, metres both sides |
| position + rotation (relative to its bone) | collider offset on the bone | direct |
| mass | body mass | direct |
| move damping / rotation damping | linear/angular damping | direct |
| restitution, friction | restitution, friction | direct |
| group + non-collision group mask | collision groups | PMX uses 16 groups with an inverted mask (bit=1 means NO collision) — flip the mask on import, this is the classic PMX trap |
| type 0 static / 1 dynamic / 2 dynamic+position | static / dynamic / bone-follow | type 2 = physics drives the bone — our chain bones |

| PMX joint (6DOF spring) | FSMP chain joint | Notes |
|---|---|---|
| position/rotation limits (min/max per axis) | joint angular limits | direct, radians |
| spring position / spring rotation constants | chain stiffness per axis | these are the PMX equivalent of our measured stiff — an imported PMX girl arrives with maker-tuned springs, which then get verified by the Daldri-method bake like everyone else |
| body A / body B | chain parent/child bodies | direct |

## Build order when the wiring agent picks this up
1. Parse with mmd-parser (already pulled) — extract rigidBodies + joints arrays.
2. Emit FSMP config in the exact shape Adri's hand-made config uses (read hers first — match the reference).
3. First test subject: a PMX model whose maker terms allow it, run beside Adri in the lab, compare chain behaviour.
4. Imported springs are DRAFT until bake-verified (intake rule).

**Status:** adapter designed, parser pulled, field map written. Code not yet written — it belongs to the wiring build that owns repo work, and this file is its spec.
