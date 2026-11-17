# OpenFACS — pull + verification (L7, 2026-11-17)
Closes C-75 item (5) and the C-69 remainder: OpenFACS was mentioned in W18
docs only, never pulled. This doc is the pull.

## Source (verified live via gh api, 2026-11-17)
- Repo: **phuselab/openFACS** — "openFACS : an open source FACS-based 3D
  face animation system" (PHuSe Lab, University of Milan)
- Default branch: **master**, HEAD commit
  **3fe3ba655d38dff6ff168aaad76ef261166c651a**
- Licence: **MIT** — verified by reading the LICENSE file itself
  ("MIT License, Copyright (c) 2019 PHuSe Lab"), not just the API field.
- Size: ~52 MB. Last push 2021-12-16 (inactive since; the paper is 2019).
- Paper: Cuculo V et al., "OpenFACS: An Open Source FACS-Based 3D Face
  Animation System", Springer 2019, DOI 10.1007/978-3-030-34110-7_20.

## What it is
A standalone, cross-platform FACS-based 3D face animation system with a
Python API for real-time dynamic facial expressions on a 3D character.
The bundled 3D model (~10,000 vertices / ~17,000 triangles) was built in
DAZ 3D (free software) and is managed in Unreal Engine 4 in the paper's
implementation; the repo ships the application + Python interface + usage
examples. Action Units are manipulated directly (FACS AUs as the reference
for muscle activations).

## How it wires into this repo (no vendored source)
OpenFACS is NOT vendored here (repo has no root LICENSE; pin + hash make
the fetch reproducible — same convention as the Diffeomorphic pull, PR #200).
The wiring point is the FACS layer the finding already ranks:
- **Py-Feat / OpenFace → AU traces** (measured performance) →
  **OpenFACS AU semantics** (which AU drives which muscle) →
  **our ARKit-52 / morph drivers** (W15/W16 mappings; Spec A own FACS
  drivers in the W18 clean-room spec).
- AU 13/14 = cheek-tent codes (finding C-69): the AU table already in-repo
  (`docs/work-archive/facs-wiring/facs_tables.json`) is the inventory;
  OpenFACS is the reference implementation for how those AUs combine into
  expressions. FACS gives no AU→mm displacement numbers and no citable AU
  onset/apex/offset durations in ms (C-69 open gap) — timing must come from
  measured performance (Py-Feat/OpenFace traces), not from OpenFACS.

## Licence (logged honestly; licence is never a gate)
MIT (2019 PHuSe Lab) — shippable-free (bucket A). No licence conflict.
The FACS Manual itself (500+ pp, Ekman/Friesen/Hager) stays PAID,
methods-reference only — not pulled, not needed for this wiring.

## Limits
- Last push 2021; UE4-era project. No claim is made that it builds cleanly
  on a current toolchain — that is a follow-up build check, not this pull.
- The DAZ-built bundled model is a reference model, not one of our models;
  no model of ours was re-rigged from it in this lane.
- No Blender path ships with OpenFACS; the Blender side is our own Spec A
  drivers (blocked on W1/W0 per C-47), not this pull.

## Fetch (reproducible)
```
git clone https://github.com/phuselab/openFACS.git
git -C openFACS rev-parse HEAD   # 3fe3ba655d38dff6ff168aaad76ef261166c651a
```
