# W10 FSMP — version pins

## Sources (all FETCH-VERIFIED, see the study reports)

| Item | Pin | Licence | Where |
|---|---|---|---|
| FSMP (HDT-SMP for Skyrim) | DaymareOn/hdtSMP64 @ `e52ad96` (HEAD, verified by `git rev-parse`) | **GPL-3.0** (LICENSE head reads "GNU GENERAL PUBLIC LICENSE Version 3, 29 June 2007") | `study/` (S1–S4 cite file:line from the on-disk clone); the ported module in this dir carries the GPL-3.0 LICENSE copy |
| BodySlide (decoupled reference) | ousnius/bodyslide-and-outfit-studio @ `f1bb94d4` (HEAD) | — (study only, not shipped) | `study/` citations only |
| Ammo.js carrier | kripken/ammo.js @ `c8779e60159d428f11ff1eb553dc9b6b6e2d317a` (re-verified at vendoring) | zlib (LICENSE head confirmed) | `vendor/ammo/` (ammo.wasm.js 453,324 B, ammo.wasm.wasm 750,028 B) |
| Shipped FSMP XML example | Nexus HDT-SMP on Weapons Tutorial, mod 76813 (fetched 2026-11-17 01:49 UTC, transcribed verbatim) | — (reference only) | `study/fsmp-example-tassel.xml` |

## Units (finisher decision, recorded — do not change silently)

FSMP/Skyrim XML values are in Skyrim units. The Adri XML (`adri-fsmp.xml`)
is authored **natively in metres in three.js Y-up space**, so in the port
`scaleSkyrim = 1` and gravity is `(0, -9.8, 0)`; wind up is `(0, 1, 0)`.
The C++ `scaleSkyrim = 1 / 0.01425f` conversion (`hdtConvertNi.h`) is
documented in S4 and NOT applied — the XML is already in the port's units.

## Port

- `fsmp.mjs` (core) + `fsmp-xml.mjs` (reader) + `fsmp-frame.mjs` (frame
  pipeline) + `fsmp-spring.mjs` (stiff-spring force) +
  `fsmp-collision.mjs` (HDT custom collision) + `fsmp-naturalis.mjs`
  (Naturalis rules) + `fsmp-cbpc.mjs` (CBPC spheres) +
  `fsmp-tongue.mjs` (tongue sliding on the W8W9 teeth SDF).
- Tests: `fsmp.test.mjs` — **25/25 pass** (`node --test fsmp.test.mjs`,
  2026-11-17).
- Adri XML: `adri-fsmp.xml` — **52 bones, 158 constraints, 0 warnings**.
- Generators (the XML/assets are generated, not hand-written):
  `gen-cheek-grid.mjs`, `gen-cbpc.mjs`, `gen-tongue.mjs`.
- Runtime hook: `lab/core/fsmp.js` (thin UMD loader, `window.FSMP`).

## Study reports (the port's correctness record)

`study/S1-solver-loop.md`, `study/S2-bones-constraints-colliders.md`,
`study/S3-xml-format.md`, `study/S4-loader.md` — all 7 S4 gaps closed with
file:line citations from the on-disk clones only. Open items recorded in
W10-REPORT.md §Known gaps (not hidden): `getMotorFactor` has no definition
on disk; Bullet `ci` defaults when the XML omits a field are not
established (the port REQUIRES every bone field explicit); the Ammo
carrier deviations (solver info, 6DoF spring v1, no manifold injection).
