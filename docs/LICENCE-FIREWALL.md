# LICENCE FIREWALL (durable — carry into every PR)

Closes C-86. The three buckets below are carried verbatim from
`research/STACK-RANKED.md` §6 (CEILING program synthesis, 2026-11-16),
consolidated from R1/R5/D-MAP/R8. Where a source report says a fact is
UNVERIFIED / NOT-RANKABLE / SEARCH-VERIFIED, this doc says the same.
Licence status NEVER gates pulling in, wiring up, or using material that
helps; licence and source are still logged honestly next to the item, and
no gap is left open on licence grounds.

Rule for every PR: the PR description carries a short licence section
naming each new third-party item, its bucket, and its licence. A PR that
adds a third-party item without that section is incomplete. The component
table lives in `docs/THIRD-PARTY-LICENSES.md`.

## Bucket A — Shippable free

MediaPipe (Apache-2.0), three-mediapipe-rig (MIT), OpenFaceFX (MIT),
OpenRigLogic (MIT), FEBio (MIT ≥2.9), Blender incl. 5.2 GN+XPBD (GPL),
3DDFA_V2 (MIT), FLAME 2023 **Open model only** (CC-BY), Rokoko Vision
free output (commercial-usable), Rokoko Blender addon (free),
Diffeomorphic code (GPL-2.0-or-later), Audio2Face-3D SDK/models (MIT /
NVIDIA Open Model, NOTICE required), FSMP (GPL-3.0 — decision owed),
CBP (MIT, LICENSE to confirm), MoMask/MDM/MotionGPT (MIT), T2M-GPT
(Apache-2.0), LAFAN1 (CC BY-NC-ND 4.0), Vielra (CC0), SmoothNet
(Apache-2.0), SciPy SavGol (BSD), Jolt (MIT), Rapier (Apache-2.0),
three-mesh-bvh (MIT), Ammo.js/Bullet (zlib), Poly Haven (CC0), Google
Scanned Objects (CC BY 4.0), ambientCG (CC0), StatPearls (CC BY),
OpenFACS (MIT), Py-Feat code (MIT), BodyParts3D (MIT code / CC BY data),
Open Anatomy Project / 3D Slicer (open source, BSD-style),
Taichi/MeshTaichi (Apache-2.0), EXea Jiggle / Jiggle Physics / Wiggle
Bones (GPL-3.0).

**FSMP decision (resolved, owner 2026-11-16 ~20:42 EST): Option A —
ACCEPT GPL-3.0 for the physics module, port FSMP directly. The physics
module stays GPL-3.0 with its LICENSE carried, never ported-and-closed.**
Recorded in `docs/build-a-bitch/ceiling/w10/W10-REPORT.md` (PR #224,
`docs/build-a-bitch/ceiling/w10/LICENSE`).

## Bucket B — Study-only / methods reference (never a purchase, never a crack)

Ziva (dead), AdonisFX, CC5/AccuFACE/Headshot, KeenTools, FaceIt,
DECA/EMOCA code, VaM/Naturalis, PhysBones solver, dForce, SquishyFX,
Houdini Vellum, Obi Softbody, Koikatsu/HS2 + Dynamic Bones, SexLab P+ /
OStim NG (registry/tag architecture only), MetaHuman Animator
(Unreal-locked), Zygote 3D Anatomy, Complete Anatomy, DAZ store paid
packs (Face Controls $50.95, Natural Bend $29.95, LichByte $24.95,
Auto-Rig Pro $50/$25), intenzo DAZ plugins (until ranked), Smartgloves
II / Manus gloves (hardware, methods only).

Study-only means: read the docs/papers, learn the method, re-implement
in our own original code where needed. Never crack a subscription, never
ship the paid thing itself.

## Bucket C — Barred from product use

DECA/EMOCA weights + FLAME non-Open models + SMPL-X (non-commercial AND
explicitly prohibit pornographic use — hard bar for this adult line);
OpenFace commercial use (CMU Flintbox); MetaHuman characters/animation
for ML training (Epic EULA); DeepMotion freemium output (non-commercial —
label `NON-COMMERCIAL — FREEMIUM`); Cascadeur free output (`.casc` only,
non-commercial); GVHMR/WHAM until licences resolve (GVHMR NOASSERTION;
WHAM research-only); HuMoR until repo URL + licence confirmed; Mae Okyra
CC BY-NC-ND 4.0 ND term (check before any derivative leaves the repo);
Da'Ree CC BY-SA 4.0 (share-alike on derivatives); Megascans raw assets
(Fab Standard — no resale/redistribution of the raw assets alone; a
game/film using them is fine).

## How this doc is stamped into PRs

- The PR template (`.github/PULL_REQUEST_TEMPLATE.md`) links here and
  requires the per-PR licence section (see "Rule for every PR" above).
- W-step reports (D-MAP §7 format) include a licence table per item.
- New items land with: source URL, author, licence, bucket, sha256,
  download date — in the landing manifest next to the file.
- Unresolved licence questions stay open in this doc's log below; they
  never silently become "free".

## Open licence questions (carried from STACK-RANKED §7 — unresolved, not assumed)

- CBP original repo LICENSE (`github.com/cbpphysics/CBPSSE`) cited, not
  opened — confirm LICENSE file before pulling. CBPC source NOT LOCATED.
- fTetWild licence NOT verified — check before use; Blender remesh is the
  fallback.
- GVHMR licence unresolved (GitHub NOASSERTION); WHAM research-only;
  HuMoR repo URL 404 + licence unverified; HMP code URL not fetched;
  SmoothNet checkpoints Drive-gated (download unverified); Plask live ToS
  (free-tier commercial scope — read at signup).
- DeepMotion $ amounts SEARCH-VERIFIED only (JS pricing table — confirm
  in browser before quoting).
- Move.ai / RADiCAL-Flow Studio / Kinetix / MotionGPT3 — browser-gated /
  NOT-RANKABLE (do not wire until those checks land).
- DAZ store packs P8/P9/P10/P11 — price/contents NOT-RANKABLE until their
  own store pages are read. Face Transfer Unlimited (v1) price/terms not
  fetched — do not quote a price. CC5 / AccuFACE 2 current pricing not
  fetched — do not quote.

## Changelog

- 2026-11-17 (L6b, PR TBD): doc created from STACK-RANKED §6; FSMP
  decision recorded; stamped into the PR template.
