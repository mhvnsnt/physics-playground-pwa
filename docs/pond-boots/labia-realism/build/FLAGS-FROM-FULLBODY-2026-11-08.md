# Flags from the Pond full-body life v10 probe — for the pelvic build agent

Written by the parent, 2026-11-08 ~12:53, from the full-body coordinator's verified report (coordinator cc4fca4f, completed 12:53). The pelvic build runs ON the v10 bake, so read this before building. Do not build on the old v7 bake.

## Flag 1 — Pelvic probe gap numbers are NOT trustworthy (must fix before the rest gate)
- The pelvic probe's rest labia gap reads 360.8 mm and its W1 gaps are null. The x-split fails because the body is translated; the coords are object-space, not armature-space. The correct transform is written in the probe script but disabled with `if False`.
- The build's `evaluated_gap_mm` has the same flaw. The rest gate MUST use armature-space coords, or it measures garbage.

## Flag 2 — Thigh euler reads 0.0; thighs carry NO Y-spread
- Thigh euler reads 0.0 because the thighs are quaternion-keyed, and tailY − headY = 0.0 at all 9 probe frames — there is NO Y-spread at all.
- A thigh-ROT_Z `pelvic_spread` driver has nothing to read. Drive spread from thigh direction, or leave it manual. Do not ship a driver that reads a constant 0.0.

## Flag 3 — Blender 5.2 Action API: counts silently wrong, NOT a crash
- `Action.fcurves` raises AttributeError in Blender 5.2. The pelvic build's uses (build_pond_pelvic.py lines 668 and 828) are guarded by `hasattr`, so they degrade to **0, not a crash** — but any gate that checks the count reads 0 instead of the true 253 and is silently wrong.
- Working call (verified: 253 fcurves, 80 bones): `act.layers[0].strips[0].channelbag(slot).fcurves` with `slot = list(act.slots)[0]` (`channelbag` is a method taking a slot, not a property). Apply this fix for correct counts.

## Sequencing (Jay's call, 2026-11-08 ~12:19)
v10 bake FIRST (fresh dispatch owed when the lock frees after Adri's video + likeness Phase 3) → pelvic build ON the v10 bake → life layers → ONE combined re-render (pelvic closed + full-body life). The bake needs `--situp-share` start 0.5 and `--hip-z-scale` set from the source hip signal WITH a sign check (the bake's hip signal is inverted — scaling it as-is makes it worse). Breathing amplitude stays TUNED (0.12), not measured.
