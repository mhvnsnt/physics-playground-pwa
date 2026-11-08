# Roku intake — PARTIAL (Blender inventory pending, slot wait)

Private only, staged only. No blend was edited, moved, or overwritten here.
Source files were read in place only.

## Files found (NOT the bare names in the task — see mapping)

Task named `Roku_V1_packed.blend` / `Roku_Smutbase_V2.0.blend` inside
`~/workspace/browser_downloads/sess-2295507558/`. That directory does NOT
contain files under those bare names. It contains these browser-download
names, matched by size:

| Version | Actual file on disk | Size (bytes) | Creator (per task) |
|---|---|---|---|
| V1 | `browser-download-20261104T232432.089070970Z-5-Roku_V1_packed.blend` | 662,500,365 (matches task size) | gifdoozer |
| V2 | `browser-download-20261104T235546.692489939Z-7-Roku_Smutbase_V2.0.blend` | 145,954,540 (matches task size) | Cabot |

## SHA-256 — read-only check, 2026-11-05

- V1 computed: `e3b9195254d49a3283fbd5b0b0bb5402416aa0c4d4e97c2bd6bafb9e7d54346d`
- V1 site SHA stated in task: `e3b9c1f3db5ce6cfd9f9aa3ab8c0f16f9f5c1a8afc2dcf8cbd5c8cc5dfc7b4`
- **V1 result: DOES NOT MATCH the stated site SHA** (shares only the `e3b9`
  prefix, diverges after that). Flagged hash-unverified — never claim clean.
- V2 computed: `2ca4b410a585bd711cb5fe022af33625e9ba622bc03b9059c3803774d3729a9e`
- V2 stated file SHA in task: identical to computed — but per task that
  file SHA does NOT match the site mirror SHA, so **V2 is also flagged
  hash-unverified, never claim clean**.
- Both versions are therefore hash-unverified against their site sources
  on the evidence available in this job. Neither is presented as verified.

## Blender inventory — PENDING

`inventory.py` (in this folder) has NOT yet run on either blend: a sibling
Blender job (Adri/Kiriko/Qhala 143 renders) holds the single-Blender slot,
and this job runs one Blender at a time. When the slot clears, inventory
runs V1 first, then V2, one at a time, and this file is completed with:
mesh/armature/action counts, bone counts, face/tongue/jiggle bones,
shape keys, materials/images, character match vs Jay's stills, and the
main-version recommendation.

## Status

- PARTIAL — SHA + file mapping done; Blender inventory, character match,
  and recommendation still owed. This file will be updated in place when
  the inventory runs; do not treat this partial as the finished intake.
