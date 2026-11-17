# Rapier JS soft-body re-check (C-22) — 2026-11-17 (L5b/L5g, CEILING-COMPLETION)

## Question

Does any **stable** Rapier JS release now expose the soft-body API
(`SoftBodySet` / `SoftBody` / FEM solver) that exists in Rust rapier3d
≥ 0.36 — i.e. is C-22 (Rapier JS has no soft body) still true?

## Answer: YES, still true on stable. C-22 stays NOT-A-WIRE on stable.

## Evidence (all live, 2026-11-17)

### Stable channel

- Rust `rapier3d` max **0.36.1** (0.36.0 released 2026-09-25; its changelog
  confirms `SoftBodySet` / `SoftBody` / `SoftBodyBuilder` + FEM solver).
- JS `@dimforge/rapier3d-compat` latest **stable is still 0.21.0**
  (published 2026-09-25). No stable JS release ≥ 0.36-equivalent exists.
  The JS binding lags the Rust crate by a full minor-version generation.

### Canary channel — real, but not a release

- Canary `0.0.0-b716d37-20260925` **does** contain full SoftBody bindings
  (`SoftBody` / `SoftBodySet` / `SoftBodyDesc` / `SoftBodyMaterial` /
  `SoftBodySolver` / `Fem`, tear events) in both `.d.ts` and wasm.
- Re-proven by live probe, twice:
  - L5c (2026-11-17 ~13:00): `createSoftBody` works, `numParticles=8`,
    `numSoftBodies=1`; 120 steps under gravity, particle Y 0.8/1.2 → 0.2/0.6,
    bottom rests at y=0.2 on the ground, particle0 `(-0.2, 0.2, -0.2)`.
  - L5g (2026-11-17 ~15:12 UTC, `probe-canary-l5d.mjs`, canary tarball
    4,990,915 B in `canary-probe/`): **PASS, identical numbers** —
    `numParticles=8`, `numSoftBodies=1`, yBefore 0.8/1.2, yAfter
    0.2/0.6, minY 0.2, particle0 `(-0.2, 0.2, -0.2)`.
    (Note: the canary package's `version()` reports `0.21.0` — the canary
    carries the stable version string; the SoftBody API presence is what
    was probed, not the version string.)
- The canary is explicitly **no-stability-guarantee** and is not a shipped
  release. Wiring the lab's soft-body path to it would pin the game to an
  unreleased, unversioned build. That is not a wire.

## Consequence

- The lab's soft-body work stays on its own XPBD (`lab/core/xpbd.js`,
  `lab-softbody.js`) — no engine soft body is available to it on any
  stable JS release today.
- JoltPhysics.js 1.1.1 **does** expose a soft-body API in its JS binding
  (`SoftBodyCreationSettings`, `SoftBodySharedSettings`,
  `SoftBodyContactListener` — see `vendor/jolt/VERSION-PIN.md`), but no
  Jolt soft body was built, stepped, or measured in this lane. A Jolt
  soft-body evaluation is a follow-up lane, not a claim made here.
- Re-check again when a stable `@dimforge/rapier3d-compat` ≥ 0.36-equivalent
  is published, or when the Jolt soft-body evaluation lands.

## Probe artefacts

- `canary-probe/rapier-canary.tgz` (4,990,915 B) + extracted `canary-probe/pkg/`
  (workdir, not payload)
- `probe-canary-l5d.mjs` (workdir; L5g re-probe, PASS)
- `probe-rapier-canary-softbody.mjs` (workdir; L5c probe, wrong accessor name
  `positions()` — corrected to `particlePositions()` in the L5c re-run)
