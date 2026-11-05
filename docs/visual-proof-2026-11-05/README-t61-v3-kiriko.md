# t61-v3 Kiriko walk (hip-height fix)

Replaces t61-v2 Kiriko only. Pond/Adri unchanged.

## Root cause
`--upright-hips` forced raw local +Y to world +Y. Genesis `hip`/`pelvis` rest has local +Y → world **−Y**, so the correction was a **180° pelvis flip** that collapsed thighs into a squat and lifted both feet mid-cycle.

## Fix
1. Align **rest-up axis** (not raw local +Y) to world +Y.
2. Map hips → Genesis **`pelvis`** (parent of thighs), not `hip`.
3. Soften thigh/shin FK 40% toward rest (`stand-legs`) for normal walk height.
4. Render: per-frame armature Z so lowest mesh stays on ground (at least one foot plants).

## Deliverable
- Slug: `kiriko-walk-t61-v3`
- 720×1280 @ 24fps, 8.0s (walk cycle looped), ground, locked cam
- Clip: `Walk_Loop__retarget_ual` on `examples/kiriko/Kiriko_walk_phone.glb`
