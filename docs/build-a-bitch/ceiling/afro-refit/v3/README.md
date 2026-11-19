# Megami Afro v3 — Collision Proof

**Build:** REFIT-FINAL afro (sha256 `b671d07e…`) with the v3 true-collision fix
(`collideMass` in the deform path: per-frame SDF projection of the deformed
mass to the body surface + 3 mm standoff, temporal damping 0.65, spatial
smoothing 3 iters λ0.65, hard-projection pass + guide-bisection fallback).

**Gate (work/gate-v3.json): 160/160 frames, 0 inside verts, 0.0 mm max
penetration, 0 frames with penetration.** v2 for comparison: settled 10,591
inside / 56.6 mm, turn 40,803 / 88.8 mm, sway 37,336 / 110.9 mm.

**Video:** `after.mp4` — 160 frames, 640×960, 20 fps, 8.000 s, H.264,
sha256 `34c5f362a75356d866a367aff53b7f0b034f5d9b4ece32487dcad7c4fd368e21`.
`before.mp4` is the v2 proof's after video (same choreography, same camera).

**Render record:** the driver reported DONE once with 57 black placeholder
frames (f020–f076, from wedged attempts) — caught by a parent brightness
scan, deleted, and re-shot. Final assembly was gated on a full scan: 160/160
frames present, zero black, zero undersized. The stall's root cause was the
:8843 server dying in a VM restart (ERR_CONNECTION_REFUSED), not the
SwiftShader wedge — check :8843 first on any future stall.

**Files:** `frames-after/` ×160 · `side-by-side/sbs-f044.png` (turn peak)
and `sbs-f133.png` (sway peak) · `shoulder/f128.png`, `f133.png`,
`f138.png` · `measures-after.json`, `summary-after.json`, `measures/`.

**Notes (not defects per owner ruling):** the fringe over her eyes is kept
— he likes it. Flat blade shards at both sides are the pre-existing blade
family, never raised by him. No PR / no merge for this proof without the
owner's word.
