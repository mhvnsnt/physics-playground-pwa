# W19 — Sketchfab STAGED (LOGIN-GATED — NOT downloaded)

Status 2026-11-16: every model below was verified through Sketchfab's PUBLIC
API (`GET /v3/models/{uid}` — no auth needed for metadata). The Download API
(`GET /v3/models/{uid}/download`) was probed WITHOUT a token and returns
**HTTP 401 `{"detail":"Authentication credentials were not provided."}`** —
proven on 2026-11-16 for both a bathroom model and a food model. No file was
downloaded, no account was created, no sign-in was attempted by this lane.
**Exact blocker: a free Sketchfab account + API token (or OAuth) for the
Download API, provisioned by a signed-in lane.** Nothing here is faked.

Licence rule applied: CC0/CC BY only; NC/ND/Standard EXCLUDED. Licence is
taken from the API `license.label` field, NOT the model title — one title
lies (see TP roll note).

## Bathroom v2 — staged fixtures (highest priority)

| # | model | user | licence (API field) | tris | downloadable | URL |
|---|---|---|---|---|---|---|
| 1 | CC0 - Toilet Paper Roll | plaggy | **CC Attribution** (title says CC0 — API licence field wins) | 456 | yes | https://sketchfab.com/3d-models/cc0-toilet-paper-roll-6d5284b842434413a17133f7bf259669 |
| 2 | Toilet | hippostance | CC Attribution | 10,492 | yes | https://sketchfab.com/3d-models/toilet-132a8ee2af3a40d39d270fbed3d3666c |
| 3 | Dirty Toilet (alternate) | shedmon | CC Attribution | 3,038 | yes | https://sketchfab.com/3d-models/dirty-toilet-389d5427a1f344c4aa4883ec5a6aaf05 |
| 4 | toilet d (alternate) | Professor_E12 | CC Attribution | 725 | yes | https://sketchfab.com/3d-models/toilet-d-4a78e34ba11f45e4b2c00f486460e5c4 |
| 5 | Toilet Suite Kohler Reach 5233A-0 | markstead | CC Attribution | 23,604 | yes | https://sketchfab.com/3d-models/toilet-suite-kohler-reach-5233a-0-9ca4dbaced804954922d34d3b31dd6d7 |
| 6 | Bathtub | roughdominator | CC Attribution | 8,639 | yes | https://sketchfab.com/3d-models/bathtub-3350f81025974c53808a2efd2b31d4fd |
| 7 | Bath with sink (sink replacement candidate) | patrakeevasveta | CC Attribution | 4,464 | yes | https://sketchfab.com/3d-models/bath-with-sink-800d3c5569b94abfa2da7976504d589d |
| 8 | Bath and Curtains | OsianOHM | CC Attribution | 36,036 | yes | https://sketchfab.com/3d-models/bath-and-curtains-520df9a8f271449c9aceab6d6e1fd785 |
| 9 | Shower Cabin | Heliona | CC Attribution | 30,434 | yes | https://sketchfab.com/3d-models/shower-cabin-e2c6a8dd490e4e4398378e1f6c9121a8 |
| 10 | Shower | Ali_Army107 | CC Attribution | 267,696 | yes | https://sketchfab.com/3d-models/shower-3c1e3162f05147bea97b5515ce2d4031 |
| 11 | Shower Room - Assets | EvanPetrov | CC Attribution | 23,154 | yes | https://sketchfab.com/3d-models/shower-room-assets-8e13a866ee184bed95bb5b59ddee62cd |
| 12 | Simple Toilet Paper 2.0 | Blender3D | CC Attribution | 1,544 | yes | https://sketchfab.com/3d-models/simple-toilet-paper-20-448e57880fa744e19e18604e42d64cf3 |
| 13 | Bathroom Urinal Game-Ready | CurlyFryWhy | CC Attribution | 11,568 | yes | https://sketchfab.com/3d-models/bathroom-urinal-game-ready-edbcda9bf0854e60bd6fea1a592f0bbe |

Collections enumerated: javi2325 `bath` (34 models, 2 pages read) and
ItsJustSMN `Decorations` (14 models). Full per-model API dumps in the lane
workdir (`sf-{uid}.json`).

EXCLUDED (licence): `Toilet Paper 3D Scan` (arkify, CC Attribution-
NonCommercial, 1,000,000 tris); `Retro Lowpoly Toilet Paper` (lonesomeducky,
Free Standard licence, 166 tris). NC/Standard are out per the brief.

Scale: NOT yet verified — Sketchfab metadata carries no dimensions. The
signed-in lane measures each fixture's bbox after download (same
`measure_glb.py` method as the W19 pulls) and confirms placement against the
bathroom-v2 plan in `w19-room-layouts.md` before landing.

## Food — staged (naka2012 foodscan, CC BY)

LOD decision (coordinator, W19 step 4): keep the RAW scan in the repo as the
source of record AND produce a game-ready LOD for web use — both landed, both
documented; the raw scan is never discarded. The LOD is a documented
reduction for runtime, not a downgrade of the model. LOD production is part
of the signed-in lane's pull (it needs the raw file first).

| # | model | user | licence | tris | downloadable | URL |
|---|---|---|---|---|---|---|
| 1 | Sliced Musk Melon | naka2012 | CC Attribution | 763,837 | yes | https://sketchfab.com/3d-models/sliced-musk-melon-bb71097528224362afa2df6b7b81676d |
| 2 | Slice of strawberry cake | naka2012 | CC Attribution | 768,665 | yes | https://sketchfab.com/3d-models/slice-of-strawberry-cake-91282c22db3949c2b482337b998ce7c3 |
| 3 | Sweet Corn | naka2012 | CC Attribution | 427,937 | yes | https://sketchfab.com/3d-models/sweet-corn-9755673c836b46818144112aa0b5451f |
| 4 | Musk Melon | naka2012 | CC Attribution | 715,196 | yes | https://sketchfab.com/3d-models/musk-melon-c252f4673dc74c9992a24c411a216b06 |

## What the signed-in lane must do (exact handoff)

1. Sign in to Sketchfab (free account), create an API token (or OAuth).
2. `GET /v3/models/{uid}/download` per UID above → glTF/GLB archive.
3. Measure each file (tris, bbox in metres, sha256) — compare against the
   tri counts in this file; flag any mismatch.
4. Bathroom v2: convert to GLB with textures embedded (same three r147
   GLTFExporter method as W19), REPLACE the primitive fixtures in
   `room-bathroom.glb` (shell stays), land via the props pipeline.
5. Food: land the RAW scan under `content/props/` (source of record) AND a
   game-ready LOD beside it; document the reduction (tool, settings, tri
   counts before/after) in the PR.
6. Carry attribution: naka2012 (food), plaggy / hippostance / shedmon /
   roughdominator / Heliona (bathroom) — CC BY requires it; put it in the
   manifest author + licence fields, as W19 did for GSO.

## Megascans — PARKED (unchanged)

Fab path unproven; no Epic/Fab pull attempted. Stays parked until a signed-in
lane proves the Fab path. Not in this PR.
