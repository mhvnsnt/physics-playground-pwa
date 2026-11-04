# Profiles preview — DRAFT ONLY, ready for Jay's tap, NOT confirmed

Status: **DRAFT ONLY. Nothing below is auto-applied as final.** Jay's tap is
still owed for every character. The JSON drafts live beside this preview in
`../profiles/` (`goldenthumbs.json`, `laezel.json`, `kiriko.json`).

How Jay confirms — plain and simple, one character at a time, in the served
build (after the deployable build is up — see the sequence note below):
pick the model, pick the lab, feel how it moves, then tell Muse per character:

- **"Use as-is"** — keep this draft, or
- **"Change"** — say what feels wrong (too stiff, too wobbly, too slow…),
  and Muse retunes that character only.

Until Jay says "use as-is", model entries keep their draft status and the
labs keep using their defaults. Nothing here overrides a live profile.

## The numbers are not guesses

The jiggle and softbody numbers below are the served lab's own defaults,
taken from the live draft at `content/profiles/laezel.json` (stiffness 60,
damping 1.4, gravity −9.8; softbody XPBD 12 / 0.12 / 0.8). They are reused
unchanged for all three characters in this preview so Jay judges one feel
first, then asks for per-character changes. They are NOT three separately
measured tunings, and this preview does not pretend otherwise.

The animation workflow follows the landed **animation-and-rigging research**
(3 Nov 2026), not guesses:

1. **Generic motion free** — Mixamo (free, royalty-free), retargeting always
   required; plus CMU-style mocap where it fits. Nothing is bought here.
2. **Genesis-native packs where the figure is Genesis** — Daz store packs run
   natively on Genesis 8/9; to Blender they come via Diffeomorphic, and
   poses are approximate after a Rigify conversion. Daz content that Jay
   legally owns may be used privately; it is never redistributed, and the
   standard Daz licence covers 2D renders/video — interactive/distributed
   3D use needs an Interactive Licence where one is offered.
3. **Auto-rig in the middle** — Rigify (bundled with Blender, free),
   Diffeomorphic, Auto-Rig Pro or AccuRIG build the skeleton and weights.
   Hand cleanup always remains: weight cleanup, corrective shapes,
   face/finger refinement, retarget-pose alignment. Nothing is one-click
   finished. For the phone build, Rigify exports DEF bones only.
4. **Named loopable clips** — each interaction becomes a loopable clip with
   named parameters (pace, intensity, expression set), not one baked
   timeline. SmutBase is mainly a rigged-model and pose source, not a
   verified multi-clip animation library, so no SmutBase clip is claimed
   for any character below.

## GoldenThumbs — finished Rigify, body rig

- Rig: 706 bones, **93/160 DEF groups** under the reconciled counting rule
  (a group counts iff at least one vertex has normalised weight > 0.01) —
  see `../checks/goldenthumbs-count-reconciliation.md`. 1,220/1,220 verts
  weighted, symmetric, pose test 8/8 (canonical lane).
- Jiggle (draft): stiffness 60, damping 1.4, gravity −9.8;
  softbody XPBD 12 / 0.12 / 0.8.
- Jiggle chains (only groups actually non-empty in the canonical rig):
  breast L/R, pelvis (butt), thigh L/R, spine chain. No finger or face
  chains — those groups are empty on this base mesh.
- Look: clay only (base mesh, 0 materials, no textures).
- Movement: no real clip. Follows the research workflow above — generic
  motion retargeted, labelled retargeted, never presented as an original
  embedded clip.
- Served entry: **not** in live `content/models-data.js` — local/device-only.
  A Pages link alone will not load it.
- Confirm? [ ] Use as-is  [ ] Change (tell Muse what)

## Lae'zel — number 1, real clip

- Rig: BG3 Female 417 bones (driving rig). A body-mesh-only Rigify copy
  (706 bones) exists as a separate lane and is not the driving rig.
- Jiggle (draft): stiffness 60, damping 1.4, gravity −9.8;
  softbody XPBD 12 / 0.12 / 0.8; chains Pectoral L/R, Butt L/R, abdomen
  lower/upper, ThighBend L/R, Tail 0–15 — exactly as in the live draft
  profile `content/profiles/laezel.json`. This preview copy must be
  re-synced if that live draft ever changes; do not edit the two apart.
- Movement: **real** embedded clip, BG3 Female Rig.001|Scene, frames 1–501
  in the blend, demo excerpt 1–150 at 30 fps (5 seconds), 1,251 channels.
- Biomechanics: Lab tab > Lae'zel Biomechanics — pulse, breath, fluids,
  9 own-build organ proxies, cutaway OFF by default, poke draft. These are
  own-build proxies, not copied game systems.
- Look: clay/procedural in the demo (101/119 textures missing from the
  local copy; the local zip contains no texture folder, so texture repair
  cannot be done from that zip alone).
- Served entry: in live `content/models-data.js`, but **device-only** —
  `laezel_real.glb` (4,756,452 bytes) is NOT in the repo and must be loaded
  from Jay's device. Its served entry profile field is null, which matches
  DRAFT status.
- Confirm? [ ] Use as-is  [ ] Change (tell Muse what)

## Kiriko — number 2, original version, test-first

- Which Kiriko: the **original / normal Kiriko (SultryRenders)** — Jay's
  favourite version. NOT the Kiriko curvy version. Label the original as
  the favourite one.
- Rig: Rigify 624 bones driving a Genesis rig of 246 bones via Copy
  Transforms (for example lThighBend copies DEF-thigh.L, head copies
  DEF-spine.007). Body mesh 20,516 verts, 175 vertex groups,
  20,516/20,516 verts weighted.
- Jiggle (draft): stiffness 60, damping 1.4, gravity −9.8;
  softbody XPBD 12 / 0.12 / 0.8 — same served-lab defaults, per-character
  tuning owed after Jay's preview.
- Jiggle chains: **not listed here on purpose.** No Kiriko chain list was
  measured in this job, and inventing Genesis bone names would be a guess.
  Chains are confirmed from the full original `.blend`'s Genesis rig at
  preview time, before any chain is wired.
- Movement: **0 real clips** in the phone GLB. Movement needs a retargeted
  clip under the research workflow above, labelled retargeted, never
  embedded as if original.
- Look: phone GLB alone is body-only and bald; hair, eyebrows, lashes and
  eyes come from the full original `.blend` + textures folder.
- Served entry: **not** in live `content/models-data.js` — local/device-only.
- Confirm? [ ] Use as-is  [ ] Change (tell Muse what)

## Sequence note (2026-11-03 correction)

Deployable build FIRST, then the phone test. Jay cannot do the phone live
test until the deployable build is up, so these profiles are previewed here
for his tap, but the real-phone feel check happens after the build is up —
see `../checks/phone-viewport-smoke.md`. Nothing in this preview claims
Jay has confirmed anything, and nothing here has been pushed to GitHub by
this job — the parent does the single repo push.
